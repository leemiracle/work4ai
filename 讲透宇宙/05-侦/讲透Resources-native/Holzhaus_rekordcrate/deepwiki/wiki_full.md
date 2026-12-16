# Page: Home

# Home

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)

</details>



This documentation covers **rekordcrate**, a Rust library for parsing Pioneer Rekordbox device exports. It provides programmatic access to database files (`*.pdb`), track analysis files (`ANLZ*.DAT`), device settings (`*SETTING.DAT`), and playlist XML exports created by Pioneer Rekordbox DJ software for CDJ/XDJ series players.

For installation and setup instructions, see [Getting Started](#2). For detailed format specifications, see [PDB Database Format](#4), [ANLZ Analysis Format](#5), [Setting Files](#6), and [XML Format](#7).

## What is Rekordbox Device Export?

Pioneer Rekordbox DJ software exports music collections to USB drives for use on CDJ/XDJ hardware players. These exports contain several binary and text-based formats that store track metadata, beatgrids, waveforms, playlists, and device configuration. The rekordcrate library enables programmatic reading (and in some cases, writing) of these formats.

```mermaid
graph LR
    REKORDBOX["Rekordbox Software"]
    USB["USB Drive Export"]
    PLAYER["CDJ/XDJ Player"]
    REKORDCRATE["rekordcrate Library"]
    
    REKORDBOX -->|"exports to"| USB
    USB -->|"inserted into"| PLAYER
    USB -->|"parsed by"| REKORDCRATE
    
    USB --> PDB["export.pdb<br/>exportExt.pdb"]
    USB --> ANLZ["ANLZ*.DAT files"]
    USB --> SETTING["*SETTING.DAT files"]
    USB --> XML["*.xml files"]
```

**Sources:** [README.md:1-12]()

## File Formats Overview

The rekordcrate library handles four distinct file format families, each with specific purposes and complexity levels:

| Format | File Extensions | Description | Module | Importance |
|--------|----------------|-------------|--------|------------|
| **PDB Database** | `.pdb` | Hierarchical binary database containing tracks, artists, albums, playlists, and relationships | `pdb` | ★★★★★ Most Critical |
| **ANLZ Analysis** | `.DAT`, `.EXT`, `.2EX` | Track analysis data including beatgrids, waveforms, cue points, and song structure | `anlz` | ★★★★ High |
| **Setting Files** | `*SETTING.DAT` | Device and user configuration (DEVSETTING, MYSETTING, MYSETTING2, DJMMYSETTING) | `setting` | ★★★ Medium |
| **XML Playlists** | `.xml` | Text-based playlist export format | `xml` | ★★ Low |

```mermaid
graph TB
    subgraph "USB Drive Structure"
        ROOT["PIONEER/"]
        ROOT --> REKORDBOX["rekordbox/"]
        ROOT --> USBANLZ["USBANLZ/"]
        ROOT --> SETTINGS["*.DAT files"]
        ROOT --> XMLFILES["*.xml files"]
        
        REKORDBOX --> EXPORTPDB["export.pdb"]
        REKORDBOX --> EXPORTEXTPDB["exportExt.pdb"]
        
        USBANLZ --> ANLZDAT["P016/0000875E/ANLZ0000.DAT"]
        USBANLZ --> ANLZEXT["P016/0000875E/ANLZ0000.EXT"]
        USBANLZ --> ANLZ2EX["P016/0000875E/ANLZ0000.2EX"]
        
        SETTINGS --> DEVSETTING["DEVSETTING.DAT"]
        SETTINGS --> MYSETTING["MYSETTING.DAT"]
        SETTINGS --> MYSETTING2["MYSETTING2.DAT"]
        SETTINGS --> DJMMYSETTING["DJMMYSETTING.DAT"]
    end
    
    subgraph "rekordcrate Modules"
        PDBMOD["pdb::Header<br/>pdb::Row"]
        ANLZMOD["anlz::ANLZ<br/>anlz::Section"]
        SETTINGMOD["setting::Setting<br/>setting::SettingData"]
        XMLMOD["xml::Document<br/>xml::Playlists"]
    end
    
    EXPORTPDB -.->|"parsed by"| PDBMOD
    EXPORTEXTPDB -.->|"parsed by"| PDBMOD
    ANLZDAT -.->|"parsed by"| ANLZMOD
    ANLZEXT -.->|"parsed by"| ANLZMOD
    ANLZ2EX -.->|"parsed by"| ANLZMOD
    DEVSETTING -.->|"parsed by"| SETTINGMOD
    MYSETTING -.->|"parsed by"| SETTINGMOD
    MYSETTING2 -.->|"parsed by"| SETTINGMOD
    DJMMYSETTING -.->|"parsed by"| SETTINGMOD
    XMLFILES -.->|"parsed by"| XMLMOD
```

**Sources:** [README.md:13-31](), [Cargo.toml:1-11]()

## Library Architecture

The rekordcrate library is organized into five public modules, each responsible for a specific file format, plus internal utilities:

```mermaid
graph TB
    subgraph "rekordcrate Crate"
        LIBRS["lib.rs<br/>(Public API)"]
        
        LIBRS --> PDB["pdb module"]
        LIBRS --> ANLZ["anlz module"]
        LIBRS --> SETTING["setting module"]
        LIBRS --> XML["xml module"]
        LIBRS --> UTIL["util module"]
        LIBRS --> XOR["xor module<br/>(internal)"]
        
        PDB --> PDB_CORE["Header<br/>Table<br/>Page<br/>RowGroup<br/>Row"]
        PDB --> PDB_STRING["DeviceSQLString"]
        PDB --> PDB_OFFSET["OffsetArrayContainer"]
        
        ANLZ --> ANLZ_CORE["ANLZ<br/>Section<br/>ContentKind"]
        ANLZ -.uses.-> XOR
        
        SETTING --> SETTING_CORE["Setting<br/>SettingData<br/>MySetting<br/>DevSetting"]
        
        XML --> XML_CORE["Document<br/>Collection<br/>Playlists"]
        
        UTIL --> ERROR["RekordcrateError<br/>RekordcrateResult"]
    end
    
    subgraph "External Dependencies"
        BINRW["binrw<br/>(binary parsing)"]
        SERDE["serde<br/>(serialization)"]
        QUICKXML["quick-xml<br/>(XML parsing)"]
        CRC16["crc16<br/>(checksums)"]
    end
    
    PDB -.depends.-> BINRW
    ANLZ -.depends.-> BINRW
    SETTING -.depends.-> BINRW
    SETTING -.depends.-> CRC16
    XML -.depends.-> QUICKXML
    XML -.depends.-> SERDE
```

**Sources:** [Cargo.toml:14-23](), [Cargo.lock:436-451]()

## Module Responsibilities

### pdb Module - Database Parser

The `pdb` module is the most complex and important component, handling the hierarchical database format with a four-level structure:

1. **Header** ([src/pdb/mod.rs]()) - Contains table definitions and page size
2. **Table** - Named collections (e.g., "tracks", "artists", "albums")
3. **Page** - Fixed-size blocks linked in a list structure
4. **RowGroup** - Groups of up to 16 rows within each page
5. **Row** - Individual records with 14+ different types

```mermaid
graph LR
    HEADER["pdb::Header"]
    TABLE["pdb::Table"]
    PAGE["pdb::Page"]
    ROWGROUP["pdb::RowGroup"]
    ROW["pdb::Row enum"]
    
    HEADER -->|"contains multiple"| TABLE
    TABLE -->|"linked list of"| PAGE
    PAGE -->|"contains"| ROWGROUP
    ROWGROUP -->|"up to 16"| ROW
    
    ROW --> TRACK["Row::Track"]
    ROW --> ARTIST["Row::Artist"]
    ROW --> ALBUM["Row::Album"]
    ROW --> PLAYLIST["Row::PlaylistTree"]
    ROW --> ENTRY["Row::PlaylistEntry"]
    ROW --> GENRE["Row::Genre"]
    ROW --> ARTWORK["Row::Artwork"]
    ROW --> LABEL["Row::Label"]
    ROW --> KEY["Row::Key"]
    ROW --> COLOR["Row::Color"]
```

The `pdb` module also contains specialized sub-modules for handling complex data types:

- **DeviceSQLString** ([src/pdb/string.rs]()) - Variable-length UTF-16 strings with two encoding modes
- **OffsetArrayContainer** ([src/pdb/offset_array.rs]()) - Variable-length field layouts within fixed-size rows

**Sources:** [src/pdb/mod.rs](), [CHANGELOG.md:39-62]()

### anlz Module - Analysis Parser

The `anlz` module parses track analysis files, which contain section-based binary data:

```mermaid
graph TB
    ANLZ["anlz::ANLZ struct"]
    SECTIONS["sections: Vec<Section>"]
    
    ANLZ --> SECTIONS
    
    SECTIONS --> BEATGRID["Section::BeatGrid"]
    SECTIONS --> CUELIST["Section::CueList"]
    SECTIONS --> WAVEPREVIEW["Section::WavePreview"]
    SECTIONS --> WAVEDETAIL["Section::WaveDetail"]
    SECTIONS --> WAVECOLOR["Section::WaveColorPreview<br/>Section::WaveColorDetail"]
    SECTIONS --> SONGSTRUCTURE["Section::SongStructure<br/>(may be encrypted)"]
    
    SONGSTRUCTURE -.decrypted by.-> XOR["xor::XORStream"]
```

The `anlz` module handles three file extension types (`.DAT`, `.EXT`, `.2EX`) and includes encryption support via the internal `xor` module for Rekordbox 6+ files.

**Sources:** [README.md:20-23]()

### setting Module - Configuration Parser

The `setting` module parses device and user configuration files with CRC checksum validation:

```mermaid
graph LR
    SETTING["setting::Setting"]
    
    SETTING --> MYSETTING["SettingData::MySetting"]
    SETTING --> MYSETTING2["SettingData::MySetting2"]
    SETTING --> DEVSETTING["SettingData::DevSetting"]
    SETTING --> DJMMYSETTING["SettingData::DJMMySetting"]
    
    MYSETTING --> VALUES1["on_air_display<br/>lcd_brightness<br/>quantize<br/>auto_cue_level"]
    DEVSETTING --> VALUES2["channel_fader_curve<br/>crossfader_curve<br/>headphones_pre_eq"]
    DJMMYSETTING --> VALUES3["mixer settings"]
```

Each setting type contains device-specific configuration values and uses CRC16 checksums for data integrity validation.

**Sources:** [README.md:25-29](), [Cargo.toml:17]()

### xml Module - Playlist XML Parser

The `xml` module provides straightforward text-based XML parsing using the `quick-xml` crate with `serde` integration:

```mermaid
graph TB
    DOCUMENT["xml::Document"]
    
    DOCUMENT --> PRODUCT["product: String"]
    DOCUMENT --> VERSION["version: String"]
    DOCUMENT --> COLLECTION["collection: Collection"]
    DOCUMENT --> PLAYLISTS["playlists: Playlists"]
    
    COLLECTION --> TRACKS["tracks: Vec<Track>"]
    PLAYLISTS --> NODES["nodes: Vec<Node>"]
    
    NODES --> NODE_TYPE["Node::Folder<br/>Node::Playlist"]
```

**Sources:** [Cargo.toml:21-22](), [README.md:1-12]()

## Core Dependencies

The library leverages several key external crates:

| Dependency | Purpose | Used By |
|------------|---------|---------|
| `binrw` | Declarative binary parsing/serialization | `pdb`, `anlz`, `setting` |
| `serde` | Data serialization framework | All modules |
| `quick-xml` | XML parsing | `xml` |
| `chrono` | Date/time handling | All modules |
| `crc16` | CRC checksum calculation | `setting` |
| `clap` | CLI argument parsing (optional) | Binary only |

**Sources:** [Cargo.toml:14-23](), [Cargo.lock:86-94]()

## Usage Modes

The rekordcrate library supports two primary usage modes:

### Library Mode

Import rekordcrate as a dependency in `Cargo.toml`:

```toml
[dependencies]
rekordcrate = "0.3.0"
```

Access parsing modules directly:

- `rekordcrate::pdb::Header` - Parse PDB databases
- `rekordcrate::anlz::ANLZ` - Parse analysis files
- `rekordcrate::setting::Setting` - Parse setting files
- `rekordcrate::xml::Document` - Parse XML exports

**Sources:** [Cargo.toml:1-11]()

### CLI Mode

The library includes an optional feature-gated command-line tool with five commands:

| Command | Purpose | Primary Module |
|---------|---------|----------------|
| `dump-pdb` | Inspect database files | `pdb` |
| `dump-anlz` | View analysis data | `anlz` |
| `dump-setting` | Check settings | `setting` |
| `dump-xml` | Parse XML playlists | `xml` |
| `list-playlists` | Display playlist tree | `pdb` |

The CLI is enabled by default via the `cli` feature flag in [Cargo.toml:31-33]().

**Sources:** [README.md:13-31](), [Cargo.toml:31-37]()

## Error Handling

All public APIs use a consistent error handling pattern through the `util` module:

- **RekordcrateError** - Unified error type covering all modules
- **RekordcrateResult\<T\>** - Type alias for `Result<T, RekordcrateError>`

For detailed error handling patterns, see [Error Handling](#9.1).

**Sources:** [Cargo.toml:20]()

## File Format Relationship

The different file formats work together to provide a complete music library export:

```mermaid
graph TB
    TRACK_ROW["pdb::Row::Track<br/>(track_id: 42)"]
    ARTIST_ROW["pdb::Row::Artist<br/>(artist_id: 7)"]
    ALBUM_ROW["pdb::Row::Album<br/>(album_id: 12)"]
    ARTWORK_ROW["pdb::Row::Artwork<br/>(artwork_id: 5)"]
    
    TRACK_ROW -->|"artist_id"| ARTIST_ROW
    TRACK_ROW -->|"album_id"| ALBUM_ROW
    TRACK_ROW -->|"artwork_id"| ARTWORK_ROW
    
    ANLZ_FILE["ANLZ0000.DAT<br/>(for track_id: 42)"]
    TRACK_ROW -.links to.-> ANLZ_FILE
    
    ANLZ_FILE --> BEATGRID["beatgrid data"]
    ANLZ_FILE --> WAVEFORM["waveform data"]
    ANLZ_FILE --> CUES["cue points"]
    
    MYSETTING["MYSETTING.DAT"]
    DEVSETTING["DEVSETTING.DAT"]
    
    MYSETTING -.configures.-> PLAYER["Player Settings"]
    DEVSETTING -.configures.-> DEVICE["Device Settings"]
```

**Sources:** [README.md:1-12](), Architecture diagrams

## Documentation Structure

This wiki is organized into the following sections:

- **[Getting Started](#2)** - Installation and quick start guides
- **[Architecture Overview](#3)** - Detailed system design
- **[PDB Database Format](#4)** - Complete PDB specification (most important)
- **[ANLZ Analysis Format](#5)** - Analysis file documentation
- **[Setting Files](#6)** - Configuration file format
- **[XML Format](#7)** - Playlist XML structure
- **[Command-Line Interface](#8)** - CLI reference
- **[API Reference](#9)** - Library usage patterns
- **[Development Guide](#10)** - Contributing and testing

For typical usage, start with [Getting Started](#2), then dive into the specific format documentation as needed.

**Sources:** Table of contents JSON, [README.md:1-53]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [data/pdb/num_rows/export.pdb](data/pdb/num_rows/export.pdb)
- [src/main.rs](src/main.rs)
- [tests/test_pdb_num_rows.rs](tests/test_pdb_num_rows.rs)

</details>



This page provides an introduction to rekordcrate and guides you through the initial steps of using it. For detailed installation instructions, see [Installation](#2.1). For CLI usage examples, see [Command-Line Quick Start](#2.2). For library integration examples, see [Library Quick Start](#2.3).

## Purpose and Scope

This document introduces rekordcrate and explains the two primary ways to use it: as a Rust library for programmatic access to Rekordbox data, or as a command-line tool for inspecting Rekordbox files. This page covers the conceptual foundation needed to understand rekordcrate's architecture and capabilities. Detailed technical documentation of specific file formats can be found in sections [4](#4) (PDB), [5](#5) (ANLZ), [6](#6) (Setting), and [7](#7) (XML).

Sources: Table of contents structure, Diagram 1 from high-level architecture

## What is rekordcrate?

rekordcrate is a Rust library for parsing Pioneer Rekordbox device exports. When DJs export their music library from Rekordbox software to USB drives (for use on CDJ/XDJ players), Rekordbox creates several types of binary and XML files containing track metadata, playlists, waveforms, beatgrids, cue points, and device settings. rekordcrate provides the ability to read and deserialize these files into structured Rust data types.

The library handles four primary file format families:

| Format | File Pattern | Purpose | Module | Importance |
|--------|-------------|---------|---------|-----------|
| PDB Database | `export.pdb`, `exportExt.pdb` | Track metadata, playlists, artists, albums | `pdb` | ★★★★★ |
| ANLZ Analysis | `ANLZ*.DAT` | Waveforms, beatgrids, cues, song structure | `anlz` | ★★★★ |
| Setting Files | `*SETTING.DAT` | Device and user configuration | `setting` | ★★★ |
| XML Export | `*.xml` | Playlist structures (text format) | `xml` | ★★ |

Sources: [Cargo.toml:1-11](), Diagram 1 from high-level architecture

## rekordcrate Architecture Overview

The following diagram shows how rekordcrate fits into the Pioneer DJ ecosystem:

```mermaid
graph TB
    subgraph Pioneer["Pioneer Ecosystem"]
        RB["Rekordbox Software"]
        CDJ["CDJ/XDJ Players"]
    end
    
    subgraph USB["USB Drive Export"]
        PDB["export.pdb<br/>exportExt.pdb"]
        ANLZ["PIONEER/USBANLZ/<br/>ANLZ*.DAT"]
        SETTING["*SETTING.DAT"]
        XML["*.xml"]
    end
    
    subgraph rekordcrate["rekordcrate Library"]
        PDB_MOD["pdb module"]
        ANLZ_MOD["anlz module"]
        SETTING_MOD["setting module"]
        XML_MOD["xml module"]
    end
    
    subgraph Usage["Usage Modes"]
        CLI["rekordcrate CLI<br/>Cargo feature: cli"]
        LIB["Your Rust Application<br/>Cargo dependency"]
    end
    
    RB -->|exports| USB
    CDJ -->|reads| USB
    
    PDB --> PDB_MOD
    ANLZ --> ANLZ_MOD
    SETTING --> SETTING_MOD
    XML --> XML_MOD
    
    PDB_MOD --> CLI
    ANLZ_MOD --> CLI
    SETTING_MOD --> CLI
    XML_MOD --> CLI
    
    PDB_MOD --> LIB
    ANLZ_MOD --> LIB
    SETTING_MOD --> LIB
    XML_MOD --> LIB
```

Sources: Diagram 1, Diagram 3 from high-level architecture, [Cargo.toml:31-37]()

## Two Ways to Use rekordcrate

rekordcrate provides two interfaces for working with Rekordbox data:

### As a Library

Add rekordcrate as a dependency in your `Cargo.toml` to use it in your Rust application. The library exposes four main modules (`pdb`, `anlz`, `setting`, `xml`) that provide types and parsing functions for each file format.

```toml
[dependencies]
rekordcrate = "0.3.0"
```

All modules use the `binrw` crate for declarative binary parsing, and integrate with `serde` for serialization. Error handling is unified through the `RekordcrateError` and `RekordcrateResult` types (see [Error Handling](#9.1)).

### As a CLI Tool

Install rekordcrate with the `cli` feature (enabled by default) to use the command-line tool. The CLI binary is named `rekordcrate` and provides five commands for inspecting Rekordbox files:

| Command | Purpose | Input Format |
|---------|---------|--------------|
| `list-playlists` | Display playlist tree structure | PDB |
| `dump-pdb` | Inspect database contents | PDB |
| `dump-anlz` | View analysis data | ANLZ |
| `dump-setting` | Check device settings | Setting |
| `dump-xml` | Parse XML playlists | XML |

The CLI is feature-gated using Cargo's feature system. To build without CLI support:

```toml
[dependencies]
rekordcrate = { version = "0.3.0", default-features = false }
```

Sources: [Cargo.toml:31-37](), [src/main.rs:17-60](), Diagram 3 from high-level architecture

## Module Structure

The following diagram maps rekordcrate's code organization to the file formats it handles:

```mermaid
graph TD
    subgraph lib["lib.rs - Public API"]
        ROOT["pub mod pdb<br/>pub mod anlz<br/>pub mod setting<br/>pub mod xml<br/>pub mod util"]
        ERROR["pub use util::RekordcrateError<br/>pub use util::RekordcrateResult"]
    end
    
    subgraph pdb_module["pdb Module"]
        PDB_HEADER["Header::read_args"]
        PDB_TABLE["Table"]
        PDB_PAGE["Page::read"]
        PDB_ROW["Row enum:<br/>Track, Artist, Album,<br/>Playlist, etc."]
    end
    
    subgraph anlz_module["anlz Module"]
        ANLZ_ROOT["ANLZ::read"]
        ANLZ_SECTION["Section types:<br/>BeatGrid, CueList,<br/>Waveform, SongStructure"]
    end
    
    subgraph setting_module["setting Module"]
        SETTING_ROOT["Setting::read"]
        SETTING_DATA["SettingData variants:<br/>MySetting, DevSetting,<br/>DJMMySetting"]
    end
    
    subgraph xml_module["xml Module"]
        XML_DOC["Document"]
        XML_COLLECTION["Collection"]
        XML_PLAYLISTS["Playlists"]
    end
    
    ROOT --> pdb_module
    ROOT --> anlz_module
    ROOT --> setting_module
    ROOT --> xml_module
    
    PDB_HEADER --> PDB_TABLE
    PDB_TABLE --> PDB_PAGE
    PDB_PAGE --> PDB_ROW
    
    ANLZ_ROOT --> ANLZ_SECTION
    SETTING_ROOT --> SETTING_DATA
    XML_DOC --> XML_COLLECTION
    XML_DOC --> XML_PLAYLISTS
```

Sources: [Cargo.toml:14-23](), Diagram 6 from high-level architecture, [src/main.rs:9-14]()

## Prerequisites

To use rekordcrate, you need:

1. **Rust toolchain** - Install from [rust-lang.org](https://www.rust-lang.org/). rekordcrate uses Rust 2021 edition.

2. **Rekordbox export files** - Obtain by exporting a music library from Rekordbox software to a USB drive. The export creates files in the `PIONEER` directory structure on the USB drive.

3. **Dependencies** (automatically handled by Cargo):
   - `binrw` - Declarative binary parsing and serialization
   - `serde` - Serialization framework integration
   - `quick-xml` - XML parsing (for XML format only)
   - `chrono` - Date/time handling
   - `clap` - CLI argument parsing (if using CLI)

Sources: [Cargo.toml:1-23](), [Cargo.lock:435-451]()

## File Locations on USB Drives

Rekordbox organizes exported files in a specific directory structure:

```mermaid
graph TB
    USB["USB Drive Root"]
    
    USB --> PIONEER["PIONEER/"]
    PIONEER --> RB["rekordbox/"]
    RB --> EXPORT_PDB["export.pdb"]
    RB --> EXPORTEXT_PDB["exportExt.pdb"]
    
    PIONEER --> USBANLZ["USBANLZ/"]
    USBANLZ --> ANLZ_DAT["ANLZ0000.DAT<br/>ANLZ0000.EXT<br/>ANLZ0000.2EX"]
    
    PIONEER --> DEVSETTING["DEVSETTING.DAT"]
    PIONEER --> MYSETTING["MYSETTING.DAT"]
    PIONEER --> MYSETTING2["MYSETTING2.DAT"]
    PIONEER --> DJMMYSETTING["DJMMYSETTING.DAT"]
    
    USB --> XML_ROOT["*.xml<br/>(optional export)"]
    
    USB --> CONTENTS["Contents/"]
    CONTENTS --> AUDIO["Audio files<br/>(.mp3, .flac, etc.)"]
```

The PDB files (`export.pdb` and `exportExt.pdb`) are the primary database files containing track metadata and playlists. The ANLZ files in `PIONEER/USBANLZ/` contain waveforms and beatgrids, with one file per track. Setting files in the `PIONEER/` directory store device and user preferences.

Sources: Diagram 1, Diagram 5 from high-level architecture

## Understanding DatabaseType

The `pdb` module supports two database types, determined by the file being parsed:

| File | `DatabaseType` | Description |
|------|----------------|-------------|
| `export.pdb` | `DatabaseType::Plain` | Standard format with 14+ row types |
| `exportExt.pdb` | `DatabaseType::Ext` | Extended format with additional fields |

When using the library, pass the appropriate `DatabaseType` to `Header::read_args()`. The CLI's `dump-pdb` command can guess the type from the filename, or accept an explicit `--db-type` flag.

```mermaid
graph LR
    FILE["PDB File"]
    
    FILE -->|"export.pdb"| PLAIN["DatabaseType::Plain"]
    FILE -->|"exportExt.pdb"| EXT["DatabaseType::Ext"]
    
    PLAIN --> HEADER["Header::read_args<br/>(reader, DatabaseType::Plain)"]
    EXT --> HEADER
    
    HEADER --> TABLES["tables: Vec&lt;Table&gt;"]
    TABLES --> PAGES["read_pages()"]
    PAGES --> ROWS["Row enum variants"]
```

Sources: [src/main.rs:187-220](), [src/main.rs:139-167]()

## Next Steps

Now that you understand rekordcrate's purpose and architecture, proceed to:

- [Installation](#2.1) - Detailed instructions for installing rekordcrate as a library or CLI tool
- [Command-Line Quick Start](#2.2) - Examples of using the CLI to inspect Rekordbox files
- [Library Quick Start](#2.3) - Code examples for integrating rekordcrate into your Rust application

For in-depth documentation of specific file formats, see:
- [PDB Database Format](#4) - The most important and complex format
- [ANLZ Analysis Format](#5) - Waveforms, beatgrids, and cues
- [Setting Files](#6) - Device configuration
- [XML Format](#7) - Playlist exports

Sources: Table of contents structure

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)

</details>



This page explains how to install rekordcrate, either as a Rust library dependency for your project or as a standalone command-line tool. Installation methods differ based on your intended use case.

For information about using the CLI after installation, see [Command-Line Quick Start](#2.2). For information about using rekordcrate as a library in your code, see [Library Quick Start](#2.3).

## Installation Overview

rekordcrate can be installed in two primary ways, depending on your use case:

```mermaid
graph TB
    USER["User/Developer"]
    
    USER -->|"Add to project"| LIB["Library Installation"]
    USER -->|"Install binary"| CLI["CLI Installation"]
    
    LIB --> LIB_ADD["cargo add rekordcrate"]
    LIB --> LIB_TOML["Manual Cargo.toml edit"]
    
    CLI --> CLI_CRATE["cargo install rekordcrate"]
    CLI --> CLI_SOURCE["cargo install --path ."]
    CLI --> CLI_BUILD["cargo build --release"]
    
    LIB_ADD --> USAGE_LIB["Use in Rust code"]
    LIB_TOML --> USAGE_LIB
    
    CLI_CRATE --> USAGE_CLI["Use rekordcrate command"]
    CLI_SOURCE --> USAGE_CLI
    CLI_BUILD --> USAGE_CLI
    
    style LIB fill:#f9f9f9
    style CLI fill:#f9f9f9
```

**Installation Path Decision Tree**

Sources: [Cargo.toml:1-38]()

## Library Installation

To use rekordcrate as a library in your Rust project, add it as a dependency to your `Cargo.toml` file.

### Using cargo add (Recommended)

```bash
cargo add rekordcrate
```

This automatically adds the latest version to your project's dependencies with default features enabled.

### Manual Cargo.toml Configuration

Alternatively, manually edit your `Cargo.toml`:

```toml
[dependencies]
rekordcrate = "0.3.0"
```

### Feature Configuration

rekordcrate provides feature flags to control which functionality is compiled:

| Feature | Default | Description | Dependencies Added |
|---------|---------|-------------|-------------------|
| `cli` | ✓ | Enables command-line interface support | `clap` v4.5 |
| (none) | - | Core library only | Core dependencies only |

To disable the CLI feature (reducing dependencies):

```toml
[dependencies]
rekordcrate = { version = "0.3.0", default-features = false }
```

To explicitly enable specific features:

```toml
[dependencies]
rekordcrate = { version = "0.3.0", features = ["cli"] }
```

```mermaid
graph LR
    subgraph "Feature Configuration"
        DEFAULT["default = ['cli']"]
        CLI["cli = ['dep:clap']"]
        NONE["default-features = false"]
        
        DEFAULT --> CLI
        DEFAULT --> CORE["Core Dependencies"]
        NONE --> CORE
        
        CORE --> BINRW["binrw 0.15"]
        CORE --> SERDE["serde 1.0"]
        CORE --> CHRONO["chrono 0.4"]
        CORE --> QUICKXML["quick-xml 0.38"]
        CORE --> CRC["crc16 0.4"]
        CORE --> OTHER["modular-bitfield<br/>parse-display<br/>thiserror"]
        
        CLI --> CLAP["clap 4.5"]
    end
```

**Feature Flag Dependency Graph**

Sources: [Cargo.toml:31-33](), [Cargo.toml:14-23]()

## CLI Installation

To install the rekordcrate command-line tool, you have several options.

### Install from crates.io

Install the latest published version:

```bash
cargo install rekordcrate
```

This compiles and installs the `rekordcrate` binary to `~/.cargo/bin/` (or your configured Cargo bin directory).

### Install from Source Repository

Clone the repository and install:

```bash
git clone https://github.com/Holzhaus/rekordcrate
cd rekordcrate
cargo install --path .
```

### Build Without Installing

To build the binary without installing it system-wide:

```bash
git clone https://github.com/Holzhaus/rekordcrate
cd rekordcrate
cargo build --release
```

The compiled binary will be located at `target/release/rekordcrate`.

```mermaid
graph TB
    subgraph "CLI Binary Build Process"
        TOML["Cargo.toml<br/>[[bin]]<br/>name = 'rekordcrate'<br/>required-features = ['cli']"]
        
        TOML -->|"cargo install"| COMPILE["Compile with<br/>cli feature"]
        TOML -->|"cargo build --release"| COMPILE
        
        COMPILE --> CHECK{"cli feature<br/>enabled?"}
        CHECK -->|Yes| BIN["rekordcrate binary<br/>in target/release/<br/>or ~/.cargo/bin/"]
        CHECK -->|No| ERROR["Build error:<br/>required feature missing"]
    end
```

**CLI Binary Build Requirements**

Sources: [Cargo.toml:35-37](), [Cargo.toml:31-33]()

## Core Dependencies

The rekordcrate library depends on several external crates. These are automatically managed by Cargo:

### Binary Parsing Layer

| Dependency | Version | Purpose |
|------------|---------|---------|
| `binrw` | 0.15 | Declarative binary parsing and serialization for PDB, ANLZ, and Setting formats |
| `modular-bitfield` | 0.12 | Bitfield structures used in various binary formats |

### Data Handling

| Dependency | Version | Purpose |
|------------|---------|---------|
| `serde` | 1.0 | Serialization/deserialization framework |
| `quick-xml` | 0.38.3 | XML parsing for Rekordbox XML export format |
| `chrono` | 0.4 | Date and time handling for timestamp fields |

### Utilities

| Dependency | Version | Purpose |
|------------|---------|---------|
| `crc16` | 0.4 | CRC checksum validation for Setting files |
| `parse-display` | 0.10 | Display and parsing traits |
| `thiserror` | 2.0 | Error type derivation |

### CLI-Only Dependencies

| Dependency | Version | Purpose | When Included |
|------------|---------|---------|---------------|
| `clap` | 4.5 | Command-line argument parsing | Only when `cli` feature enabled |

```mermaid
graph TB
    subgraph "Dependency Graph"
        LIB["rekordcrate library"]
        
        LIB -->|"uses"| BINRW["binrw"]
        LIB -->|"uses"| SERDE["serde"]
        LIB -->|"uses"| CHRONO["chrono"]
        LIB -->|"uses"| QUICKXML["quick-xml"]
        LIB -->|"uses"| CRC["crc16"]
        LIB -->|"uses"| BITFIELD["modular-bitfield"]
        LIB -->|"uses"| PARSEDISPLAY["parse-display"]
        LIB -->|"uses"| THISERROR["thiserror"]
        
        LIB -->|"optional<br/>cli feature"| CLAP["clap"]
        
        BINRW -->|"PDB format"| PDB["src/pdb/mod.rs"]
        BINRW -->|"ANLZ format"| ANLZ["src/anlz/mod.rs"]
        BINRW -->|"Setting format"| SETTING["src/setting/mod.rs"]
        
        QUICKXML -->|"XML format"| XML["src/xml/mod.rs"]
        
        CLAP -->|"CLI binary"| CLI["src/main.rs"]
    end
```

**Dependency Usage by Module**

Sources: [Cargo.toml:14-23](), [Cargo.lock:86-94](), [Cargo.lock:150-157](), [Cargo.lock:388-395](), [Cargo.lock:460-467]()

## System Requirements

rekordcrate is a pure Rust library with no platform-specific dependencies for core functionality.

### Minimum Requirements

- **Rust Version**: 1.56.0 or later (Rust 2021 edition)
- **Operating Systems**: Linux, macOS, Windows, or any platform supported by Rust
- **Architecture**: Any architecture supported by Rust toolchain

### Build Requirements

When building from source, ensure you have:

1. **Rust Toolchain**: Install via [rustup.rs](https://rustup.rs/)
   ```bash
   curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
   ```

2. **Cargo**: Included with Rust toolchain

3. **Build Tools**: Platform-specific C compiler (for some dependencies)
   - Linux: `gcc` or `clang`
   - macOS: Xcode Command Line Tools
   - Windows: MSVC or MinGW

```mermaid
graph LR
    subgraph "Build Environment"
        RUST["Rust Toolchain<br/>1.56.0+<br/>Edition 2021"]
        CARGO["Cargo<br/>Package Manager"]
        COMPILER["C Compiler<br/>gcc/clang/MSVC"]
        
        RUST --> CARGO
        RUST --> BUILD["cargo build"]
        CARGO --> BUILD
        COMPILER -->|"some deps"| BUILD
        
        BUILD --> LIB["librekordcrate.rlib"]
        BUILD --> BIN["rekordcrate binary"]
    end
```

**Build Toolchain Requirements**

Sources: [Cargo.toml:11](), [Cargo.lock:122-128]()

## Verification

After installation, verify the installation:

### For Library Installation

Add a simple program to verify:

```rust
use rekordcrate;

fn main() {
    println!("rekordcrate version: {}", env!("CARGO_PKG_VERSION"));
}
```

Build with:
```bash
cargo build
```

### For CLI Installation

Check the installed binary:

```bash
rekordcrate --version
```

Expected output:
```
rekordcrate 0.3.0
```

List available commands:

```bash
rekordcrate --help
```

```mermaid
graph LR
    subgraph "Installation Verification"
        INSTALL["Installation Complete"]
        
        INSTALL -->|"Library"| LIB_CHECK["Add test code<br/>cargo build"]
        INSTALL -->|"CLI"| CLI_CHECK["rekordcrate --version"]
        
        LIB_CHECK --> LIB_SUCCESS["Build succeeds"]
        CLI_CHECK --> CLI_SUCCESS["Version displayed"]
        
        LIB_SUCCESS --> READY["Ready to use"]
        CLI_SUCCESS --> READY
    end
```

**Installation Verification Flow**

Sources: [Cargo.toml:3]()

## Build Process Details

### Build-time Code Generation

rekordcrate uses a build script ([build.rs]()) that generates test code from data files in the repository. This process runs automatically during `cargo build`:

1. The build script scans the `data/` directory for test files
2. Generates test functions from templates in `tests/*.rs.in`
3. Outputs generated tests to the build output directory

This build process only affects development/testing and does not impact library or CLI functionality when used as a dependency.

### Feature-Gated Binary

The CLI binary is only compiled when the `cli` feature is enabled:

```toml
[[bin]]
name = "rekordcrate"
required-features = ["cli"]
```

This means:
- Installing with default features: Binary is included
- Installing with `default-features = false`: No binary is built
- The binary cannot be built without the `cli` feature

```mermaid
graph TB
    subgraph "Build Script Execution"
        BUILD_START["cargo build/install"]
        
        BUILD_START --> BUILD_RS["build.rs executes"]
        BUILD_START --> CHECK_FEATURES["Check features"]
        
        BUILD_RS -->|"scans"| DATA["data/ directory"]
        BUILD_RS -->|"reads"| TEMPLATES["tests/*.rs.in"]
        BUILD_RS -->|"generates"| OUT["OUT_DIR/tests_*.rs"]
        
        CHECK_FEATURES --> CLI_FEATURE{"cli feature<br/>enabled?"}
        CLI_FEATURE -->|Yes| MAIN["Compile src/main.rs"]
        CLI_FEATURE -->|No| LIB_ONLY["Compile library only"]
        
        OUT -->|"used by"| TESTS["Test suite"]
        MAIN --> BINARY["rekordcrate binary"]
        LIB_ONLY --> RLIB["librekordcrate.rlib"]
    end
```

**Build Script and Feature Gating**

Sources: [Cargo.toml:35-37](), [Cargo.toml:24-25]()

## Troubleshooting

### Common Issues

**Issue**: `cargo install rekordcrate` fails with "required feature missing"
- **Cause**: The `cli` feature is disabled
- **Solution**: Ensure default features are enabled (they are by default)

**Issue**: Build fails with linker errors
- **Cause**: Missing C compiler or build tools
- **Solution**: Install platform-specific build tools (see System Requirements)

**Issue**: `rekordcrate` command not found after installation
- **Cause**: `~/.cargo/bin/` not in PATH
- **Solution**: Add `~/.cargo/bin/` to your PATH environment variable

**Issue**: Version mismatch between library and CLI
- **Cause**: Multiple versions installed
- **Solution**: Reinstall with `cargo install rekordcrate --force`

Sources: [Cargo.toml:1-38](), [Cargo.lock:436-451]()

---

# Page: Command-Line Quick Start

# Command-Line Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/pdb/num_rows/export.pdb](data/pdb/num_rows/export.pdb)
- [src/main.rs](src/main.rs)
- [tests/test_pdb_num_rows.rs](tests/test_pdb_num_rows.rs)

</details>



## Purpose and Scope

This guide provides quick, practical examples for using the `rekordcrate` command-line tool to inspect Pioneer Rekordbox device exports. It demonstrates the five core commands and shows typical usage patterns for examining files on a Rekordbox USB drive.

For installation instructions, see [Installation](#2.1). For using rekordcrate as a library in your own Rust code, see [Library Quick Start](#2.3). For complete CLI command reference and advanced usage, see [CLI Commands Reference](#8.1) and [CLI Examples](#8.2).

## Prerequisites

This guide assumes you have either:
- Built the CLI tool from source: `cargo build --features=cli`
- Or installed it via cargo: `cargo install rekordcrate --features=cli`

The examples use `rekordcrate` to refer to the installed binary. If running from source, use `cargo run --features=cli --` instead.

## Command Structure Overview

The CLI tool provides five subcommands for inspecting different Rekordbox file formats:

```mermaid
graph TD
    CLI["rekordcrate CLI Binary"]
    CLI --> CMD1["list-playlists<br/>[Commands::ListPlaylists]"]
    CLI --> CMD2["dump-pdb<br/>[Commands::DumpPDB]"]
    CLI --> CMD3["dump-anlz<br/>[Commands::DumpANLZ]"]
    CLI --> CMD4["dump-setting<br/>[Commands::DumpSetting]"]
    CLI --> CMD5["dump-xml<br/>[Commands::DumpXML]"]
    
    CMD1 --> FN1["list_playlists()"]
    CMD2 --> FN2["dump_pdb()"]
    CMD3 --> FN3["dump_anlz()"]
    CMD4 --> FN4["dump_setting()"]
    CMD5 --> FN5["dump_xml()"]
    
    FN1 --> MOD1["pdb::Header<br/>pdb::PlaylistTreeNode"]
    FN2 --> MOD1
    FN3 --> MOD2["anlz::ANLZ"]
    FN4 --> MOD3["setting::Setting"]
    FN5 --> MOD4["xml::Document"]
```

**Sources:** [src/main.rs:25-60](), [src/main.rs:222-238]()

## Typical Rekordbox USB Drive Layout

Understanding where files are located on a Rekordbox USB drive helps identify which command to use:

```mermaid
graph TD
    USB["USB Drive Root"]
    
    USB --> PIONEER["PIONEER/"]
    USB --> CONTENTS["Contents/"]
    
    PIONEER --> REKORDBOX["rekordbox/"]
    PIONEER --> USBANLZ["USBANLZ/"]
    PIONEER --> SETTING1["DEVSETTING.DAT"]
    PIONEER --> SETTING2["MYSETTING.DAT"]
    PIONEER --> SETTING3["MYSETTING2.DAT"]
    PIONEER --> SETTING4["DJMMYSETTING.DAT"]
    
    REKORDBOX --> PDB1["export.pdb<br/>(Plain database)"]
    REKORDBOX --> PDB2["exportExt.pdb<br/>(Extended database)"]
    
    USBANLZ --> ANLZ_DIR["P016/0000875E/"]
    ANLZ_DIR --> ANLZ1["ANLZ0000.DAT"]
    ANLZ_DIR --> ANLZ2["ANLZ0000.EXT"]
    ANLZ_DIR --> ANLZ3["ANLZ0000.2EX"]
    
    CONTENTS --> AUDIO["Audio files<br/>(mp3, flac, etc.)"]
    
    PDB1 -.."dump-pdb".-> CMDPDB["rekordcrate dump-pdb"]
    PDB2 -.."dump-pdb --db-type ext".-> CMDPDB
    ANLZ1 -.."dump-anlz".-> CMDANLZ["rekordcrate dump-anlz"]
    SETTING1 -.."dump-setting".-> CMDSETTING["rekordcrate dump-setting"]
```

**Sources:** [README.md:13-30](), [src/main.rs:25-60]()

## Available Commands

| Command | Purpose | Primary File Format |
|---------|---------|---------------------|
| `list-playlists` | Display playlist folder hierarchy | `.pdb` files |
| `dump-pdb` | Parse and display database contents | `export.pdb`, `exportExt.pdb` |
| `dump-anlz` | Parse and display track analysis data | `.DAT`, `.EXT`, `.2EX` files |
| `dump-setting` | Parse and display device settings | `*SETTING.DAT` files |
| `dump-xml` | Parse and display XML playlist exports | `.xml` files |

**Sources:** [src/main.rs:25-60]()

## Command Examples

### Listing Playlists

The `list-playlists` command reads the playlist tree structure from a PDB file and displays it in a hierarchical format:

```bash
rekordcrate list-playlists /Volumes/USB/PIONEER/rekordbox/export.pdb
```

This command:
1. Opens the PDB file using `Header::read_args()` with `DatabaseType::Plain`
2. Filters tables for `PageType::Plain(PlainPageType::PlaylistTree)`
3. Reads all playlist tree nodes using `header.read_pages()`
4. Builds a hierarchical tree structure using `PlaylistTreeNodeId` as parent references
5. Displays folders (🗀) and playlists (🗎) with indentation

**Output format:** Tree structure with unicode folder/file icons and indentation levels.

**Sources:** [src/main.rs:62-129](), [README.md:13-19]()

### Dumping PDB Database Files

The `dump-pdb` command parses the complete database structure and displays all tables, pages, row groups, and rows:

```bash
# For export.pdb (Plain database type)
rekordcrate dump-pdb /Volumes/USB/PIONEER/rekordbox/export.pdb

# For exportExt.pdb (Extended database type)
rekordcrate dump-pdb /Volumes/USB/PIONEER/rekordbox/exportExt.pdb --db-type ext

# Let the tool guess the database type from filename
rekordcrate dump-pdb /Volumes/USB/PIONEER/rekordbox/export.pdb
```

The command includes automatic database type detection:
- If `--db-type` is not specified, it checks the filename
- `export.pdb` → `DatabaseType::Plain`
- `exportExt.pdb` → `DatabaseType::Ext`
- Warns if explicit flag conflicts with filename

**Output format:** Debug representation of `Header`, all tables with their `PageType`, and all rows including Track, Artist, Album, Playlist, etc.

**Sources:** [src/main.rs:139-167](), [src/main.rs:187-220](), [src/main.rs:40-47]()

### Dumping ANLZ Analysis Files

The `dump-anlz` command parses track analysis files containing waveforms, beatgrids, cues, and other metadata:

```bash
# Parse any ANLZ file variant
rekordcrate dump-anlz /Volumes/USB/PIONEER/USBANLZ/P016/0000875E/ANLZ0000.DAT
rekordcrate dump-anlz /Volumes/USB/PIONEER/USBANLZ/P016/0000875E/ANLZ0000.EXT
rekordcrate dump-anlz /Volumes/USB/PIONEER/USBANLZ/P016/0000875E/ANLZ0000.2EX
```

This command:
1. Opens the file and calls `ANLZ::read()`
2. Automatically handles XOR-encrypted sections (for Rekordbox 6+ files)
3. Parses all sections based on their `ContentKind`

**Output format:** Debug representation of the `ANLZ` struct, showing all sections including beatgrids, cue points, waveforms, and song structure.

**Sources:** [src/main.rs:131-137](), [README.md:20-23]()

### Dumping Setting Files

The `dump-setting` command parses device configuration files:

```bash
rekordcrate dump-setting /Volumes/USB/PIONEER/DEVSETTING.DAT
rekordcrate dump-setting /Volumes/USB/PIONEER/MYSETTING.DAT
rekordcrate dump-setting /Volumes/USB/PIONEER/MYSETTING2.DAT
rekordcrate dump-setting /Volumes/USB/PIONEER/DJMMYSETTING.DAT
```

The parser automatically:
1. Detects the setting file type based on content
2. Validates CRC checksums
3. Deserializes to the appropriate `SettingData` variant

**Output format:** Hexadecimal debug representation of the `Setting` struct with all configuration fields.

**Sources:** [src/main.rs:169-176](), [README.md:25-29]()

### Dumping XML Files

The `dump-xml` command parses Rekordbox XML playlist exports:

```bash
rekordcrate dump-xml /path/to/playlist.xml
```

This command deserializes the XML file using `quick_xml` into a `Document` struct containing collection and playlist information.

**Output format:** Debug representation of the `Document` struct with collection tracks and playlist hierarchies.

**Sources:** [src/main.rs:178-185](), [src/main.rs:54-59]()

## Command Execution Flow

```mermaid
graph LR
    USER["User invokes command"]
    USER --> PARSE["clap::Parser::parse()<br/>creates Cli struct"]
    PARSE --> MATCH["Match cli.command<br/>(Commands enum)"]
    
    MATCH --> C1["ListPlaylists"]
    MATCH --> C2["DumpPDB"]
    MATCH --> C3["DumpANLZ"]
    MATCH --> C4["DumpSetting"]
    MATCH --> C5["DumpXML"]
    
    C1 --> F1["list_playlists(&path)"]
    C2 --> GT["guess_db_type(&path, db_type)"]
    GT --> F2["dump_pdb(&path, db_type)"]
    C3 --> F3["dump_anlz(&path)"]
    C4 --> F4["dump_setting(&path)"]
    C5 --> F5["dump_xml(&path)"]
    
    F1 --> RES1["RekordcrateResult"]
    F2 --> RES2["RekordcrateResult"]
    F3 --> RES3["RekordcrateResult"]
    F4 --> RES4["RekordcrateResult"]
    F5 --> RES5["RekordcrateResult"]
    
    RES1 --> MAIN["main() returns Result"]
    RES2 --> MAIN
    RES3 --> MAIN
    RES4 --> MAIN
    RES5 --> MAIN
```

**Sources:** [src/main.rs:222-238](), [src/main.rs:17-23]()

## Understanding Command Output

All dump commands output Rust debug representations (`{:#?}` or `{:#04x?}` format) of the parsed data structures. The output shows:

| Command | Key Structures in Output |
|---------|-------------------------|
| `list-playlists` | Indented tree with `PlaylistTreeNode.name` fields |
| `dump-pdb` | `Header`, `Table`, `Page`, `RowGroup`, and various `Row` types (Track, Artist, etc.) |
| `dump-anlz` | `ANLZ` with sections: `BeatGrid`, `Cue`, `Waveform`, `SongStructure`, etc. |
| `dump-setting` | `Setting` with hexadecimal field values and `SettingData` variants |
| `dump-xml` | `Document`, `Collection`, `Playlists` with track and playlist metadata |

For compact, human-readable output, consider writing a custom application using rekordcrate as a library (see [Library Quick Start](#2.3)).

**Sources:** [src/main.rs:62-185]()

## Getting Help

View available commands and options:

```bash
# Show all available commands
rekordcrate --help

# Show help for a specific command
rekordcrate dump-pdb --help
rekordcrate list-playlists --help
```

The `--help` flag is implemented automatically by clap based on the `Commands` enum and struct field annotations.

**Sources:** [src/main.rs:17-60]()

## Next Steps

- **For detailed command reference:** See [CLI Commands Reference](#8.1) for complete option descriptions and [CLI Examples](#8.2) for advanced usage patterns
- **For library usage:** See [Library Quick Start](#2.3) to use rekordcrate in your own Rust applications
- **For understanding the formats:** See [PDB Database Format](#4), [ANLZ Analysis Format](#5), [Setting Files](#6), and [XML Format](#7)
- **For contributing:** See [Development Guide](#10) for building, testing, and contributing to the project

**Sources:** [README.md:1-53](), [src/main.rs:1-239]()

---

# Page: Library Quick Start

# Library Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [src/lib.rs](src/lib.rs)
- [src/xor.rs](src/xor.rs)

</details>



This page provides quick examples of using `rekordcrate` as a Rust library in your own applications. For command-line usage, see [Command-Line Quick Start](#2.2). For detailed API documentation, see [API Reference](#9).

The `rekordcrate` library provides parser modules for four Pioneer Rekordbox file formats: PDB database files (most important), ANLZ analysis files, Setting configuration files, and XML playlist exports. Each module exposes Rust structs that can be deserialized from binary or XML data using standard Rust I/O traits.

## Adding the Dependency

Add `rekordcrate` to your `Cargo.toml`:

```toml
[dependencies]
rekordcrate = "0.3"
```

The library is feature-gated. By default, the `cli` feature is enabled, which includes the command-line tool dependencies. If you only need the library functionality, disable default features:

```toml
[dependencies]
rekordcrate = { version = "0.3", default-features = false }
```

**Sources:** [Cargo.toml:1-38]()

## Module Organization

The library is organized into four primary parsing modules plus shared utilities:

```mermaid
graph TB
    subgraph "rekordcrate Library Entry Point"
        LIB["lib.rs<br/>Public API"]
    end
    
    subgraph "Primary Parser Modules"
        PDB["pdb<br/>Database Files<br/>export.pdb, exportExt.pdb"]
        ANLZ["anlz<br/>Analysis Files<br/>ANLZ*.DAT"]
        SETTING["setting<br/>Configuration Files<br/>*SETTING.DAT"]
        XML["xml<br/>Playlist Exports<br/>*.xml"]
    end
    
    subgraph "Shared Infrastructure"
        UTIL["util<br/>RekordcrateError<br/>RekordcrateResult"]
        XOR["xor (internal)<br/>XorStream<br/>Encryption support"]
    end
    
    LIB -->|"pub mod"| PDB
    LIB -->|"pub mod"| ANLZ
    LIB -->|"pub mod"| SETTING
    LIB -->|"pub mod"| XML
    LIB -->|"pub mod"| UTIL
    LIB -->|"pub(crate) mod"| XOR
    
    LIB -->|"pub use"| ERROR["Error type alias"]
    LIB -->|"pub use"| RESULT["Result type alias"]
    
    ERROR -.references.-> UTIL
    RESULT -.references.-> UTIL
    
    ANLZ -.uses internally.-> XOR
    
    PDB -.depends on.-> BINRW["binrw crate"]
    ANLZ -.depends on.-> BINRW
    SETTING -.depends on.-> BINRW
    XML -.depends on.-> QUICKXML["quick-xml crate"]
```

**Sources:** [src/lib.rs:1-35]()

## Basic Usage Pattern

All parsing modules follow a similar pattern using binrw's declarative binary I/O:

```mermaid
graph LR
    subgraph "Your Application"
        APP["Application Code"]
    end
    
    subgraph "File System"
        FILE["File on Disk<br/>Binary or XML"]
    end
    
    subgraph "Rust I/O Layer"
        READER["std::io::Read<br/>BufReader, File, etc."]
    end
    
    subgraph "rekordcrate Parsing"
        PARSE["BinRead::read()<br/>or<br/>quick_xml::de::from_reader()"]
        STRUCT["Rust Struct<br/>Header, ANLZ, Setting, etc."]
    end
    
    subgraph "Data Access"
        ITER["Iterate<br/>Tables, Pages, Rows"]
        ACCESS["Access Fields<br/>artist_id, tempo, etc."]
        SERIALIZE["Serialize<br/>serde support"]
    end
    
    APP -->|"open"| FILE
    FILE -->|"std::fs::File"| READER
    READER -->|"pass to"| PARSE
    PARSE -->|"deserializes into"| STRUCT
    STRUCT -->|"methods"| ITER
    STRUCT -->|"public fields"| ACCESS
    STRUCT -->|"serde::Serialize"| SERIALIZE
    
    PARSE -.RekordcrateResult.-> ERROR_HANDLE["Error Handling<br/>RekordcrateError"]
```

**Sources:** [src/lib.rs:26-34]()

## Parsing PDB Database Files

The `pdb` module is the most important component, parsing the hierarchical database structure.

### PDB File Structure

```mermaid
graph TD
    subgraph "PDB Parsing Flow"
        FILE["export.pdb or exportExt.pdb"]
        OPEN["std::fs::File::open()"]
        BUFREADER["BufReader::new()"]
        HEADER["pdb::Header::read()"]
        PAGES["header.read_pages()"]
    end
    
    subgraph "Data Structures"
        HEADER_STRUCT["Header<br/>page_size<br/>num_tables<br/>sequence<br/>DatabaseType"]
        TABLE["Table<br/>table_type: TableType<br/>first_page<br/>last_page"]
        PAGE["Page<br/>page_type: PageType<br/>row groups"]
        ROW["Row enum<br/>Track, Artist, Album<br/>Playlist, Genre, etc."]
    end
    
    subgraph "Access Patterns"
        ITER_TABLES["Iterate tables"]
        ITER_PAGES["Iterate pages"]
        ITER_ROWS["Iterate rows"]
        MATCH_ROW["Match Row variants"]
    end
    
    FILE --> OPEN
    OPEN --> BUFREADER
    BUFREADER --> HEADER
    HEADER --> HEADER_STRUCT
    HEADER_STRUCT --> PAGES
    PAGES --> TABLE
    TABLE --> PAGE
    PAGE --> ROW
    
    HEADER_STRUCT --> ITER_TABLES
    ITER_TABLES --> ITER_PAGES
    ITER_PAGES --> ITER_ROWS
    ITER_ROWS --> MATCH_ROW
```

The basic steps to parse a PDB file:

1. Open the file with `std::fs::File::open()`
2. Wrap it in a `BufReader` for performance
3. Call `pdb::Header::read()` using binrw's `BinRead` trait
4. Use `header.read_pages()` to read table contents
5. Iterate through tables, pages, and rows

**Sources:** [src/pdb/mod.rs](src/pdb/mod.rs), [src/lib.rs:27]()

### PDB Row Types

The `Row` enum represents all possible row types in the database:

| Row Variant | Purpose | Key Fields |
|-------------|---------|------------|
| `Row::Track` | Track metadata | `artist_id`, `album_id`, `title`, `tempo` |
| `Row::Artist` | Artist names | `name` (DeviceSQLString) |
| `Row::Album` | Album information | `name`, `artist_id` |
| `Row::Genre` | Genre labels | `name` |
| `Row::Label` | Record labels | `name` |
| `Row::Key` | Musical keys | `name` |
| `Row::Playlist` | Playlist entries | `track_id`, `playlist_id` |
| `Row::PlaylistTree` | Playlist hierarchy | `parent_id`, `name` |
| `Row::Artwork` | Album artwork | `path` |
| `Row::Color` | Track colors | `color_id`, `color_code` |
| `Row::History` | Playback history | `track_id`, `timestamp` |

**Sources:** See page [4.3](#4.3) for detailed row type documentation.

### Working with PDB Data

After parsing, you can access the data through standard Rust patterns:

- **Tables**: The `Header` contains a vector of `Table` structs
- **Pages**: Call `header.read_pages()` with a reader to get page contents
- **Rows**: Pages contain vectors of `Row` enum variants
- **Foreign Keys**: Track rows reference artists/albums/genres via ID fields

**Sources:** [src/pdb/mod.rs](src/pdb/mod.rs)

## Parsing ANLZ Analysis Files

The `anlz` module parses track analysis data including waveforms, beatgrids, and cue points.

```mermaid
graph TD
    subgraph "ANLZ File Types"
        DAT["ANLZ*.DAT<br/>Main analysis"]
        EXT["ANLZ*.EXT<br/>Extended data"]
        E2X["ANLZ*.2EX<br/>Rekordbox 6+ data"]
    end
    
    subgraph "ANLZ Structure"
        FILE["Analysis File"]
        ANLZ_STRUCT["anlz::ANLZ<br/>sections: Vec<Section>"]
        SECTION["Section<br/>tag: Tag<br/>data: ContentKind"]
    end
    
    subgraph "Section Types (ContentKind)"
        BEATGRID["BeatGrid<br/>beat positions"]
        CUES["CueList<br/>hot cues, memory"]
        WAVEFORM["Waveforms<br/>preview, detail"]
        STRUCTURE["SongStructure<br/>phrases, encrypted"]
        PATH["FilePath<br/>track location"]
    end
    
    DAT --> FILE
    EXT --> FILE
    E2X --> FILE
    
    FILE -->|"ANLZ::read()"| ANLZ_STRUCT
    ANLZ_STRUCT --> SECTION
    SECTION --> BEATGRID
    SECTION --> CUES
    SECTION --> WAVEFORM
    SECTION --> STRUCTURE
    SECTION --> PATH
```

ANLZ files have a section-based format. Each `Section` has a `Tag` identifying its type and a `ContentKind` enum containing the parsed data.

### ANLZ Section Types

The `ContentKind` enum variants:

- **`BeatGrid`**: Beat positions for tempo analysis
- **`CueList`**: Hot cues and memory cues with position, color, label
- **`WaveformPreview`**: Low-resolution waveform for browser
- **`WaveformDetail`**: High-resolution waveform for deck display
- **`WaveformColor`**: Color waveform data
- **`SongStructure`**: Phrase analysis (intro, verse, chorus, etc.)
- **`FilePath`**: Original file path

**Sources:** [src/anlz/mod.rs](src/anlz/mod.rs)

### ANLZ Encryption

`SongStructure` sections in Rekordbox 6+ files are XOR-encrypted. The `anlz` module automatically handles decryption using the internal `xor` module's `XorStream` wrapper.

**Sources:** [src/xor.rs:1-89](), see [ANLZ Encryption](#5.3) for details.

## Parsing Setting Files

The `setting` module parses device configuration files.

```mermaid
graph TD
    subgraph "Setting File Types"
        DEVSETTING["DEVSETTING.DAT<br/>Device preferences"]
        MYSETTING["MYSETTING.DAT<br/>User preferences (old)"]
        MYSETTING2["MYSETTING2.DAT<br/>User preferences (new)"]
        DJMMYSETTING["DJMMYSETTING.DAT<br/>Mixer preferences"]
    end
    
    subgraph "Setting Structure"
        FILE["Setting File"]
        SETTING["setting::Setting<br/>file_type: FileType<br/>data: SettingData<br/>crc: u16"]
    end
    
    subgraph "Setting Data Variants"
        DEVDATA["DevSetting<br/>Device settings"]
        MYDATA["MySetting<br/>Old user format"]
        MYDATA2["MySetting2<br/>New user format"]
        DJMDATA["DjmMySetting<br/>Mixer settings"]
    end
    
    subgraph "Validation"
        CRC["CRC16 Checksum<br/>Automatic validation"]
    end
    
    DEVSETTING --> FILE
    MYSETTING --> FILE
    MYSETTING2 --> FILE
    DJMMYSETTING --> FILE
    
    FILE -->|"Setting::read()"| SETTING
    SETTING --> DEVDATA
    SETTING --> MYDATA
    SETTING --> MYDATA2
    SETTING --> DJMDATA
    
    SETTING -.validates.-> CRC
```

Setting files include a CRC16 checksum that is automatically validated during parsing. The `SettingData` enum contains different variants for each file type.

**Sources:** [src/setting/mod.rs](src/setting/mod.rs), see [Setting Files](#6) for details.

## Parsing XML Files

The `xml` module parses Rekordbox playlist exports using the `quick-xml` crate with serde deserialization.

```mermaid
graph TD
    subgraph "XML Structure"
        FILE["playlist.xml"]
        DOC["xml::Document<br/>Root element"]
        COLLECTION["Collection<br/>Vector of Track"]
        PLAYLISTS["Playlists<br/>Playlist tree"]
    end
    
    subgraph "XML Elements"
        TRACK["Track<br/>TrackID, Location<br/>Artist, Name, etc."]
        PLAYLIST["Playlist<br/>Name, Entries, Children"]
        NODE["Node<br/>Playlist hierarchy"]
    end
    
    FILE -->|"quick_xml::de::from_reader()"| DOC
    DOC --> COLLECTION
    DOC --> PLAYLISTS
    COLLECTION --> TRACK
    PLAYLISTS --> PLAYLIST
    PLAYLIST --> NODE
```

Unlike the binary formats, XML parsing uses `quick-xml` with serde rather than binrw. The `Document` struct represents the root element and can be deserialized directly from a reader.

**Sources:** [src/xml/mod.rs](src/xml/mod.rs), [Cargo.toml:21]()

## Error Handling

All parsing operations return `RekordcrateResult<T>`, which is a type alias for `Result<T, RekordcrateError>`.

```mermaid
graph TD
    subgraph "Error Type Hierarchy"
        RESULT["RekordcrateResult<T><br/>Type alias"]
        ERROR["RekordcrateError<br/>Main error enum"]
    end
    
    subgraph "Error Sources"
        IO["I/O errors<br/>file not found, etc."]
        BINRW["binrw errors<br/>parsing failures"]
        XML_ERR["quick-xml errors<br/>XML parsing"]
        CRC_ERR["CRC validation<br/>checksum mismatch"]
    end
    
    subgraph "Usage Pattern"
        PARSE["parse_file()?"]
        PROPAGATE["? operator propagates"]
        HANDLE["match or map_err()"]
    end
    
    RESULT -.is.-> ERROR
    ERROR -.wraps.-> IO
    ERROR -.wraps.-> BINRW
    ERROR -.wraps.-> XML_ERR
    ERROR -.wraps.-> CRC_ERR
    
    PARSE --> PROPAGATE
    PROPAGATE --> HANDLE
```

### Error Handling Pattern

The standard pattern for error handling:

1. Use the `?` operator to propagate errors up the call stack
2. At the top level, either match on the error or use `map_err()` to convert it
3. The library re-exports error types from `util`: `rekordcrate::Error` and `rekordcrate::Result`

**Sources:** [src/lib.rs:33-34](), [src/util.rs](src/util.rs), see [Error Handling](#9.1) for details.

## Serialization Support

All major data structures implement `serde::Serialize`, enabling conversion to JSON, YAML, or other formats. Some structures also implement `serde::Deserialize`.

The PDB module supports bidirectional serialization - you can both read and write PDB files using binrw's `BinRead` and `BinWrite` traits. This allows modifying database contents and writing them back to disk.

**Sources:** [Cargo.toml:22](), see [Serialization with serde](#9.3) for details.

## Code Example Structure

A typical application using rekordcrate would:

1. Import the necessary modules: `use rekordcrate::pdb::Header;`
2. Open a file: `let file = std::fs::File::open("export.pdb")?;`
3. Create a buffered reader: `let mut reader = std::io::BufReader::new(file);`
4. Parse the data: `let header = Header::read(&mut reader)?;`
5. Access the parsed structures: `for table in &header.tables { ... }`
6. Handle foreign key relationships by matching row IDs
7. Use pattern matching on enum variants: `match row { Row::Track(track) => ... }`

**Sources:** [src/pdb/mod.rs](src/pdb/mod.rs), [src/anlz/mod.rs](src/anlz/mod.rs)

## Next Steps

- For detailed PDB format documentation, see [PDB Database Format](#4)
- For ANLZ format details, see [ANLZ Analysis Format](#5)
- For complete API documentation, see [API Reference](#9)
- For command-line tool usage, see [Command-Line Interface](#8)

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [src/lib.rs](src/lib.rs)
- [src/xor.rs](src/xor.rs)

</details>



## Purpose and Scope

This document describes the high-level architecture of rekordcrate, including its module organization, design patterns, dependencies, and how different components fit together. For details on specific file formats, see [PDB Database Format](#4), [ANLZ Analysis Format](#5), [Setting Files](#6), and [XML Format](#7). For information about using the library or CLI, see [Getting Started](#2) and [API Reference](#9).

## Module Organization

The rekordcrate library is organized into five public modules and one internal module, each handling a specific Rekordbox file format or providing shared functionality. The [src/lib.rs:26-31]() file defines this structure:

```mermaid
graph TB
    subgraph "rekordcrate Crate"
        LibRoot["lib.rs<br/>Public API Root"]
        
        PdbMod["pdb module<br/>(pub mod)"]
        AnlzMod["anlz module<br/>(pub mod)"]
        SettingMod["setting module<br/>(pub mod)"]
        XmlMod["xml module<br/>(pub mod)"]
        UtilMod["util module<br/>(pub mod)"]
        XorMod["xor module<br/>(pub crate mod)"]
        
        LibRoot --> PdbMod
        LibRoot --> AnlzMod
        LibRoot --> SettingMod
        LibRoot --> XmlMod
        LibRoot --> UtilMod
        LibRoot --> XorMod
        
        ErrorReexport["Re-exported:<br/>RekordcrateError"]
        ResultReexport["Re-exported:<br/>RekordcrateResult"]
        
        LibRoot --> ErrorReexport
        LibRoot --> ResultReexport
    end
    
    subgraph "File Formats Handled"
        PdbFiles["*.pdb files<br/>Database tables"]
        AnlzFiles["ANLZ*.DAT files<br/>Track analysis"]
        SettingFiles["*SETTING.DAT files<br/>Device configuration"]
        XmlFiles["*.xml files<br/>Playlist exports"]
    end
    
    PdbMod -.parses.-> PdbFiles
    AnlzMod -.parses.-> AnlzFiles
    SettingMod -.parses.-> SettingFiles
    XmlMod -.parses.-> XmlFiles
    
    AnlzMod -.uses.-> XorMod
```

**Module Responsibilities:**

| Module | Visibility | Purpose | Primary File Types |
|--------|-----------|---------|-------------------|
| `pdb` | Public | Parse hierarchical database structures with Header→Table→Page→Row layout | `export.pdb`, `exportExt.pdb` |
| `anlz` | Public | Parse track analysis data including beatgrids, cues, waveforms, song structure | `ANLZ*.DAT`, `*.EXT`, `*.2EX` |
| `setting` | Public | Parse device and user configuration with CRC validation | `DEVSETTING.DAT`, `MYSETTING.DAT`, `MYSETTING2.DAT`, `DJMMYSETTING.DAT` |
| `xml` | Public | Parse XML-based playlist exports | `*.xml` |
| `util` | Public | Shared error types and utility functions | N/A |
| `xor` | Internal | XOR stream encryption/decryption for ANLZ files | N/A |

**Sources:** [src/lib.rs:1-35](), High-Level System Architecture Diagrams

## Core Design Patterns

### Declarative Binary Parsing with binrw

The library uses the `binrw` crate as its core parsing strategy. All binary formats (PDB, ANLZ, Setting) define their structures using `binrw` derive macros, which provide both deserialization (`BinRead`) and serialization (`BinWrite`) capabilities.

```mermaid
graph LR
    subgraph "Parsing Strategy"
        BinaryFile["Binary File<br/>(bytes on disk)"]
        BinrwReader["binrw::BinRead<br/>trait"]
        RustStruct["Rust Struct<br/>(strongly typed)"]
        BinrwWriter["binrw::BinWrite<br/>trait"]
        
        BinaryFile -->|"read()"| BinrwReader
        BinrwReader -->|"deserialize"| RustStruct
        RustStruct -->|"serialize"| BinrwWriter
        BinrwWriter -->|"write()"| BinaryFile
    end
    
    subgraph "Implementation Examples"
        PdbHeader["pdb::Header"]
        AnlzStruct["anlz::ANLZ"]
        SettingStruct["setting::Setting"]
        
        BinrwReader -.implemented by.-> PdbHeader
        BinrwReader -.implemented by.-> AnlzStruct
        BinrwReader -.implemented by.-> SettingStruct
    end
    
    subgraph "Dependencies"
        ArrayInit["array-init"]
        Bytemuck["bytemuck"]
        BinrwDerive["binrw_derive"]
        
        BinrwReader -.uses.-> ArrayInit
        BinrwReader -.uses.-> Bytemuck
        BinrwReader -.uses.-> BinrwDerive
    end
```

**Key Characteristics:**
- **Declarative syntax:** Structures define their binary layout using `#[derive(BinRead, BinWrite)]` attributes
- **Bidirectional:** Same structures support both reading and writing
- **Type-safe:** Compile-time guarantees about structure sizes and alignment
- **Attribute-driven:** Advanced parsing logic specified via `#[br(...)]` and `#[bw(...)]` attributes

**Sources:** [Cargo.toml:15](), [Cargo.lock:86-94](), Dependency and Module Hierarchy diagram

### Serde Integration

All parsed structures derive `serde::Serialize` to enable conversion to various output formats (JSON, YAML, etc.). This is used extensively by the CLI tool.

```mermaid
graph LR
    subgraph "Serialization Pipeline"
        ParsedData["Parsed Structure<br/>#derive Serialize"]
        SerdeFramework["serde framework"]
        JsonOutput["JSON Output"]
        DebugOutput["Debug/Display Output"]
        
        ParsedData --> SerdeFramework
        SerdeFramework --> JsonOutput
        ParsedData --> DebugOutput
    end
    
    subgraph "CLI Usage"
        DumpPdb["dump-pdb command"]
        DumpAnlz["dump-anlz command"]
        DumpSetting["dump-setting command"]
        DumpXml["dump-xml command"]
        
        DumpPdb -.serializes via.-> SerdeFramework
        DumpAnlz -.serializes via.-> SerdeFramework
        DumpSetting -.serializes via.-> SerdeFramework
        DumpXml -.serializes via.-> SerdeFramework
    end
```

**Sources:** [Cargo.toml:22](), [Cargo.lock:460-487]()

## Dependency Architecture

The library maintains a clean separation between core parsing logic and optional CLI functionality through feature flags.

```mermaid
graph TB
    subgraph "Core Dependencies"
        Binrw["binrw 0.15<br/>Binary parsing"]
        QuickXml["quick-xml 0.38.3<br/>XML parsing"]
        Serde["serde 1.0<br/>Serialization"]
        Chrono["chrono 0.4<br/>Date/time handling"]
        Crc16["crc16 0.4<br/>Checksums"]
        ModularBitfield["modular-bitfield 0.12<br/>Bit manipulation"]
        ParseDisplay["parse-display 0.10<br/>String parsing"]
        Thiserror["thiserror 2.0<br/>Error types"]
    end
    
    subgraph "Feature-Gated Dependencies"
        Clap["clap 4.5<br/>CLI parsing<br/>(optional)"]
    end
    
    subgraph "Build Dependencies"
        Glob["glob 0.3<br/>Test generation"]
    end
    
    subgraph "Dev Dependencies"
        PrettyHex["pretty-hex 0.4<br/>Debug output"]
        PrettyAssertions["pretty_assertions 1<br/>Test assertions"]
    end
    
    subgraph "rekordcrate Modules"
        PdbModule["pdb module"]
        AnlzModule["anlz module"]
        SettingModule["setting module"]
        XmlModule["xml module"]
        UtilModule["util module"]
        CliMain["CLI binary<br/>src/main.rs"]
    end
    
    PdbModule --> Binrw
    PdbModule --> Serde
    PdbModule --> ModularBitfield
    
    AnlzModule --> Binrw
    AnlzModule --> Serde
    
    SettingModule --> Binrw
    SettingModule --> Serde
    SettingModule --> Crc16
    
    XmlModule --> QuickXml
    XmlModule --> Serde
    
    UtilModule --> Thiserror
    UtilModule --> Chrono
    
    PdbModule --> UtilModule
    AnlzModule --> UtilModule
    SettingModule --> UtilModule
    XmlModule --> UtilModule
    
    CliMain --> Clap
    CliMain --> PdbModule
    CliMain --> AnlzModule
    CliMain --> SettingModule
    CliMain --> XmlModule
```

**Dependency Rationale:**

| Dependency | Purpose | Used By |
|-----------|---------|---------|
| `binrw` | Declarative binary parsing and serialization | `pdb`, `anlz`, `setting` |
| `quick-xml` | XML parsing with serde integration | `xml` |
| `serde` | Serialization framework for all data types | All modules |
| `chrono` | DateTime handling for timestamps in databases | All modules |
| `crc16` | CRC checksum validation for Setting files | `setting` |
| `modular-bitfield` | Compact bitfield representations | `pdb` |
| `parse-display` | Derive-based string parsing/formatting | Various |
| `thiserror` | Ergonomic error type definitions | `util` |
| `clap` (optional) | Command-line argument parsing | CLI only |
| `glob` (build-time) | Test file discovery for test generation | `build.rs` |

**Sources:** [Cargo.toml:14-29](), [Cargo.lock:1-775]()

## Feature Flags and Build Configuration

The library uses Cargo features to control optional functionality, primarily the CLI tool.

```mermaid
graph TB
    subgraph "Cargo Features"
        DefaultFeature["default feature"]
        CliFeature["cli feature"]
        
        DefaultFeature --> CliFeature
    end
    
    subgraph "Build Outcomes"
        LibraryOnly["Library-only build<br/>--no-default-features"]
        LibraryWithCli["Library + CLI build<br/>default"]
        
        CliFeature -.enables.-> LibraryWithCli
    end
    
    subgraph "Binary Targets"
        BinaryTarget["[[bin]]<br/>name = rekordcrate<br/>required-features = cli"]
        
        CliFeature -.required by.-> BinaryTarget
        BinaryTarget --> LibraryWithCli
    end
    
    subgraph "Dependencies Affected"
        ClapDependency["clap<br/>optional = true"]
        
        CliFeature -.activates.-> ClapDependency
    end
```

**Configuration Details:**

The [Cargo.toml:31-37]() file defines:
- **`default` feature:** Enables `cli` by default
- **`cli` feature:** Pulls in `clap` dependency and enables binary compilation
- **Binary target:** Requires `cli` feature to build

**Usage Examples:**
```bash
# Library only (no CLI dependencies)
cargo build --lib --no-default-features

# Library + CLI (default)
cargo build

# CLI binary only
cargo build --bin rekordcrate
```

**Sources:** [Cargo.toml:31-37](), CLI and Library Integration diagram

## Error Handling System

All modules share a unified error handling system defined in the `util` module. The [src/lib.rs:33-34]() file re-exports these types at the crate root for convenience.

```mermaid
graph TB
    subgraph "Error Type Hierarchy"
        RekordcrateError["RekordcrateError<br/>(enum)"]
        
        IoVariant["Io(std::io::Error)"]
        BinrwVariant["Binrw(binrw::Error)"]
        XmlVariant["Xml(quick_xml::Error)"]
        Crc16Variant["Crc16(String)"]
        InvalidDataVariant["InvalidData(String)"]
        
        RekordcrateError --> IoVariant
        RekordcrateError --> BinrwVariant
        RekordcrateError --> XmlVariant
        RekordcrateError --> Crc16Variant
        RekordcrateError --> InvalidDataVariant
    end
    
    subgraph "Type Aliases"
        RekordcrateResult["RekordcrateResult&lt;T&gt;<br/>= Result&lt;T, RekordcrateError&gt;"]
    end
    
    subgraph "Usage in Modules"
        PdbFunctions["pdb::Header::read_pages()"]
        AnlzFunctions["anlz::ANLZ::parse()"]
        SettingFunctions["setting::Setting::from_bytes()"]
        XmlFunctions["xml::Document::from_reader()"]
        
        PdbFunctions -.returns.-> RekordcrateResult
        AnlzFunctions -.returns.-> RekordcrateResult
        SettingFunctions -.returns.-> RekordcrateResult
        XmlFunctions -.returns.-> RekordcrateResult
    end
    
    subgraph "Error Conversion"
        ThiserrorDerive["#derive Error<br/>thiserror crate"]
        StdError["std::error::Error"]
        
        RekordcrateError --> ThiserrorDerive
        ThiserrorDerive --> StdError
    end
```

**Error Handling Patterns:**
- **Unified type:** All public functions return `RekordcrateResult<T>`
- **Automatic conversion:** `thiserror` provides `From` implementations for underlying errors
- **Contextual information:** Each error variant carries relevant context (file paths, offsets, etc.)
- **Display implementation:** All errors have human-readable messages

**Sources:** [src/lib.rs:33-34](), Data Flow and File Processing Pipeline diagram

## Integration Points

### Internal Module Dependencies

```mermaid
graph TB
    subgraph "Module Dependency Graph"
        Util["util module<br/>Error types, common functions"]
        Xor["xor module<br/>XOR stream encryption"]
        
        Pdb["pdb module<br/>Database parsing"]
        Anlz["anlz module<br/>Analysis parsing"]
        Setting["setting module<br/>Config parsing"]
        Xml["xml module<br/>XML parsing"]
    end
    
    Pdb --> Util
    Anlz --> Util
    Anlz --> Xor
    Setting --> Util
    Xml --> Util
    
    subgraph "Visibility"
        PublicApi["Public API:<br/>pdb, anlz, setting,<br/>xml, util"]
        InternalApi["Internal API:<br/>xor"]
        
        Xor -.marked as.-> InternalApi
    end
```

**Key Dependencies:**
- **All modules → `util`:** Shared error types, utility functions
- **`anlz` → `xor`:** Song structure encryption (Rekordbox 6+)
- **`xor` visibility:** Marked `pub(crate)` in [src/lib.rs:31](), making it internal-only

### External Library Usage

The library is designed for two usage patterns:

```mermaid
graph LR
    subgraph "Library Usage Pattern"
        ExternalApp["External Application"]
        CrateImport["use rekordcrate"]
        
        ExternalApp --> CrateImport
        
        PdbApi["rekordcrate::pdb::*"]
        AnlzApi["rekordcrate::anlz::*"]
        SettingApi["rekordcrate::setting::*"]
        XmlApi["rekordcrate::xml::*"]
        ErrorTypes["rekordcrate::Error<br/>rekordcrate::Result"]
        
        CrateImport --> PdbApi
        CrateImport --> AnlzApi
        CrateImport --> SettingApi
        CrateImport --> XmlApi
        CrateImport --> ErrorTypes
    end
    
    subgraph "CLI Usage Pattern"
        CliUser["User"]
        BinaryTool["rekordcrate CLI binary"]
        Commands["dump-pdb<br/>dump-anlz<br/>dump-setting<br/>dump-xml<br/>list-playlists"]
        
        CliUser --> BinaryTool
        BinaryTool --> Commands
        Commands --> PdbApi
        Commands --> AnlzApi
        Commands --> SettingApi
        Commands --> XmlApi
    end
```

**Library API Surface:**
- **Parsing functions:** Each module provides entry points to parse files from `Read` streams
- **Type exports:** All row types, section types, and configuration structures are public
- **Error handling:** Unified `Result` and `Error` types for consistent error propagation
- **Serialization:** All structures implement `Serialize` for flexible output formats

**CLI Interface:**
- **Feature-gated:** Only built when `cli` feature is enabled
- **Command-based:** Five commands for different file types (see [CLI Commands Reference](#8.1))
- **Output formats:** Pretty-printed debug output and JSON serialization

**Sources:** [src/lib.rs:1-35](), [README.md:13-31](), CLI and Library Integration diagram

## Build System

The [build.rs]() script generates parameterized tests at compile time by scanning test data directories and applying templates. This system is documented in detail in [Build System](#10.1).

```mermaid
graph LR
    subgraph "Build-Time Test Generation"
        BuildScript["build.rs"]
        TestData["data/ directory"]
        Templates["tests/*.rs.in"]
        
        BuildScript -->|scans| TestData
        BuildScript -->|reads| Templates
        BuildScript -->|generates| GeneratedTests["OUT_DIR/tests_*.rs"]
    end
    
    subgraph "Test Execution"
        CargoTest["cargo test"]
        GeneratedTests --> CargoTest
        ManualTests["tests/test_*.rs"] --> CargoTest
    end
```

**Sources:** Build and Test Infrastructure diagram, [Cargo.toml:24-25]()

## Summary

The rekordcrate architecture follows these key principles:

1. **Modularity:** Each file format has a dedicated module with clear responsibilities
2. **Declarative parsing:** `binrw` provides type-safe, bidirectional binary parsing
3. **Unified error handling:** Shared error types across all modules
4. **Optional CLI:** Feature-gated binary tool built on top of library functionality
5. **Serialization support:** All structures can be serialized via `serde`
6. **Internal encapsulation:** Encryption utilities kept internal via `pub(crate)`

This design enables rekordcrate to serve as both a standalone CLI tool for inspecting Rekordbox files and a library for building DJ software integrations.

**Sources:** [src/lib.rs:1-35](), [Cargo.toml:1-38](), All architecture diagrams

---

# Page: PDB Database Format

# PDB Database Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/pdb/unit_tests/artworks_page.bin](data/pdb/unit_tests/artworks_page.bin)
- [data/pdb/unit_tests/playlist_tree_page.bin](data/pdb/unit_tests/playlist_tree_page.bin)
- [src/pdb/ext.rs](src/pdb/ext.rs)
- [src/pdb/mod.rs](src/pdb/mod.rs)
- [src/pdb/offset_array.rs](src/pdb/offset_array.rs)
- [src/pdb/test.rs](src/pdb/test.rs)

</details>



## Purpose and Scope

This page provides comprehensive documentation of the PDB (Pioneer DeviceSQL Database) format, which is the most important and complex file type handled by rekordcrate. PDB files store the complete database of tracks, artists, albums, playlists, and other metadata that CDJ/XDJ players use to navigate and display music library information.

This page covers the overall architecture, file structure, and core concepts of the PDB format. For detailed information on specific aspects:
- [PDB Overview and File Structure](#4.1) - detailed file layout and header information
- [PDB Data Model](#4.2) - deep dive into Tables, Pages, and RowGroups
- [PDB Row Types](#4.3) - comprehensive documentation of all row types and fields
- [PDB Relationships](#4.4) - foreign key relationships and data associations
- [String Encoding (DeviceSQLString)](#4.5) - text encoding and ISRC handling
- [Complex Field Layouts (OffsetArrayContainer)](#4.6) - variable-length field management

## What are PDB Files

PDB files are binary database exports created by Pioneer's Rekordbox DJ software for use on CDJ/XDJ hardware players. When a USB drive is prepared for DJ use, Rekordbox writes one or more PDB files to `/PIONEER/rekordbox/` containing all the metadata needed for track browsing, playlist navigation, and search functionality on the hardware.

Two types of PDB files exist:
- **`export.pdb`** - Standard database containing tracks, artists, albums, playlists, and related metadata
- **`exportExt.pdb`** - Extended database containing tag/category information for advanced track organization

Sources: [src/pdb/mod.rs:9-19](), [README.md:7-8]()

## File Format Overview

PDB files implement a custom hierarchical database format with a four-level structure:

```mermaid
graph TD
    Header["Header<br/>(single, at file start)"]
    Table1["Table 0<br/>(Tracks)"]
    Table2["Table 1<br/>(Genres)"]
    Table3["Table 2<br/>(Artists)"]
    TableN["Table N<br/>(other types)"]
    
    Page1_1["First Page"]
    Page1_2["Second Page"]
    Page1_N["Last Page"]
    
    RowGroup1["RowGroup 1<br/>(up to 16 rows)"]
    RowGroup2["RowGroup 2"]
    RowGroupN["RowGroup N"]
    
    Row1["Row 1"]
    Row2["Row 2"]
    Row16["Row 16"]
    
    Header --> Table1
    Header --> Table2
    Header --> Table3
    Header --> TableN
    
    Table1 --> Page1_1
    Page1_1 -.next_page.-> Page1_2
    Page1_2 -.next_page.-> Page1_N
    
    Page1_2 --> RowGroup1
    Page1_2 --> RowGroup2
    Page1_2 --> RowGroupN
    
    RowGroup1 --> Row1
    RowGroup1 --> Row2
    RowGroup1 --> Row16
    
    style Header fill:#f9f9f9
    style Table1 fill:#f9f9f9
    style Page1_2 fill:#f9f9f9
    style RowGroup1 fill:#f9f9f9
```

**Diagram: Four-Level Hierarchy of PDB Structure**

Each level serves a specific purpose:

1. **Header** - Contains file-level metadata and the list of all tables
2. **Table** - Represents a collection of rows of a single type, implemented as a linked list of pages
3. **Page** - Fixed-size block (typically 4096 bytes) containing multiple row groups
4. **RowGroup** - Container for up to 16 rows with presence flags indicating which rows exist

Sources: [src/pdb/mod.rs:140-161](), [src/pdb/mod.rs:264-372](), [src/pdb/mod.rs:408-433]()

## Database Types and Page Types

The `DatabaseType` enum distinguishes between the two file types:

```mermaid
graph LR
    subgraph "export.pdb"
        Plain["DatabaseType::Plain"]
        PlainPages["PlainPageType variants:<br/>Tracks, Genres, Artists,<br/>Albums, Labels, Keys,<br/>Colors, PlaylistTree,<br/>PlaylistEntries, etc."]
        Plain --> PlainPages
    end
    
    subgraph "exportExt.pdb"
        Ext["DatabaseType::Ext"]
        ExtPages["ExtPageType variants:<br/>Tag, TrackTag"]
        Ext --> ExtPages
    end
    
    style Plain fill:#f9f9f9
    style Ext fill:#f9f9f9
```

**Diagram: Database Types and Their Page Types**

The database type determines which `PageType` variants are valid. The `PlainPageType` enum defines 13+ different page types for the standard database, while `ExtPageType` defines 2 types for tag management in the extended database.

Sources: [src/pdb/mod.rs:47-56](), [src/pdb/mod.rs:59-123](), [src/pdb/ext.rs:111-122]()

## Core Data Structures

The following table maps the natural language concepts to their Rust implementation:

| Concept | Rust Type | Location | Purpose |
|---------|-----------|----------|---------|
| File Header | `Header` | [mod.rs:164-197]() | Contains page size, sequence number, and table list |
| Database Type | `DatabaseType` enum | [mod.rs:47-56]() | Distinguishes Plain vs Ext files |
| Table Entry | `Table` | [mod.rs:142-161]() | Links to first/last page of a table |
| Page Type | `PageType` enum | [mod.rs:59-72]() | Identifies row type stored in pages |
| Plain Page Types | `PlainPageType` enum | [mod.rs:74-123]() | Specific types for export.pdb |
| Extended Page Types | `ExtPageType` enum | [ext.rs:112-122]() | Specific types for exportExt.pdb |
| Page Index | `PageIndex` | [mod.rs:127-138]() | Points to page by multiplying with page_size |
| Page | `Page` | [mod.rs:264-406]() | Fixed-size block containing row groups |
| Row Group | `RowGroup` | [mod.rs:411-545]() | Container for up to 16 rows with presence flags |
| Plain Row | `PlainRow` enum | [mod.rs:1046-1082]() | Enum of all standard row types |
| Extended Row | `ExtRow` enum | [ext.rs:124-153]() | Enum of extended row types |
| Track Row | `Track` | [mod.rs:964-1044]() | Contains track metadata and string offsets |
| Artist Row | `Artist` | [mod.rs:659-676]() | Contains artist name and ID |
| Album Row | `Album` | [mod.rs:636-657]() | Contains album name and artist reference |

**Table: Core PDB Data Structures**

Sources: [src/pdb/mod.rs:1-1200](), [src/pdb/ext.rs:1-154]()

## Reading PDB Files

The typical workflow for reading a PDB file involves these steps:

```mermaid
sequenceDiagram
    participant File as "PDB File"
    participant Reader as "BufReader"
    participant Header as "Header::read()"
    participant Pages as "Header::read_pages()"
    participant Rows as "Row parsing"
    
    File->>Reader: Open file
    Reader->>Header: Parse header + tables
    Header->>Reader: Return Header with table list
    
    loop For each table
        Reader->>Pages: read_pages(first, last, db_type)
        Pages->>Reader: Return Vec<Page>
        
        loop For each page
            Reader->>Rows: Access row_groups
            loop For each row_group
                Rows->>Reader: Access present_rows()
            end
        end
    end
```

**Diagram: PDB File Reading Sequence**

The `Header::read_pages` method [mod.rs:199-226]() implements linked list traversal, following the `next_page` field in each `Page` until reaching the `last_page` specified in the `Table`.

Sources: [src/pdb/mod.rs:199-226](), [src/pdb/mod.rs:408-433]()

## Page Structure and Layout

Pages have a specific binary layout with header and footer sections:

```mermaid
graph TD
    PageStart["Page Start (offset = page_index × page_size)"]
    Header["Page Header (40 bytes)<br/>Contains: magic, page_index,<br/>page_type, next_page,<br/>row counts, free/used size"]
    HeapPadding["Heap Padding<br/>(variable size, empty space)"]
    RowData["Row Data Section<br/>(grows upward from padding end)<br/>Contains actual row bytes"]
    Footer["Page Footer<br/>(grows downward from page end)<br/>RowGroup offsets × N<br/>Each: [u16; 16] + presence_flags"]
    PageEnd["Page End"]
    
    PageStart --> Header
    Header --> HeapPadding
    HeapPadding --> RowData
    RowData --> Footer
    Footer --> PageEnd
    
    style Header fill:#f9f9f9
    style RowData fill:#f9f9f9
    style Footer fill:#f9f9f9
```

**Diagram: Page Binary Layout**

The page header is always `Page::HEADER_SIZE` = 40 bytes [mod.rs:376](). Row data is written from the top down, while the footer containing `RowGroup` metadata is written from the bottom up. The `heap_padding_size` calculation [mod.rs:379-383]() ensures proper spacing between header and footer.

Sources: [src/pdb/mod.rs:264-406]()

## Row Groups and Presence Flags

Each `RowGroup` can contain up to 16 rows (defined by `RowGroup::MAX_ROW_COUNT` [mod.rs:436]()). The `row_presence_flags` field is a 16-bit bitmask where bit `i` indicates whether row `i` exists:

```mermaid
graph LR
    Flags["row_presence_flags<br/>e.g., 0b0000000000001011<br/>(bits 0, 1, 3 set)"]
    
    Row0["Row at offset[0]<br/>(present)"]
    Row1["Row at offset[1]<br/>(present)"]
    Row2["Slot 2<br/>(not present)"]
    Row3["Row at offset[3]<br/>(present)"]
    RowN["Slots 4-15<br/>(not present)"]
    
    Flags --> Row0
    Flags --> Row1
    Flags -.skipped.-> Row2
    Flags --> Row3
    Flags -.skipped.-> RowN
    
    style Row0 fill:#f9f9f9
    style Row1 fill:#f9f9f9
    style Row3 fill:#f9f9f9
```

**Diagram: RowGroup Presence Flags**

The `present_rows_offsets` method [mod.rs:457-468]() filters the offset array based on these flags to return only the valid row offsets for parsing.

Sources: [src/pdb/mod.rs:408-469]()

## Row Types and Variants

The PDB format defines multiple row types, each stored in tables with matching page types:

| PlainPageType | Row Variant | Key Fields | Purpose |
|---------------|-------------|------------|---------|
| `Tracks` | `Track` | id, title, artist_id, album_id, tempo, duration | Track metadata |
| `Genres` | `Genre` | id, name | Genre names |
| `Artists` | `Artist` | id, name | Artist names |
| `Albums` | `Album` | id, name, artist_id | Album names with artist link |
| `Labels` | `Label` | id, name | Record label names |
| `Keys` | `Key` | id, name | Musical key names |
| `Colors` | `Color` | color, name | Color labels |
| `PlaylistTree` | `PlaylistTreeNode` | id, parent_id, name, node_is_folder | Playlist hierarchy |
| `PlaylistEntries` | `PlaylistEntry` | entry_index, track_id, playlist_id | Track-to-playlist links |
| `HistoryPlaylists` | `HistoryPlaylist` | id, name | History playlist names |
| `HistoryEntries` | `HistoryEntry` | track_id, playlist_id, entry_index | History entries |
| `Artwork` | `Artwork` | id, path | Artwork file paths |
| `Columns` | `ColumnEntry` | id, column_name | Browse categories |

**Table: Plain Row Types**

For the extended database (exportExt.pdb):

| ExtPageType | Row Variant | Key Fields | Purpose |
|-------------|-------------|------------|---------|
| `Tag` | `TagOrCategory` | id, parent_id, name, raw_is_category | Tag/category definitions |
| `TrackTag` | `TrackTag` | track_id, tag_id | Track-to-tag associations |

**Table: Extended Row Types**

Sources: [src/pdb/mod.rs:74-123](), [src/pdb/mod.rs:1046-1082](), [src/pdb/ext.rs:60-109](), [src/pdb/ext.rs:124-153]()

## Implementation Architecture

The PDB module uses the `binrw` crate for declarative binary parsing. Key architectural patterns include:

```mermaid
graph TD
    BinRead["binrw::BinRead trait<br/>(deserialization)"]
    BinWrite["binrw::BinWrite trait<br/>(serialization)"]
    
    Header["Header struct<br/>#[binrw]"]
    Table["Table struct<br/>#[binrw]"]
    Page["Page struct<br/>#[binrw]"]
    Row["Row enums<br/>#[binrw]"]
    
    CustomParsers["Custom Parsers"]
    ReadPages["read_pages()<br/>custom method"]
    OffsetArray["OffsetArrayContainer<br/>helper system"]
    DeviceSQLString["DeviceSQLString<br/>text encoding"]
    
    BinRead --> Header
    BinRead --> Table
    BinRead --> Page
    BinRead --> Row
    
    BinWrite --> Header
    BinWrite --> Table
    BinWrite --> Page
    BinWrite --> Row
    
    Header --> ReadPages
    Row --> OffsetArray
    Row --> DeviceSQLString
    
    CustomParsers --> ReadPages
    CustomParsers --> OffsetArray
    CustomParsers --> DeviceSQLString
    
    style BinRead fill:#f9f9f9
    style BinWrite fill:#f9f9f9
```

**Diagram: PDB Module Implementation Architecture**

The `#[binrw]` macro [mod.rs:142](), [mod.rs:164](), [mod.rs:269]() generates parsing and serialization code for most structures. Complex features like linked list traversal (`read_pages`) [mod.rs:199-226](), variable-length strings (`DeviceSQLString`), and offset-based field layouts (`OffsetArrayContainer`) require custom implementations.

Sources: [src/pdb/mod.rs:36-40](), [src/pdb/mod.rs:199-226](), [src/pdb/offset_array.rs:1-288](), [src/pdb/string.rs:1-end]()

## Variable-Length Data Handling

Many row types contain variable-length fields like strings or arrays. The PDB format uses two sophisticated systems for this:

1. **OffsetArrayContainer** - Stores offsets to variable-length fields at the end of a row. See [Complex Field Layouts (OffsetArrayContainer)](#4.6) for details.

2. **DeviceSQLString** - Handles text encoding in UCS-2LE (UTF-16LE without surrogate pairs) with special handling for short ASCII strings and ISRC codes. See [String Encoding (DeviceSQLString)](#4.5) for details.

Example from `Track` row [mod.rs:964-1044]():
- The `offsets` field contains a 23-element `OffsetArrayContainer`
- This points to 21 string fields stored at variable positions after the fixed-size fields
- The `subtype` field determines whether 8-bit or 16-bit offsets are used

Sources: [src/pdb/mod.rs:964-1044](), [src/pdb/offset_array.rs:1-288]()

## Foreign Key Relationships

Rows reference each other through typed ID fields, creating a relational structure within the binary format:

```mermaid
graph LR
    Track["Track Row"]
    Artist["Artist Row"]
    Album["Album Row"]
    Genre["Genre Row"]
    Key["Key Row"]
    Label["Label Row"]
    Artwork["Artwork Row"]
    PlaylistEntry["PlaylistEntry Row"]
    
    Track -->|artist_id: ArtistId| Artist
    Track -->|album_id: AlbumId| Album
    Track -->|genre_id: GenreId| Genre
    Track -->|key_id: KeyId| Key
    Track -->|label_id: LabelId| Label
    Track -->|artwork_id: ArtworkId| Artwork
    Track -->|composer_id: ArtistId| Artist
    Track -->|orig_artist_id: ArtistId| Artist
    Track -->|remixer_id: ArtistId| Artist
    
    PlaylistEntry -->|track_id: TrackId| Track
    
    Album -->|artist_id: ArtistId| Artist
    
    style Track fill:#f9f9f9
    style PlaylistEntry fill:#f9f9f9
```

**Diagram: Foreign Key Relationships Between Rows**

These relationships are documented in detail in [PDB Relationships](#4.4).

Sources: [src/pdb/mod.rs:568-620](), [src/pdb/mod.rs:964-1044]()

## File Location and Naming

PDB files are located at standardized paths on USB drives prepared by Rekordbox:

- **Standard database**: `/PIONEER/rekordbox/export.pdb`
- **Extended database**: `/PIONEER/rekordbox/exportExt.pdb`

The file names are fixed and recognized by CDJ/XDJ hardware. The extended database is optional and only present when tags/categories are used.

Sources: [src/pdb/mod.rs:11](), [src/pdb/ext.rs:11](), [README.md:16]()

## Testing and Examples

The codebase includes comprehensive unit tests demonstrating PDB parsing:

- [src/pdb/test.rs:13-29]() - Empty header test
- [src/pdb/test.rs:31-180]() - Full header with all table types
- [src/pdb/test.rs:183-271]() - Track row roundtrip test
- [src/pdb/test.rs:431-805]() - Complete page with multiple tracks
- [data/pdb/unit_tests/*.bin]() - Binary test fixtures

These tests use `test_roundtrip` to verify that structures can be serialized and deserialized correctly, ensuring the format understanding is accurate.

Sources: [src/pdb/test.rs:1-end](), [data/pdb/unit_tests/]()

## Further Reading

For detailed information on specific PDB subsystems:

- **[PDB Overview and File Structure](#4.1)** - Detailed header format, page calculations, and file-level organization
- **[PDB Data Model](#4.2)** - Deep dive into linked list traversal, page allocation, and row group mechanics  
- **[PDB Row Types](#4.3)** - Complete field-by-field documentation of all 15+ row types
- **[PDB Relationships](#4.4)** - How to navigate foreign keys and build relational queries
- **[String Encoding (DeviceSQLString)](#4.5)** - Text encoding details including ASCII optimization and ISRC handling
- **[Complex Field Layouts (OffsetArrayContainer)](#4.6)** - How offset arrays enable variable-length fields within fixed-size pages

Sources: [Table of Contents](#0)()

---

# Page: PDB Overview and File Structure

# PDB Overview and File Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/pdb/unit_tests/artworks_page.bin](data/pdb/unit_tests/artworks_page.bin)
- [data/pdb/unit_tests/playlist_tree_page.bin](data/pdb/unit_tests/playlist_tree_page.bin)
- [src/pdb/ext.rs](src/pdb/ext.rs)
- [src/pdb/mod.rs](src/pdb/mod.rs)
- [src/pdb/offset_array.rs](src/pdb/offset_array.rs)
- [src/pdb/test.rs](src/pdb/test.rs)

</details>



## Purpose and Scope

This page provides an introduction to PDB (Pioneer DeviceSQL Database) files, the most important file format handled by rekordcrate. PDB files contain the complete database exported by Rekordbox to USB drives, including track metadata, playlists, artists, albums, and other library information.

This page covers:
- File locations and the two database types (Plain and Ext)
- The hierarchical structure: Header → Tables → Pages → RowGroups → Rows
- Basic structure of each hierarchy level

For detailed information on specific topics, see:
- Detailed data model and page structures: [PDB Data Model](#4.2)
- Complete list of row types and their fields: [PDB Row Types](#4.3)
- Foreign key relationships between rows: [PDB Relationships](#4.4)
- String encoding details: [String Encoding (DeviceSQLString)](#4.5)
- Complex field layouts: [Complex Field Layouts (OffsetArrayContainer)](#4.6)

Sources: [src/pdb/mod.rs:9-19]()

## File Locations and Database Types

Rekordbox exports PDB files to USB drives in the `/PIONEER/rekordbox/` directory. There are two types of PDB files:

| File Name | DatabaseType | Description |
|-----------|-------------|-------------|
| `export.pdb` | `DatabaseType::Plain` | Standard export containing tracks, artists, albums, playlists, genres, keys, colors, artwork, and history |
| `exportExt.pdb` | `DatabaseType::Ext` | Extended export containing tags/categories and track-tag associations for advanced categorization |

The `DatabaseType` enum determines how page types are interpreted when parsing the file:

```rust
pub enum DatabaseType {
    Plain,  // Standard export.pdb files
    Ext,    // Extended exportExt.pdb files
}
```

Sources: [src/pdb/mod.rs:47-56](), [src/pdb/ext.rs:9-11]()

## Hierarchical Structure Overview

PDB files use a four-level hierarchy to organize data:

```mermaid
graph TD
    File["PDB File<br/>(export.pdb or exportExt.pdb)"]
    Header["Header<br/>Contains metadata and table list"]
    Table1["Table (Tracks)"]
    Table2["Table (Artists)"]
    Table3["Table (Albums)"]
    TableN["Table (...)"]
    
    Page1_1["Page (First)"]
    Page1_2["Page"]
    Page1_N["Page (Last)"]
    
    RowGroup1["RowGroup<br/>(up to 16 rows)"]
    RowGroup2["RowGroup<br/>(up to 16 rows)"]
    
    Row1["Row (Track)"]
    Row2["Row (Track)"]
    Row3["Row (Track)"]
    
    File --> Header
    Header --> Table1
    Header --> Table2
    Header --> Table3
    Header --> TableN
    
    Table1 --> Page1_1
    Page1_1 --> Page1_2
    Page1_2 --> Page1_N
    
    Page1_N --> RowGroup1
    Page1_N --> RowGroup2
    
    RowGroup1 --> Row1
    RowGroup1 --> Row2
    RowGroup1 --> Row3
```

**Key Concepts:**
- **Header**: Contains file-wide metadata (page size, sequence number) and an array of `Table` descriptors
- **Table**: A linked list of pages containing rows of a single type (e.g., all tracks, all artists)
- **Page**: A fixed-size block containing multiple row groups; pages form a linked list via `next_page` field
- **RowGroup**: A group of up to 16 rows with a bitmask indicating which rows are present
- **Row**: The actual data (track metadata, artist name, playlist entry, etc.)

Sources: [src/pdb/mod.rs:142-226](), [src/pdb/mod.rs:269-406](), [src/pdb/mod.rs:411-469]()

## Header Structure

The `Header` struct is the entry point for parsing PDB files and appears at the beginning of the file (offset 0):

```mermaid
graph LR
    Header["Header"]
    Fields["page_size: u32<br/>sequence: u32<br/>tables: Vec&lt;Table&gt;"]
    Method["read_pages() method<br/>Reads linked list of pages"]
    
    Header --> Fields
    Header --> Method
```

### Header Fields

| Field | Type | Description |
|-------|------|-------------|
| `page_size` | `u32` | Size of each page in bytes (typically 4096). Used to calculate page offsets: `offset = page_index * page_size` |
| `sequence` | `u32` | Version counter, increments with each database update |
| `tables` | `Vec<Table>` | Array of table descriptors, one per table type |
| `next_unused_page` | `PageIndex` | Points past end of file (garbage collection marker, unused) |
| `unknown` | `u32` | Unknown purpose |

### Reading Pages

The `Header::read_pages()` method traverses a table's linked list of pages:

```rust
pub fn read_pages<R: Read + Seek>(
    &self,
    reader: &mut R,
    _: Endian,
    args: (&PageIndex, &PageIndex, DatabaseType),
) -> BinResult<Vec<Page>>
```

This method follows the linked list from `first_page` to `last_page`, reading each page in sequence.

Sources: [src/pdb/mod.rs:164-226]()

## Table Structure

Each `Table` represents a collection of homogeneous rows (all tracks, all artists, etc.):

```mermaid
graph LR
    Table["Table"]
    PageType["page_type: PageType<br/>Identifies row type"]
    FirstPage["first_page: PageIndex<br/>Start of linked list"]
    LastPage["last_page: PageIndex<br/>End of linked list"]
    
    Table --> PageType
    Table --> FirstPage
    Table --> LastPage
```

### Table Fields

| Field | Type | Description |
|-------|------|-------------|
| `page_type` | `PageType` | Identifies the type of rows this table contains (e.g., `PlainPageType::Tracks`) |
| `first_page` | `PageIndex` | Index of the first page in the linked list |
| `last_page` | `PageIndex` | Index of the last page in the linked list |
| `empty_candidate` | `u32` | Unknown purpose, possibly for garbage collection |

### PageIndex

A `PageIndex` is a wrapper around `u32` that points to a page. The byte offset is calculated as:

```
offset = page_index.0 * header.page_size
```

Sources: [src/pdb/mod.rs:142-161](), [src/pdb/mod.rs:127-138]()

## Page Structure

Pages are fixed-size blocks (typically 4096 bytes) with a three-part structure:

```mermaid
graph TB
    Page["Page Structure"]
    Header["Page Header<br/>0x28 bytes<br/>Metadata"]
    Heap["Data Heap<br/>Variable size<br/>Row data grows upward"]
    Footer["Page Footer<br/>Variable size<br/>RowGroups grow downward"]
    
    Page --> Header
    Page --> Heap
    Page --> Footer
    
    style Header fill:#f9f9f9
    style Heap fill:#f0f0f0
    style Footer fill:#f9f9f9
```

### Page Header Fields

The page header (0x28 bytes) contains:

| Field | Type | Description |
|-------|------|-------------|
| `magic` | `u32` | Must be 0 |
| `page_index` | `PageIndex` | Index of this page (for verification) |
| `page_type` | `PageType` | Type of rows on this page |
| `next_page` | `PageIndex` | Index of next page in linked list |
| `num_rows_small` | `u8` | Number of rows (8-bit version) |
| `num_rows_large` | `u16` | Number of rows (16-bit version, if needed) |
| `page_flags` | `PageFlags` | Flags including data presence indicator |
| `free_size` | `u16` | Unused space in data heap |
| `used_size` | `u16` | Used space in data heap |

### Page Layout

The page is divided into three sections:

1. **Header (fixed at top)**: 0x28 bytes containing metadata
2. **Data Heap (grows upward from header)**: Contains actual row data
3. **Footer (grows downward from page end)**: Contains `RowGroup` structures with row offsets

The data heap and footer grow toward each other, with `free_size` indicating the gap between them.

Sources: [src/pdb/mod.rs:269-406]()

## Row Groups

Each page contains one or more `RowGroup` structures in its footer. Row groups organize rows into chunks of up to 16 entries:

```mermaid
graph LR
    RowGroup["RowGroup"]
    Offsets["row_offsets: [u16; 16]<br/>Offset to each row in heap"]
    Flags["row_presence_flags: u16<br/>Bitmask of present rows"]
    Rows["rows: Vec&lt;Row&gt;<br/>Actual row data"]
    
    RowGroup --> Offsets
    RowGroup --> Flags
    RowGroup --> Rows
```

### Row Group Fields

| Field | Type | Description |
|-------|------|-------------|
| `row_offsets` | `[u16; 16]` | Array of offsets pointing to rows in the data heap |
| `row_presence_flags` | `u16` | Bitmask where bit `i` indicates if row `i` is present |
| `unknown` | `u16` | Unknown purpose (possibly padding) |
| `rows` | `Vec<Row>` | Lazily-loaded row data |

### Row Presence

The `row_presence_flags` field is a 16-bit bitmask. If bit `i` is set, then `row_offsets[i]` contains a valid offset to a row in the data heap. This allows for "sparse" row groups where some entries are missing (e.g., after deletion).

**Example**: If `row_presence_flags = 0b0000000000010101` (0x15), then rows at indices 0, 2, and 4 are present.

Sources: [src/pdb/mod.rs:411-469]()

## Page Types and Row Types

The `page_type` field in tables and pages determines what kind of rows they contain. The interpretation depends on the `DatabaseType`:

### Plain Page Types (export.pdb)

The `PlainPageType` enum defines 13 standard page types:

| Enum Variant | Magic Value | Description |
|--------------|-------------|-------------|
| `Tracks` | 0 | Track metadata (title, artist, BPM, etc.) |
| `Genres` | 1 | Genre names |
| `Artists` | 2 | Artist names |
| `Albums` | 3 | Album names with artist references |
| `Labels` | 4 | Record label names |
| `Keys` | 5 | Musical keys (for key matching) |
| `Colors` | 6 | Color labels |
| `PlaylistTree` | 7 | Playlist folder hierarchy |
| `PlaylistEntries` | 8 | Track-to-playlist associations |
| `HistoryPlaylists` | 11 | History playlist metadata |
| `HistoryEntries` | 12 | History playlist entries |
| `Artwork` | 13 | Artwork file paths |
| `Columns` | 16 | Metadata browsing categories |
| `History` | 19 | History synchronization data |

### Extended Page Types (exportExt.pdb)

The `ExtPageType` enum defines 2 additional page types:

| Enum Variant | Magic Value | Description |
|--------------|-------------|-------------|
| `Tag` | 3 | Tags and categories for track organization |
| `TrackTag` | 4 | M:N junction table between tags and tracks |

For detailed information about each row type's fields and structure, see [PDB Row Types](#4.3).

Sources: [src/pdb/mod.rs:74-123](), [src/pdb/ext.rs:111-122]()

## Binary File Layout

The following diagram shows the byte-level structure of a PDB file:

```mermaid
graph TB
    File["PDB File"]
    
    Header["Offset 0x0000<br/>Header<br/>page_size, sequence, tables[]"]
    
    Page0["Offset: page_size * 0<br/>Page 0 (usually empty)"]
    Page1["Offset: page_size * 1<br/>Page 1<br/>Header + Data Heap + Footer"]
    Page2["Offset: page_size * 2<br/>Page 2<br/>Header + Data Heap + Footer"]
    PageN["Offset: page_size * N<br/>Page N<br/>Header + Data Heap + Footer"]
    
    File --> Header
    Header --> Page0
    Page0 --> Page1
    Page1 --> Page2
    Page2 --> PageN
    
    subgraph Page1Structure["Page 1 Internal Structure"]
        P1Header["[0x00-0x27] Page Header<br/>40 bytes"]
        P1Heap["[0x28-...] Data Heap<br/>Row data grows upward"]
        P1Footer["[...-end] Footer<br/>RowGroups grow downward"]
    end
    
    Page1 -.-> Page1Structure
```

### Calculating Offsets

Given a `PageIndex` value, the byte offset is:
```
byte_offset = page_index * header.page_size
```

Given a row offset within a page, the absolute byte offset is:
```
byte_offset = (page_index * page_size) + 0x28 + row_offset
```

The `0x28` constant is `Page::HEADER_SIZE`.

Sources: [src/pdb/mod.rs:127-138](), [src/pdb/mod.rs:374-376]()

## Code Entity Reference

The following table maps system concepts to their code entities:

| Concept | Rust Type | Location |
|---------|-----------|----------|
| Database Type | `DatabaseType` enum | [src/pdb/mod.rs:47-56]() |
| Page Type (Plain) | `PlainPageType` enum | [src/pdb/mod.rs:74-123]() |
| Page Type (Ext) | `ExtPageType` enum | [src/pdb/ext.rs:111-122]() |
| Page Type (Either) | `PageType` enum | [src/pdb/mod.rs:59-72]() |
| Page Index | `PageIndex` struct | [src/pdb/mod.rs:127-138]() |
| File Header | `Header` struct | [src/pdb/mod.rs:164-226]() |
| Table Descriptor | `Table` struct | [src/pdb/mod.rs:142-161]() |
| Page | `Page` struct | [src/pdb/mod.rs:269-406]() |
| Row Group | `RowGroup` struct | [src/pdb/mod.rs:411-469]() |
| Row (Plain) | `PlainRow` enum | [src/pdb/mod.rs:1046-1076]() |
| Row (Ext) | `ExtRow` enum | [src/pdb/ext.rs:124-141]() |
| Row (Either) | `Row` enum | [src/pdb/mod.rs:1162-1182]() |

## Example: Parsing a PDB File

To parse a PDB file, the following sequence occurs:

```mermaid
sequenceDiagram
    participant User
    participant Header
    participant Table
    participant Page
    participant RowGroup
    participant Row
    
    User->>Header: Read from file offset 0
    Header->>Header: Parse page_size, tables[]
    
    User->>Header: read_pages(first_page, last_page)
    Header->>Page: Read page at first_page offset
    Page->>Page: Parse page header
    Page->>RowGroup: Parse row groups from footer
    RowGroup->>Row: Parse rows from data heap
    Row->>RowGroup: Return parsed rows
    RowGroup->>Page: Return row groups
    Page->>Header: Return page
    
    Header->>Page: Read next_page
    Page->>Header: Return next page
    Header->>User: Return all pages
```

Sources: [src/pdb/mod.rs:199-226]()

## Summary

PDB files use a hierarchical structure with four levels:

1. **Header**: File-wide metadata and table list
2. **Table**: Linked list of pages for a single row type
3. **Page**: Fixed-size block with header, data heap, and row group footer
4. **RowGroup**: Group of up to 16 rows with presence bitmask
5. **Row**: Actual data structures (tracks, artists, playlists, etc.)

The two database types (Plain and Ext) have different page types and row types but share the same underlying structure. Page indices are multiplied by `page_size` to calculate byte offsets, and row offsets are relative to the page heap base at offset 0x28.

For more details on specific aspects of the PDB format, see the related pages in this section.

Sources: [src/pdb/mod.rs:1-1182](), [src/pdb/ext.rs:1-154]()

---

# Page: PDB Data Model

# PDB Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/pdb/unit_tests/artworks_page.bin](data/pdb/unit_tests/artworks_page.bin)
- [data/pdb/unit_tests/playlist_tree_page.bin](data/pdb/unit_tests/playlist_tree_page.bin)
- [src/pdb/ext.rs](src/pdb/ext.rs)
- [src/pdb/mod.rs](src/pdb/mod.rs)
- [src/pdb/offset_array.rs](src/pdb/offset_array.rs)
- [src/pdb/test.rs](src/pdb/test.rs)

</details>



This document describes the internal data model used by PDB (Pioneer DeviceSQL) files to organize and store database content. It covers the structure and relationships between Tables, Pages, RowGroups, and Rows, as well as the linked-list mechanism for page traversal and space management within pages.

For information about the file format and header structure, see [PDB Overview and File Structure](#4.1). For details about the specific row types and their fields, see [PDB Row Types](#4.3). For information about relationships between rows, see [PDB Relationships](#4.4).

## Overview of the Data Model Hierarchy

The PDB data model implements a four-level hierarchy:

```mermaid
graph TD
    Header["Header<br/>(file-level)"]
    Table1["Table<br/>(PlainPageType::Tracks)"]
    Table2["Table<br/>(PlainPageType::Artists)"]
    TableN["Table<br/>(other types...)"]
    
    Page1["Page<br/>(index=1)"]
    Page2["Page<br/>(index=2)"]
    PageN["Page<br/>(index=N)"]
    
    RG1["RowGroup<br/>(up to 16 rows)"]
    RG2["RowGroup<br/>(up to 16 rows)"]
    
    Row1["Row<br/>(Track)"]
    Row2["Row<br/>(Track)"]
    Row3["Row<br/>(Track)"]
    
    Header -->|"contains"| Table1
    Header -->|"contains"| Table2
    Header -->|"contains"| TableN
    
    Table1 -->|"first_page → next_page →"| Page1
    Page1 -->|"next_page"| Page2
    Page2 -->|"next_page"| PageN
    
    Page1 -->|"contains"| RG1
    Page1 -->|"contains"| RG2
    
    RG1 -->|"contains"| Row1
    RG1 -->|"contains"| Row2
    RG1 -->|"contains"| Row3
```

Sources: [src/pdb/mod.rs:142-226]()

## Table Structure: Linked List of Pages

Each `Table` struct represents a collection of rows of a single type (e.g., all tracks, all artists). Tables use a linked-list structure to organize their pages.

### Table Fields

| Field | Type | Description |
|-------|------|-------------|
| `page_type` | `PageType` | Identifies the type of rows stored (e.g., `PlainPageType::Tracks`) |
| `empty_candidate` | `u32` | Unknown purpose, possibly for garbage collection |
| `first_page` | `PageIndex` | Index of the first page in the linked list |
| `last_page` | `PageIndex` | Index of the last page in the linked list |

```mermaid
graph LR
    T["Table<br/>page_type: Tracks<br/>first_page: 1<br/>last_page: 3"]
    P1["Page 1<br/>next_page: 2"]
    P2["Page 2<br/>next_page: 3"]
    P3["Page 3<br/>next_page: 46<br/>(past EOF)"]
    
    T -->|"first_page"| P1
    P1 -->|"next_page"| P2
    P2 -->|"next_page"| P3
    T -.->|"last_page"| P3
```

The first page in a table typically does not contain any row data. Actual data begins on subsequent pages.

**Page Traversal Algorithm:**

The `Header::read_pages` method implements linked-list traversal:

```rust
// Simplified logic from src/pdb/mod.rs:201-225
let mut page_index = first_page.clone();
loop {
    let page_offset = page_index.offset(page_size);
    reader.seek(page_offset);
    let page = Page::read(...);
    
    let is_last_page = page.page_index == last_page;
    page_index = page.next_page.clone();
    pages.push(page);
    
    if is_last_page {
        break;
    }
}
```

Sources: [src/pdb/mod.rs:142-161](), [src/pdb/mod.rs:201-225]()

## Page Structure: Header and Data Section

Each `Page` consists of a fixed-size header followed by a variable-size data section. The data section grows from the beginning while row offsets grow backwards from the end, meeting in the middle.

### Page Header Fields

| Field | Type | Size | Description |
|-------|------|------|-------------|
| `page_index` | `PageIndex` | 4 bytes | Index of this page |
| `page_type` | `PageType` | 4 bytes | Type of rows (should match table) |
| `next_page` | `PageIndex` | 4 bytes | Index of next page in linked list |
| `num_rows_small` | `u8` | 1 byte | Row count if < 256 |
| `num_rows_large` | `u16` | 2 bytes | Row count if ≥ 256 (unless 0x1FFF) |
| `page_flags` | `PageFlags` | 1 byte | Bit 0x40 indicates data presence |
| `free_size` | `u16` | 2 bytes | Free bytes in data section |
| `used_size` | `u16` | 2 bytes | Used bytes in data section |

The page header is always 0x28 (40) bytes as defined by `Page::HEADER_SIZE`.

```mermaid
graph TD
    subgraph PageLayout["Page Layout (e.g., 4096 bytes)"]
        H["Header (0x28 bytes)<br/>page_index, page_type, next_page,<br/>num_rows, free_size, used_size, etc."]
        D["Data Section<br/>Row data grows →"]
        F["Free Space<br/>(free_size bytes)"]
        R["RowGroup Footer<br/>← Row offsets grow backward<br/>(36 bytes per RowGroup)"]
    end
    
    H -->|"offset 0x28"| D
    D -->|"used_size"| F
    F -->|"heap padding"| R
```

### Calculating Number of Rows

The actual number of rows on a page is determined by `Page::calculate_num_rows`:

```rust
// Logic from src/pdb/mod.rs:399-405
fn calculate_num_rows(num_rows_small: u8, num_rows_large: u16) -> u16 {
    if num_rows_large > num_rows_small.into() && num_rows_large != 0x1fff {
        num_rows_large  // Use 16-bit value
    } else {
        num_rows_small.into()  // Use 8-bit value
    }
}
```

Sources: [src/pdb/mod.rs:269-406]()

## RowGroup Structure: Organizing Up to 16 Rows

Pages contain one or more `RowGroup` structures, each holding up to 16 rows. RowGroups are stored at the end of the page and read backwards.

### RowGroup Fields

| Field | Type | Description |
|-------|------|-------------|
| `row_offsets` | `[u16; 16]` | Array of 16 offsets pointing to row data |
| `row_presence_flags` | `u16` | Bitmask indicating which rows are present |
| `unknown` | `u16` | Unknown purpose (possibly padding) |
| `rows` | `Vec<Row>` | Lazily-loaded actual row data |

The `row_presence_flags` bitmask determines which of the 16 possible row slots contain actual data. For example:
- `0b0000_0000_0000_0001` = only row 0 is present
- `0b0000_0000_0001_1111` = rows 0-4 are present
- `0b1111_1111_1111_1111` = all 16 rows are present

```mermaid
graph LR
    subgraph RG["RowGroup (36 bytes at page end)"]
        O["row_offsets[16]<br/>(32 bytes)"]
        F["row_presence_flags<br/>(2 bytes)"]
        U["unknown<br/>(2 bytes)"]
    end
    
    subgraph Data["Row Data (earlier in page)"]
        R1["Row 0<br/>(at offset[0])"]
        R2["Row 1<br/>(at offset[1])"]
        R3["Row 2<br/>(at offset[2])"]
        RN["..."]
    end
    
    O -->|"offset[0]"| R1
    O -->|"offset[1]"| R2
    O -->|"offset[2]"| R3
    
    F -.->|"bit 0: present"| R1
    F -.->|"bit 1: present"| R2
    F -.->|"bit 2: present"| R3
```

### Reading Present Rows

The `RowGroup::present_rows_offsets` method filters offsets based on the presence flags:

```rust
// Logic from src/pdb/mod.rs:457-468
fn present_rows_offsets(
    row_offsets: &[u16; 16],
    row_presence_flags: u16,
) -> impl Iterator<Item = u16> {
    row_offsets
        .iter()
        .rev()  // Read backwards
        .enumerate()
        .filter_map(move |(i, row_offset)| {
            (row_presence_flags & (1 << i) != 0).then_some(*row_offset)
        })
}
```

Sources: [src/pdb/mod.rs:411-469]()

## Space Management and Layout

Pages manage space using a "heap" model where data grows from the beginning and metadata grows from the end.

### Page Space Calculation

```rust
// From src/pdb/mod.rs:379-383
fn heap_padding_size(page_size: u32, num_row_groups: u16) -> u32 {
    let row_groups_footer_size = u32::from(num_row_groups) * RowGroup::BINARY_SIZE;
    page_size - Page::HEADER_SIZE - row_groups_footer_size
}
```

Where:
- `Page::HEADER_SIZE` = 0x28 (40 bytes)
- `RowGroup::BINARY_SIZE` = 36 bytes (16 offsets × 2 bytes + 4 bytes metadata)

```mermaid
graph TB
    subgraph P["4096-byte Page"]
        H["Header<br/>(40 bytes)"]
        R1["Row 1 data"]
        R2["Row 2 data"]
        R3["Row 3 data"]
        RN["..."]
        FS["Free Space<br/>(free_size)"]
        RG1["RowGroup 1<br/>(36 bytes)"]
        RG2["RowGroup 2<br/>(36 bytes)"]
    end
    
    H -->|"grows down ↓"| R1
    R1 --> R2
    R2 --> R3
    R3 --> RN
    RN --> FS
    FS -->|"grows up ↑"| RG2
    RG2 --> RG1
```

### Row Alignment

Rows may require alignment within the page. The alignment is determined by the row type:

```rust
// From src/pdb/ext.rs:145-152
fn align_by(&self, offset: u64) -> u64 {
    use crate::util::align_by;
    match self {
        ExtRow::Tag(_) => align_by(4, offset),
        ExtRow::TrackTag(r) => align_by(align_of_val(r) as u64, offset),
    }
}
```

Sources: [src/pdb/mod.rs:379-383](), [src/pdb/ext.rs:145-152]()

## Writing Pages: Reverse Order Construction

When writing a page, the process works backwards due to the offset-based structure:

```mermaid
graph TD
    Start["Start writing page"]
    WH["Write page header<br/>(offsets not yet known)"]
    SE["Seek to end of page"]
    WR["Write each row<br/>(calculate offsets)"]
    WO["Write row offsets backward<br/>(to RowGroup footer)"]
    WF["Write presence flags"]
    End["Done"]
    
    Start --> WH
    WH --> SE
    SE --> WR
    WR --> WO
    WO --> WF
    WF --> End
```

The `RowGroup::write_options_and_get_row_offset` method implements this:

1. Seek past the RowGroup footer (to make space)
2. Write all rows forward, recording their offsets
3. Seek back to RowGroup footer position
4. Write offsets in reverse order (indices 15, 14, ..., 1, 0)
5. Write presence flags and metadata

Sources: [src/pdb/mod.rs:477-544]()

## Page Flags and Data Presence

The `PageFlags` struct controls whether a page contains actual data:

```rust
// From src/pdb/mod.rs:232-237
impl PageFlags {
    fn page_has_data(&self) -> bool {
        (self.0 & 0x40) == 0  // If bit 0x40 is NOT set, page has data
    }
}
```

Empty pages (e.g., the first page in a table) have the 0x40 bit set, indicating they contain no rows.

Sources: [src/pdb/mod.rs:228-237](), [src/pdb/mod.rs:385-405]()

## Multiple RowGroups Per Page

A page can contain multiple `RowGroup` structures. The number of RowGroups is calculated as:

```rust
// From src/pdb/mod.rs:356
num_row_groups = num_rows.div_ceil(RowGroup::MAX_ROW_COUNT as u16)
```

Where `RowGroup::MAX_ROW_COUNT` = 16.

For example:
- 5 rows = 1 RowGroup (rows 0-4 present)
- 16 rows = 1 RowGroup (all 16 slots filled)
- 17 rows = 2 RowGroups (first group full, second has 1 row)
- 32 rows = 2 RowGroups (both full)

```mermaid
graph LR
    subgraph P["Page with 20 rows"]
        RG1["RowGroup 1<br/>rows 0-15<br/>(all 16 present)<br/>flags: 0xFFFF"]
        RG2["RowGroup 2<br/>rows 16-19<br/>(4 present)<br/>flags: 0x000F"]
    end
    
    RG1 -->|"stored before"| RG2
```

Sources: [src/pdb/mod.rs:356-358](), [src/pdb/mod.rs:435-437]()

## Reading Page Data: Example Flow

The following diagram shows how the parser navigates from `Table` to individual `Row` data:

```mermaid
sequenceDiagram
    participant H as Header
    participant T as Table
    participant P as Page
    participant RG as RowGroup
    participant R as Row
    
    H->>T: tables[i]
    Note over T: first_page: 1<br/>last_page: 3
    T->>P: Seek to page_index * page_size
    P->>P: Read page header
    Note over P: num_rows: 5<br/>num_row_groups: 1
    P->>RG: Seek to end - 36 bytes
    RG->>RG: Read row_offsets[16]
    RG->>RG: Read row_presence_flags
    RG->>R: For each set bit in flags
    R->>R: Seek to page_heap + offset[i]
    R->>R: Parse row based on page_type
    RG-->>P: Return Vec<Row>
    P->>P: Follow next_page if not last
```

Sources: [src/pdb/mod.rs:201-225](), [src/pdb/mod.rs:366-371]()

## Test Data Examples

The codebase includes binary test files demonstrating the data model:

- [data/pdb/unit_tests/track_page.bin](): A page containing 5 track rows organized in 1 RowGroup
- [data/pdb/unit_tests/playlist_tree_page.bin](): A page with 28 playlist tree nodes in 2 RowGroups
- [data/pdb/unit_tests/artworks_page.bin](): A page with 106 artwork entries spanning multiple RowGroups

These binary files are used by the test suite to verify correct parsing and serialization.

Sources: [src/pdb/test.rs:431-805](), [data/pdb/unit_tests/track_page.bin](), [data/pdb/unit_tests/playlist_tree_page.bin](), [data/pdb/unit_tests/artworks_page.bin]()

---

# Page: PDB Row Types

# PDB Row Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/pdb/unit_tests/albums_page.bin](data/pdb/unit_tests/albums_page.bin)
- [data/pdb/unit_tests/artists_page.bin](data/pdb/unit_tests/artists_page.bin)
- [data/pdb/unit_tests/artworks_page.bin](data/pdb/unit_tests/artworks_page.bin)
- [data/pdb/unit_tests/genres_page.bin](data/pdb/unit_tests/genres_page.bin)
- [data/pdb/unit_tests/playlist_tree_page.bin](data/pdb/unit_tests/playlist_tree_page.bin)
- [data/pdb/unit_tests/track_page.bin](data/pdb/unit_tests/track_page.bin)
- [src/pdb/ext.rs](src/pdb/ext.rs)
- [src/pdb/mod.rs](src/pdb/mod.rs)
- [src/pdb/offset_array.rs](src/pdb/offset_array.rs)
- [src/pdb/test.rs](src/pdb/test.rs)

</details>



## Purpose and Scope

This page documents the different row types found in PDB database files. Each table in a PDB file contains rows of a specific type, and understanding these row types is essential for parsing and interpreting the database contents.

For information about the overall PDB file structure and how rows fit into the hierarchy of Headers, Tables, Pages, and RowGroups, see [PDB Overview and File Structure](#4.1). For details on how rows reference each other through IDs, see [PDB Relationships](#4.4). For information about string encoding in rows, see [String Encoding (DeviceSQLString)](#4.5). For complex field layouts within rows, see [Complex Field Layouts (OffsetArrayContainer)](#4.6).

## Row Type Overview

PDB files contain two main categories of row types:

- **Plain Row Types**: Found in `export.pdb` files, these include tracks, artists, albums, playlists, and related metadata
- **Extended Row Types**: Found in `exportExt.pdb` files, these add support for user-defined tags and categories

The `Row` enum wraps both categories and is determined by the `PageType` of the page containing the row.

**Row Type Hierarchy Diagram**

```mermaid
graph TD
    Row["Row enum<br/>(per PageType)"]
    Row --> PlainRow["PlainRow enum<br/>(export.pdb)"]
    Row --> ExtRow["ExtRow enum<br/>(exportExt.pdb)"]
    
    PlainRow --> Track["Track struct<br/>Most complex"]
    PlainRow --> Artist["Artist struct"]
    PlainRow --> Album["Album struct"]
    PlainRow --> Genre["Genre struct"]
    PlainRow --> Key["Key struct"]
    PlainRow --> Label["Label struct"]
    PlainRow --> Color["Color struct"]
    PlainRow --> PlaylistTreeNode["PlaylistTreeNode struct"]
    PlainRow --> PlaylistEntry["PlaylistEntry struct"]
    PlainRow --> HistoryPlaylist["HistoryPlaylist struct"]
    PlainRow --> HistoryEntry["HistoryEntry struct"]
    PlainRow --> Artwork["Artwork struct"]
    PlainRow --> ColumnEntry["ColumnEntry struct"]
    
    ExtRow --> TagOrCategory["TagOrCategory struct"]
    ExtRow --> TrackTag["TrackTag struct"]
```

Sources: [src/pdb/mod.rs:1046-1094](), [src/pdb/ext.rs:124-153]()

## Plain Database Row Types

Plain row types are defined in the `PlainRow` enum and correspond to the `PlainPageType` values. Each page type contains rows of exactly one type.

**Page Type to Row Type Mapping**

| PlainPageType | PlainRow Variant | Primary Use |
|---------------|------------------|-------------|
| `Tracks` | `Track` | Track metadata, file paths, timing |
| `Genres` | `Genre` | Musical genre names |
| `Artists` | `Artist` | Artist names |
| `Albums` | `Album` | Album names with artist reference |
| `Labels` | `Label` | Record label names |
| `Keys` | `Key` | Musical key information |
| `Colors` | `Color` | Color labels for tracks |
| `PlaylistTree` | `PlaylistTreeNode` | Playlist folders and playlists |
| `PlaylistEntries` | `PlaylistEntry` | Track entries within playlists |
| `HistoryPlaylists` | `HistoryPlaylist` | History playlist metadata |
| `HistoryEntries` | `HistoryEntry` | Tracks in history playlists |
| `Artwork` | `Artwork` | Album artwork paths |
| `Columns` | `ColumnEntry` | Browse categories on CDJs |

Sources: [src/pdb/mod.rs:78-123](), [src/pdb/mod.rs:1046-1094]()

### Track Rows

`Track` is the most complex row type, containing comprehensive metadata about audio files including file paths, artist/album references, timing information, and string fields stored via `OffsetArrayContainer`.

**Track Row Structure**

```mermaid
graph LR
    TrackRow["Track struct"]
    TrackRow --> BasicFields["Basic Fields<br/>subtype, index_shift, bitmask<br/>sample_rate, file_size<br/>bitrate, tempo, duration<br/>track_number, year, rating"]
    TrackRow --> IDs["Foreign Key IDs<br/>composer_id: ArtistId<br/>artwork_id: ArtworkId<br/>key_id: KeyId<br/>genre_id: GenreId<br/>album_id: AlbumId<br/>artist_id: ArtistId<br/>label_id: LabelId<br/>remixer_id: ArtistId<br/>orig_artist_id: ArtistId<br/>id: TrackId"]
    TrackRow --> Strings["TrackStrings<br/>via OffsetArrayContainer<br/>23 string fields"]
    
    Strings --> StringFields["isrc, title, filename<br/>file_path, analyze_path<br/>comment, date_added<br/>release_date, mix_name<br/>kuvo_public, autoload_hotcues<br/>+ 12 more fields"]
```

Sources: [src/pdb/mod.rs:968-1044]()

#### Track Fields

The `Track` struct contains numerous fields organized into categories:

**Audio Properties**
- `sample_rate`: Sample rate in Hz
- `sample_depth`: Bits per sample
- `bitrate`: Bitrate of the audio file
- `file_size`: File size in bytes
- `duration`: Playback duration in seconds

**Musical Metadata**
- `tempo`: Track tempo in centi-BPM (1/100 BPM)
- `track_number`: Track number on release
- `disc_number`: Disc number for multi-disc releases
- `year`: Release year
- `rating`: User rating (0 to 5 stars)

**References to Other Rows**
- `artist_id`: Primary artist (`ArtistId`)
- `album_id`: Album reference (`AlbumId`)
- `genre_id`: Genre reference (`GenreId`)
- `key_id`: Musical key reference (`KeyId`)
- `label_id`: Record label reference (`LabelId`)
- `artwork_id`: Album artwork reference (`ArtworkId`)
- `composer_id`: Composer reference (`ArtistId`)
- `remixer_id`: Remixer reference (`ArtistId`)
- `orig_artist_id`: Original artist reference (`ArtistId`)

**String Fields via TrackStrings**

The `TrackStrings` struct contains 23 string fields accessed via `OffsetArrayContainer`:

- `title`: Track title
- `filename`: File name
- `file_path`: Full file path
- `isrc`: International Standard Recording Code (mangled format)
- `analyze_path`: Path to analysis file (ANLZ*.DAT)
- `analyze_date`: Date of analysis
- `comment`: User comment
- `date_added`: Date added to collection
- `release_date`: Release date
- `mix_name`: Remix name
- `kuvo_public`: "ON" or empty (kuvo.com visibility)
- `autoload_hotcues`: "ON" or empty (hotcue autoload setting)
- Various unknown string fields

Sources: [src/pdb/mod.rs:968-1044](), [src/pdb/mod.rs:853-962]()

#### Track Row Binary Layout

```mermaid
graph TD
    TrackBinary["Track Binary Structure"]
    TrackBinary --> Header["Header<br/>90 bytes<br/>subtype, IDs, audio properties"]
    TrackBinary --> OffsetArray["Offset Array<br/>23 offsets<br/>(u8 or u16 based on subtype)"]
    TrackBinary --> StringData["String Data Area<br/>Variable length<br/>DeviceSQLString instances"]
    TrackBinary --> Padding["Padding<br/>Alignment to 4-byte boundary"]
```

Sources: [src/pdb/mod.rs:968-1044]()

### Metadata Row Types

These row types store simple metadata entities referenced by tracks and other rows.

#### Artist Row

Contains artist name and ID. Uses `OffsetArrayContainer` with `TrailingName` for the name field.

**Structure:**
- `subtype`: Determines offset size (0x60 for 8-bit, 0x64 for 16-bit)
- `index_shift`: Incrementing index field
- `id`: Artist ID (`ArtistId`)
- `offsets`: Contains `TrailingName` with artist name
- `padding`: Alignment padding (0x30 bytes)

Sources: [src/pdb/mod.rs:660-676]()

#### Album Row

Contains album name and artist reference.

**Structure:**
- `subtype`: Determines offset size (0x80 common)
- `index_shift`: Incrementing index field
- `unknown2`, `unknown3`: Unknown fields
- `artist_id`: Reference to artist (`ArtistId`)
- `id`: Album ID (`AlbumId`)
- `offsets`: Contains `TrailingName` with album name
- `padding`: Alignment padding

Sources: [src/pdb/mod.rs:636-657]()

#### Genre Row

Simple structure containing genre ID and name.

**Structure:**
- `id`: Genre ID (`GenreId`)
- `name`: Genre name (`DeviceSQLString`)

Sources: [src/pdb/mod.rs:730-738]()

#### Key Row

Musical key information with two ID fields.

**Structure:**
- `id`: Key ID (`KeyId`)
- `id2`: Duplicate ID field
- `name`: Key name (e.g., "Dm", "C#") (`DeviceSQLString`)

Sources: [src/pdb/mod.rs:765-775]()

#### Label Row

Record label information.

**Structure:**
- `id`: Label ID (`LabelId`)
- `name`: Label name (`DeviceSQLString`)

Sources: [src/pdb/mod.rs:778-786]()

#### Color Row

Color label that can be assigned to tracks.

**Structure:**
- `unknown1`, `unknown2`, `unknown3`: Unknown fields
- `color`: Numeric color ID (`ColorIndex`)
- `name`: User-defined color name (`DeviceSQLString`)

Sources: [src/pdb/mod.rs:713-727]()

### Playlist Row Types

Playlists are represented using two row types: `PlaylistTreeNode` for the tree structure and `PlaylistEntry` for track membership.

#### PlaylistTreeNode Row

Represents both folders and playlists in a hierarchical tree structure.

**Structure:**
- `parent_id`: Parent folder ID, 0 for root (`PlaylistTreeNodeId`)
- `unknown`: Unknown field
- `sort_order`: Sort order within parent
- `id`: Node ID (`PlaylistTreeNodeId`)
- `node_is_folder`: Non-zero if this is a folder, zero if playlist
- `name`: Display name (`DeviceSQLString`)

The `is_folder()` method returns `true` if `node_is_folder > 0`.

Sources: [src/pdb/mod.rs:789-813]()

#### PlaylistEntry Row

Links tracks to playlists in the correct order.

**Structure:**
- `entry_index`: Position within playlist (1-based)
- `track_id`: Track reference (`TrackId`)
- `playlist_id`: Playlist reference (`PlaylistTreeNodeId`)

Sources: [src/pdb/mod.rs:816-826]()

**Playlist Structure Diagram**

```mermaid
graph TD
    Root["Root<br/>parent_id=0<br/>node_is_folder=1"]
    Root --> Folder1["Folder: Techno<br/>parent_id=Root<br/>node_is_folder=1"]
    Root --> Playlist1["Playlist: Favorites<br/>parent_id=Root<br/>node_is_folder=0"]
    Folder1 --> Playlist2["Playlist: Deep Techno<br/>parent_id=Folder1<br/>node_is_folder=0"]
    
    Playlist1 -.PlaylistEntry.-> Track1["Track 1<br/>entry_index=1"]
    Playlist1 -.PlaylistEntry.-> Track2["Track 2<br/>entry_index=2"]
    Playlist2 -.PlaylistEntry.-> Track3["Track 3<br/>entry_index=1"]
```

Sources: [src/pdb/mod.rs:789-826]()

### History Row Types

History playlists track which songs were played on a device. They use a similar two-row structure to regular playlists.

#### HistoryPlaylist Row

Metadata for a history playlist.

**Structure:**
- `id`: History playlist ID (`HistoryPlaylistId`)
- `name`: Playlist name (`DeviceSQLString`)

Sources: [src/pdb/mod.rs:741-749]()

#### HistoryEntry Row

Links tracks to history playlists.

**Structure:**
- `track_id`: Track reference (`TrackId`)
- `playlist_id`: History playlist reference (`HistoryPlaylistId`)
- `entry_index`: Position within history playlist

Sources: [src/pdb/mod.rs:752-762]()

### Artwork Row

Points to album artwork image files.

**Structure:**
- `id`: Artwork ID (`ArtworkId`)
- `path`: Path to artwork file (`DeviceSQLString`)

Artwork paths typically follow the pattern `/PIONEER/Artwork/NNNNN/aN.jpg` where NNNNN is a folder number and N is the artwork ID.

Sources: [src/pdb/mod.rs:702-710]()

### ColumnEntry Row

Defines metadata categories that tracks can be browsed by on CDJ players.

**Structure:**
- `id`: Column ID (stable identifier)
- `unknown0`: Unknown field (possibly display configuration)
- `column_name`: Category name with Unicode annotation markers (`DeviceSQLString`)

The `column_name` field contains strings prefixed with `\u{fffa}` and postfixed with `\u{fffb}` (interlinear annotation characters). Despite being ASCII content, they use `DeviceSQLString::LongBody` format.

Example categories: "GENRE", "ARTIST", "ALBUM", "BPM", "KEY"

Sources: [src/pdb/mod.rs:829-849]()

## Extended Database Row Types

Extended row types appear only in `exportExt.pdb` files and provide support for user-defined tags and categories.

**Extended Row Type Diagram**

```mermaid
graph TD
    ExtRow["ExtRow enum"]
    ExtRow --> TagOrCategory["Tag(TagOrCategory)<br/>Tag or category definition"]
    ExtRow --> TrackTag["TrackTag(TrackTag)<br/>M:N junction table"]
    
    TagOrCategory --> TagFields["subtype, index_shift<br/>parent_id: ParentId<br/>position, id: TagId<br/>raw_is_category<br/>offsets: TagOrCategoryStrings"]
    
    TrackTag --> TrackTagFields["track_id: TrackId<br/>tag_id: TagId<br/>unknown_const: u32"]
    
    TagOrCategoryStrings["TagOrCategoryStrings"]
    TagOrCategoryStrings --> Name["name: DeviceSQLString"]
    TagOrCategoryStrings --> Unknown["unknown: DeviceSQLString"]
```

Sources: [src/pdb/ext.rs:60-153]()

### TagOrCategory Row

Represents both tags and categories. Categories can contain tags, creating a hierarchical structure.

**Structure:**
- `subtype`: Determines offset size (0x0680 for 8-bit, 0x0684 for 16-bit)
- `index_shift`: Increments by 0x20 per row
- `unknown1`, `unknown2`: Unknown fields (not always zero)
- `parent_id`: Parent category ID if tag, or `None` if category (`ParentId`)
- `position`: Zero-based position within parent/list
- `id`: Tag or category ID (`TagId`)
- `raw_is_category`: Non-zero if category, zero if tag
- `offsets`: Contains `TagOrCategoryStrings` (name and unknown string)

**ParentId Type:** The `ParentId` wrapper uses `Option<NonZero<u32>>` to represent optional parent relationships. A value of zero indicates no parent.

Sources: [src/pdb/ext.rs:60-94]()

### TrackTag Row

M:N junction table linking tracks to tags.

**Structure:**
- Magic value: Always 0 (validated during parsing)
- `track_id`: Track reference (`TrackId`)
- `tag_id`: Tag reference (`TagId`)
- `unknown_const`: Unknown field, appears to always be 3

Sources: [src/pdb/ext.rs:97-109]()

**Tag Relationship Example**

```mermaid
graph LR
    Category1["Category: Genre<br/>parent_id=None<br/>raw_is_category=1"]
    Category2["Category: Mood<br/>parent_id=None<br/>raw_is_category=1"]
    
    Tag1["Tag: Techno<br/>parent_id=Genre<br/>raw_is_category=0"]
    Tag2["Tag: Dark<br/>parent_id=Mood<br/>raw_is_category=0"]
    
    Category1 --> Tag1
    Category2 --> Tag2
    
    Track["Track ID 1"]
    
    Tag1 -.TrackTag.-> Track
    Tag2 -.TrackTag.-> Track
```

Sources: [src/pdb/ext.rs:60-109]()

## Common Field Patterns

Several patterns appear across multiple row types.

### ID Fields

Most row types include an `id` field that uniquely identifies the row within its table. These use type-safe wrappers:

- `TrackId`, `ArtistId`, `AlbumId`, `GenreId`, `KeyId`, `LabelId`
- `ArtworkId`, `PlaylistTreeNodeId`, `HistoryPlaylistId`
- `TagId` (extended database only)

All ID types are `u32` wrappers with little-endian encoding.

Sources: [src/pdb/mod.rs:569-620](), [src/pdb/ext.rs:27-30]()

### Subtype Field

Many row types include a `subtype` field (`Subtype` wrapper around `u16`) that determines the offset size for `OffsetArrayContainer` fields.

The `get_offset_size()` method returns:
- `OffsetSize::U8` if bit 0x04 is not set
- `OffsetSize::U16` if bit 0x04 is set

Common subtype values:
- `0x60` (Artist): 8-bit offsets
- `0x64` (Artist): 16-bit offsets
- `0x80` (Album): 8-bit offsets
- `0x24` (Track): 8-bit offsets
- `0x0680` (Tag): 8-bit offsets
- `0x0684` (Tag): 16-bit offsets

Sources: [src/pdb/mod.rs:547-566]()

### String Fields

Row types use two approaches for strings:

1. **Direct `DeviceSQLString`**: Simple fields like `Genre.name`, `Label.name`
2. **Via `OffsetArrayContainer`**: Complex types like `Track`, `Artist`, `Album` that need multiple strings

See [String Encoding (DeviceSQLString)](#4.5) for details on string encoding.

### Padding and Alignment

Many row types include explicit padding fields (`ExplicitPadding`) to align rows to 4-byte boundaries within pages. The padding amount varies by row type:

- Artist: 0x30 bytes
- Track: Variable (0x32, 0x35, or 0x40 bytes depending on row)

Sources: [src/pdb/mod.rs:660-676](), [src/pdb/mod.rs:968-1044]()

## Row Type Binary Format Summary

**Row Parsing Flow**

```mermaid
graph TD
    PageType["PageType<br/>(from Page header)"]
    PageType --> PlainCheck{Database type?}
    PlainCheck -->|Plain| PlainPageType["PlainPageType enum<br/>(e.g., Tracks=0, Artists=2)"]
    PlainCheck -->|Ext| ExtPageType["ExtPageType enum<br/>(e.g., Tag=3, TrackTag=4)"]
    
    PlainPageType --> RowParse1["Parse as PlainRow<br/>Match on page_type"]
    ExtPageType --> RowParse2["Parse as ExtRow<br/>Match on page_type"]
    
    RowParse1 --> RowVariants["Track<br/>Artist<br/>Album<br/>Genre<br/>etc."]
    RowParse2 --> ExtVariants["TagOrCategory<br/>TrackTag"]
```

Sources: [src/pdb/mod.rs:59-72](), [src/pdb/mod.rs:78-123](), [src/pdb/ext.rs:112-153]()

All row types use the `binrw` crate for declarative binary parsing with little-endian byte order. The `page_type` argument from the containing page determines which row variant to parse.

**Key Binary Parsing Attributes:**
- `#[brw(little)]`: Little-endian byte order
- `#[br(import(page_type: ...))]`: Pass page type for variant selection
- `#[br(pre_assert(...))]`: Validate page type matches expected row type
- `#[brw(args(...))]`: Pass arguments to nested structures

Sources: [src/pdb/mod.rs:1-40](), [src/pdb/mod.rs:1046-1094]()

---

# Page: PDB Relationships

# PDB Relationships

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/pdb/unit_tests/artworks_page.bin](data/pdb/unit_tests/artworks_page.bin)
- [data/pdb/unit_tests/history_entries_page.bin](data/pdb/unit_tests/history_entries_page.bin)
- [data/pdb/unit_tests/history_playlists_page.bin](data/pdb/unit_tests/history_playlists_page.bin)
- [data/pdb/unit_tests/playlist_tree_page.bin](data/pdb/unit_tests/playlist_tree_page.bin)
- [data/pdb/unit_tests/tag_page.bin](data/pdb/unit_tests/tag_page.bin)
- [data/pdb/unit_tests/track_tag_page.bin](data/pdb/unit_tests/track_tag_page.bin)
- [src/pdb/ext.rs](src/pdb/ext.rs)
- [src/pdb/mod.rs](src/pdb/mod.rs)
- [src/pdb/offset_array.rs](src/pdb/offset_array.rs)
- [src/pdb/test.rs](src/pdb/test.rs)

</details>



This page documents how rows in the PDB database reference each other through foreign key identifiers. It covers the relational structure between tracks, artists, albums, playlists, tags, and other entities within both standard (`export.pdb`) and extended (`exportExt.pdb`) database files.

For information about the overall PDB file structure and data model, see [4.1](#4.1) and [4.2](#4.2). For details about individual row type fields, see [4.3](#4.3).

## Foreign Key ID Types

The PDB format implements a type-safe foreign key system using dedicated ID wrapper types. Each entity type has its own ID struct that wraps a `u32` value, preventing accidental confusion between different types of identifiers.

### Core ID Types

| ID Type | Purpose | Defined In |
|---------|---------|------------|
| `TrackId` | Identifies track rows | [src/pdb/mod.rs:569-572]() |
| `ArtistId` | Identifies artist rows | [src/pdb/mod.rs:587-590]() |
| `AlbumId` | Identifies album rows | [src/pdb/mod.rs:581-584]() |
| `GenreId` | Identifies genre rows | [src/pdb/mod.rs:593-596]() |
| `KeyId` | Identifies musical key rows | [src/pdb/mod.rs:599-602]() |
| `LabelId` | Identifies record label rows | [src/pdb/mod.rs:605-608]() |
| `ArtworkId` | Identifies artwork rows | [src/pdb/mod.rs:575-578]() |
| `PlaylistTreeNodeId` | Identifies playlist tree nodes | [src/pdb/mod.rs:611-614]() |
| `HistoryPlaylistId` | Identifies history playlists | [src/pdb/mod.rs:617-620]() |

### Extended Database ID Types

| ID Type | Purpose | Defined In |
|---------|---------|------------|
| `TagId` | Identifies tags or categories | [src/pdb/ext.rs:27-30]() |
| `ParentId` | Optional parent category ID | [src/pdb/ext.rs:32-40]() |

All ID types are serialized as little-endian `u32` values. A zero ID value typically indicates the absence of a relationship (e.g., a track with no album has `album_id: AlbumId(0)`).

**Sources:** [src/pdb/mod.rs:569-620](), [src/pdb/ext.rs:27-40]()

## Track Metadata Relationships

The `Track` row type contains the most foreign key references, linking tracks to their associated metadata entities. This creates a star schema with tracks at the center.

```mermaid
graph LR
    Track["Track Row"]
    Track -->|artist_id| Artist["Artist Row"]
    Track -->|album_id| Album["Album Row"]
    Track -->|genre_id| Genre["Genre Row"]
    Track -->|key_id| Key["Key Row"]
    Track -->|label_id| Label["Label Row"]
    Track -->|artwork_id| Artwork["Artwork Row"]
    Track -->|composer_id| Composer["Artist Row"]
    Track -->|orig_artist_id| OrigArtist["Artist Row"]
    Track -->|remixer_id| Remixer["Artist Row"]
    
    Album -->|artist_id| AlbumArtist["Artist Row"]
```

### Track Foreign Key Fields

The `Track` struct contains the following foreign key fields:

| Field | Type | Purpose |
|-------|------|---------|
| `artist_id` | `ArtistId` | Primary performing artist |
| `album_id` | `AlbumId` | Album containing this track |
| `genre_id` | `GenreId` | Musical genre classification |
| `key_id` | `KeyId` | Musical key (for harmonic mixing) |
| `label_id` | `LabelId` | Record label |
| `artwork_id` | `ArtworkId` | Cover art image reference |
| `composer_id` | `ArtistId` | Track composer (if different from performer) |
| `orig_artist_id` | `ArtistId` | Original artist (for covers/remixes) |
| `remixer_id` | `ArtistId` | Remix artist |

Note that multiple fields reference `Artist` rows (`artist_id`, `composer_id`, `orig_artist_id`, `remixer_id`), allowing a track to associate with different artists in different roles.

**Sources:** [src/pdb/mod.rs:968-1044]()

### Album-to-Artist Relationship

The `Album` row also contains a foreign key to establish the album's primary artist:

```rust
pub struct Album {
    // ...
    artist_id: ArtistId,  // Line 647
    id: AlbumId,
    // ...
}
```

This creates a two-level relationship: `Track` → `Album` → `Artist`, in addition to the direct `Track` → `Artist` relationship.

**Sources:** [src/pdb/mod.rs:636-657]()

## Playlist Structure and Relationships

Playlists are represented using two types of relationships: a hierarchical tree structure for folders and playlists, and a many-to-many junction table linking playlists to tracks.

### Playlist Tree Hierarchy

```mermaid
graph TD
    Root["Root<br/>parent_id: 0"]
    Folder1["Folder 'current set'<br/>parent_id: 0<br/>is_folder: true"]
    Folder2["Folder 'archived'<br/>parent_id: 0<br/>is_folder: true"]
    Playlist1["Playlist 'Weekend Mix'<br/>parent_id: 1<br/>is_folder: false"]
    Playlist2["Playlist 'Deep House'<br/>parent_id: 2<br/>is_folder: false"]
    
    Root --> Folder1
    Root --> Folder2
    Folder1 --> Playlist1
    Folder2 --> Playlist2
```

The `PlaylistTreeNode` row represents both folders and playlists in a single table using a self-referencing foreign key:

| Field | Type | Purpose |
|-------|------|---------|
| `parent_id` | `PlaylistTreeNodeId` | Parent folder (0 for root-level nodes) |
| `id` | `PlaylistTreeNodeId` | This node's unique ID |
| `node_is_folder` | `u32` | Non-zero if folder, zero if playlist |
| `sort_order` | `u32` | Display order within parent |

**Sources:** [src/pdb/mod.rs:789-813]()

### Playlist-to-Track Relationships

The `PlaylistEntry` row implements a many-to-many junction table between playlists and tracks:

```mermaid
graph LR
    Playlist1["PlaylistTreeNode<br/>id: 6<br/>name: 'Weekend Mix'"]
    Playlist2["PlaylistTreeNode<br/>id: 7<br/>name: 'Deep House'"]
    
    Entry1["PlaylistEntry<br/>playlist_id: 6<br/>track_id: 1<br/>entry_index: 1"]
    Entry2["PlaylistEntry<br/>playlist_id: 6<br/>track_id: 5<br/>entry_index: 2"]
    Entry3["PlaylistEntry<br/>playlist_id: 7<br/>track_id: 1<br/>entry_index: 1"]
    
    Track1["Track<br/>id: 1<br/>title: 'Demo Track 1'"]
    Track5["Track<br/>id: 5<br/>title: 'Demo Track 5'"]
    
    Playlist1 -.->|playlist_id| Entry1
    Playlist1 -.->|playlist_id| Entry2
    Playlist2 -.->|playlist_id| Entry3
    
    Entry1 -.->|track_id| Track1
    Entry2 -.->|track_id| Track5
    Entry3 -.->|track_id| Track1
```

The `PlaylistEntry` struct contains:

| Field | Type | Purpose |
|-------|------|---------|
| `entry_index` | `u32` | Position within playlist (1-based) |
| `track_id` | `TrackId` | Track in this position |
| `playlist_id` | `PlaylistTreeNodeId` | Containing playlist |

The `entry_index` field determines the order of tracks within a playlist. Multiple playlists can reference the same track through different `PlaylistEntry` rows.

**Sources:** [src/pdb/mod.rs:816-826]()

## History Playlist Relationships

History playlists follow a similar pattern to regular playlists but use separate table types and ID namespaces.

### History Structure

```mermaid
graph LR
    HistPlaylist["HistoryPlaylist<br/>id: 1<br/>name: 'HISTORY 001'"]
    
    Entry1["HistoryEntry<br/>playlist_id: 1<br/>track_id: 35<br/>entry_index: 1"]
    Entry2["HistoryEntry<br/>playlist_id: 1<br/>track_id: 12<br/>entry_index: 2"]
    Entry3["HistoryEntry<br/>playlist_id: 1<br/>track_id: 35<br/>entry_index: 3"]
    
    Track35["Track<br/>id: 35"]
    Track12["Track<br/>id: 12"]
    
    HistPlaylist -.->|playlist_id| Entry1
    HistPlaylist -.->|playlist_id| Entry2
    HistPlaylist -.->|playlist_id| Entry3
    
    Entry1 -.->|track_id| Track35
    Entry2 -.->|track_id| Track12
    Entry3 -.->|track_id| Track35
```

The `HistoryEntry` row structure is identical to `PlaylistEntry` but references `HistoryPlaylistId` instead:

| Field | Type | Purpose |
|-------|------|---------|
| `track_id` | `TrackId` | Played track |
| `playlist_id` | `HistoryPlaylistId` | History playlist session |
| `entry_index` | `u32` | Play order (1-based) |

Note that the same track can appear multiple times in a history playlist (e.g., `track_id: 35` at both `entry_index: 1` and `entry_index: 3` above), representing repeated plays.

**Sources:** [src/pdb/mod.rs:741-762]()

## Tag Relationships (Extended Database)

The extended database (`exportExt.pdb`) introduces a tagging system with hierarchical categories and a many-to-many relationship between tags and tracks.

### Tag Category Hierarchy

Tags can be organized into categories using the `ParentId` field:

```mermaid
graph TD
    Cat1["TagOrCategory<br/>id: 1<br/>name: 'Genre Tags'<br/>parent_id: None<br/>is_category: true"]
    Cat2["TagOrCategory<br/>id: 2<br/>name: 'Mood Tags'<br/>parent_id: None<br/>is_category: true"]
    
    Tag1["TagOrCategory<br/>id: 100<br/>name: 'House'<br/>parent_id: Some(1)<br/>is_category: false"]
    Tag2["TagOrCategory<br/>id: 101<br/>name: 'Techno'<br/>parent_id: Some(1)<br/>is_category: false"]
    Tag3["TagOrCategory<br/>id: 200<br/>name: 'Energetic'<br/>parent_id: Some(2)<br/>is_category: false"]
    
    Cat1 --> Tag1
    Cat1 --> Tag2
    Cat2 --> Tag3
```

The `TagOrCategory` row can represent either a category or a tag:

| Field | Type | Purpose |
|-------|------|---------|
| `id` | `TagId` | Unique identifier |
| `parent_id` | `ParentId` | Parent category (None for root categories) |
| `raw_is_category` | `u32` | Non-zero if category, zero if tag |
| `position` | `u32` | Display order within parent |

The `ParentId` type is an `Option<NonZero<u32>>`, where `None` (serialized as 0) indicates a root-level category.

**Sources:** [src/pdb/ext.rs:60-94]()

### Track-to-Tag Relationships

The `TrackTag` row implements a junction table between tracks and tags:

```mermaid
graph LR
    Track1["Track<br/>id: 1"]
    Track2["Track<br/>id: 2"]
    Track5["Track<br/>id: 5"]
    
    TT1["TrackTag<br/>track_id: 1<br/>tag_id: 100"]
    TT2["TrackTag<br/>track_id: 1<br/>tag_id: 200"]
    TT3["TrackTag<br/>track_id: 2<br/>tag_id: 101"]
    TT4["TrackTag<br/>track_id: 5<br/>tag_id: 100"]
    
    Tag100["Tag<br/>id: 100<br/>name: 'House'"]
    Tag101["Tag<br/>id: 101<br/>name: 'Techno'"]
    Tag200["Tag<br/>id: 200<br/>name: 'Energetic'"]
    
    Track1 -.-> TT1
    Track1 -.-> TT2
    Track2 -.-> TT3
    Track5 -.-> TT4
    
    TT1 -.-> Tag100
    TT2 -.-> Tag200
    TT3 -.-> Tag101
    TT4 -.-> Tag100
```

The `TrackTag` structure is simple:

| Field | Type | Purpose |
|-------|------|---------|
| `track_id` | `TrackId` | Tagged track |
| `tag_id` | `TagId` | Applied tag |
| `unknown_const` | `u32` | Always 3 (unknown purpose) |

Each `TrackTag` row represents a single tag applied to a single track. Multiple tags on a track require multiple rows.

**Sources:** [src/pdb/ext.rs:97-109]()

## Complete Relationship Diagram

This diagram shows all relationship types in both standard and extended PDB databases:

```mermaid
graph TB
    subgraph "Core Metadata"
        Track["Track"]
        Artist["Artist"]
        Album["Album"]
        Genre["Genre"]
        Key["Key"]
        Label["Label"]
        Artwork["Artwork"]
        Color["Color"]
    end
    
    subgraph "Playlist System"
        PLNode["PlaylistTreeNode"]
        PLEntry["PlaylistEntry"]
    end
    
    subgraph "History System"
        HistPL["HistoryPlaylist"]
        HistEntry["HistoryEntry"]
    end
    
    subgraph "Tag System (Extended)"
        TagCat["TagOrCategory"]
        TrackTag["TrackTag"]
    end
    
    Track -->|artist_id| Artist
    Track -->|composer_id| Artist
    Track -->|orig_artist_id| Artist
    Track -->|remixer_id| Artist
    Track -->|album_id| Album
    Track -->|genre_id| Genre
    Track -->|key_id| Key
    Track -->|label_id| Label
    Track -->|artwork_id| Artwork
    Track -->|color| Color
    
    Album -->|artist_id| Artist
    
    PLNode -->|parent_id| PLNode
    PLEntry -->|playlist_id| PLNode
    PLEntry -->|track_id| Track
    
    HistEntry -->|playlist_id| HistPL
    HistEntry -->|track_id| Track
    
    TagCat -->|parent_id| TagCat
    TrackTag -->|track_id| Track
    TrackTag -->|tag_id| TagCat
```

**Sources:** [src/pdb/mod.rs:1-1200](), [src/pdb/ext.rs:1-154]()

## Relationship Validation and Constraints

The PDB format does not enforce referential integrity at the file format level. Invalid foreign keys (e.g., a `TrackId` that references a non-existent track) are syntactically valid but semantically meaningless. Applications reading PDB files should implement their own validation logic.

### Zero IDs and Optional Relationships

A zero ID value (e.g., `ArtistId(0)`) conventionally indicates the absence of a relationship. For example:

```rust
// From test case at line 189
Track {
    composer_id: ArtistId(0),  // No composer
    artwork_id: ArtworkId(0),  // No artwork
    genre_id: GenreId(0),      // No genre
    album_id: AlbumId(0),      // No album
    artist_id: ArtistId(1),    // Has artist
    // ...
}
```

The extended database's `ParentId` type explicitly represents optional relationships using `Option<NonZero<u32>>`, making the distinction between "no parent" and "parent with ID 0" unambiguous.

**Sources:** [src/pdb/test.rs:183-250](), [src/pdb/ext.rs:32-40]()

## Traversing Relationships in Code

To resolve a foreign key relationship, applications must:

1. Read the appropriate table from the `Header`
2. Iterate through pages in the table
3. Search row groups for the row with matching ID

Example traversal pattern for resolving a track's artist:

```
1. Read track from Tracks table
2. Extract artist_id from track
3. Navigate to Artists table in header
4. Iterate through artist pages
5. Find artist row where id == artist_id
```

The `Header::read_pages` method (line 201-225) provides page traversal functionality, following the linked list of pages for a given table.

**Sources:** [src/pdb/mod.rs:199-226]()

---

# Page: String Encoding (DeviceSQLString)

# String Encoding (DeviceSQLString)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/pdb/unit_tests/artworks_page.bin](data/pdb/unit_tests/artworks_page.bin)
- [data/pdb/unit_tests/playlist_tree_page.bin](data/pdb/unit_tests/playlist_tree_page.bin)
- [src/pdb/ext.rs](src/pdb/ext.rs)
- [src/pdb/mod.rs](src/pdb/mod.rs)
- [src/pdb/offset_array.rs](src/pdb/offset_array.rs)
- [src/pdb/string.rs](src/pdb/string.rs)
- [src/pdb/test.rs](src/pdb/test.rs)

</details>



This page documents the `DeviceSQLString` format, a variable-length string encoding system used throughout PDB database files. This custom format optimizes space usage by providing a compact representation for short ASCII strings while supporting full Unicode (UCS-2LE) encoding for longer or non-ASCII text. For information about other complex field layouts in PDB rows, see [Complex Field Layouts (OffsetArrayContainer)](#4.6).

## Overview

The PDB format uses `DeviceSQLString` instead of standard null-terminated or length-prefixed strings. This encoding scheme adapts to string content and length, choosing the most space-efficient representation:

- **ShortASCII**: For ASCII strings up to 126 characters, uses a single-byte header
- **Long**: For longer strings or non-ASCII content, uses a multi-byte header with encoding flags

The format is designed to minimize storage overhead in the binary database while maintaining support for internationalized text.

**Sources:** [src/pdb/string.rs:1-338]()

## Format Variants

```mermaid
graph TD
    DeviceSQLString["DeviceSQLString"]
    DeviceSQLString --> ShortASCII["ShortASCII Variant"]
    DeviceSQLString --> Long["Long Variant"]
    
    ShortASCII --> ShortCriteria["Criteria:<br/>• ASCII only<br/>• Length ≤ 126 chars<br/>• Header LSB = 1"]
    
    Long --> LongASCII["Long ASCII"]
    Long --> LongUCS2["Long UCS-2LE<br/>(UTF-16)"]
    Long --> LongISRC["Long ISRC<br/>(Special Case)"]
    
    LongASCII --> LongASCIICriteria["Flag: 0x40<br/>ASCII encoding"]
    LongUCS2 --> LongUCS2Criteria["Flag: 0x90<br/>UCS-2 Little Endian"]
    LongISRC --> LongISRCCriteria["Flag: 0x90<br/>Magic: 0x03<br/>Null-terminated"]
    
    ShortASCII -.impl.-> DeviceSQLStringImpl
    Long -.impl.-> DeviceSQLStringImpl
    
    DeviceSQLStringImpl["DeviceSQLStringImpl<br/>(enum in string.rs)"]
    LongASCII -.impl.-> LongBody
    LongUCS2 -.impl.-> LongBody
    LongISRC -.impl.-> LongBody
    LongBody["LongBody<br/>(enum in string.rs)"]
```

**Sources:** [src/pdb/string.rs:57-192]()

## ShortASCII Format

The ShortASCII variant optimizes storage for common short ASCII strings. The header byte encodes both the format discriminator and the length.

### Binary Structure

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0x00 | 1 | Header | `((length + 1) << 1) \| 1` |
| 0x01 | N | Content | ASCII bytes (not null-terminated) |

### Header Byte Format

```mermaid
graph LR
    HeaderByte["Header Byte"]
    HeaderByte --> Bit0["Bit 0: Always 1<br/>(discriminator)"]
    HeaderByte --> Bits17["Bits 1-7:<br/>Length + 1"]
    
    Decode["Decode length:<br/>length = (header >> 1) - 1"]
    Bits17 --> Decode
```

**Maximum length:** 126 characters (when header byte = 0xFF: `(0xFF >> 1) - 1 = 126`)

**Empty string:** Header byte = 0x03 (represents length 0: `(0x03 >> 1) - 1 = 0`)

### Example

```
String: "foo"
Binary: 0x09 0x66 0x6F 0x6F

Header: 0x09 = 0b00001001
  - Bit 0: 1 (ShortASCII marker)
  - Bits 1-7: 0b0000100 = 4
  - Length: (4 - 1) = 3
Content: "foo" (ASCII bytes)
```

**Sources:** [src/pdb/string.rs:165-176](), [src/pdb/string.rs:243-252]()

## Long Format

The Long format is used when strings exceed the ShortASCII size limit or contain non-ASCII characters. It consists of a 4-byte header followed by the content.

### Binary Structure

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0x00 | 1 | Flags | Encoding flags (LSB = 0) |
| 0x01 | 2 | Length | Content byte count + 4 (little-endian) |
| 0x03 | 1 | Padding | Always 0x00 |
| 0x04 | N | Content | Variable content based on flags |

### Flag Values

| Flag | Encoding | Description |
|------|----------|-------------|
| 0x40 | ASCII | Single-byte ASCII characters |
| 0x90 | UCS-2LE or ISRC | UTF-16 Little Endian or ISRC special case |

**Sources:** [src/pdb/string.rs:178-192](), [src/pdb/string.rs:194-229]()

## Long ASCII Variant

Used for ASCII strings longer than 126 characters.

```mermaid
graph LR
    Flags["Flags: 0x40"]
    Length["Length: content_bytes + 4"]
    Padding["Padding: 0x00"]
    Content["Content: ASCII bytes"]
    
    Flags --> Length
    Length --> Padding
    Padding --> Content
```

### Example

```
String: "Lorem ipsum..." (127 chars)
Binary: 0x40 0x83 0x00 0x00 [127 ASCII bytes]

Flags:   0x40 (ASCII encoding)
Length:  0x0083 = 131 = 127 + 4
Padding: 0x00
Content: 127 ASCII bytes
```

**Sources:** [src/pdb/string.rs:255-271]()

## Long UCS-2LE Variant

Used for strings containing non-ASCII Unicode characters. Each character is encoded as a 16-bit value in little-endian format.

```mermaid
graph LR
    Flags["Flags: 0x90"]
    Length["Length: byte_count + 4<br/>(must be even)"]
    Padding["Padding: 0x00"]
    Content["Content: UCS-2LE encoded<br/>(UTF-16 LE codepoints)"]
    
    Flags --> Length
    Length --> Padding
    Padding --> Content
```

### Example

```
String: "I ❤ Rust"
Binary: 0x90 0x14 0x00 0x00 [UCS-2LE bytes]

Flags:   0x90 (UCS-2LE encoding)
Length:  0x0014 = 20 = 16 + 4
Padding: 0x00
Content: 
  0x49 0x00  ('I')
  0x20 0x00  (' ')
  0x64 0x27  (U+2764 '❤')
  0x20 0x00  (' ')
  0x52 0x00  ('R')
  0x75 0x00  ('u')
  0x73 0x00  ('s')
  0x74 0x00  ('t')
```

**Note:** The PDB format may only support UCS-2 (Basic Multilingual Plane), not full UTF-16 with surrogate pairs.

**Sources:** [src/pdb/string.rs:273-281](), [src/pdb/string.rs:76-80]()

## ISRC Special Case

The ISRC (International Standard Recording Code) format is an anomaly in Pioneer's implementation. ISRC codes stored in Track rows use the Long format with UCS-2LE flags but include a magic byte and null terminator.

### Structure

```mermaid
graph LR
    Flags["Flags: 0x90<br/>(same as UCS-2LE)"]
    Length["Length: isrc_length + 2 + 4"]
    Padding["Padding: 0x00"]
    Magic["Magic: 0x03"]
    ISRC["ISRC: 12 ASCII chars"]
    Null["Null: 0x00"]
    
    Flags --> Length
    Length --> Padding
    Padding --> Magic
    Magic --> ISRC
    ISRC --> Null
```

### Validation

ISRC codes must meet strict requirements:
- Exactly 12 characters long
- ASCII-only characters
- Format: CC-XXX-YY-NNNNN (Country-Registrant-Year-Designation)

### Example

```
ISRC: "GBAYE6700149"
Binary: 0x90 0x12 0x00 0x00 0x03 [12 ASCII bytes] 0x00

Flags:   0x90 (uses UCS-2LE flag)
Length:  0x0012 = 18 = 12 + 2 + 4
Padding: 0x00
Magic:   0x03 (ISRC marker)
Content: "GBAYE6700149" (12 ASCII bytes)
Null:    0x00 (terminator)
```

**Empty ISRC:** Represented as ShortASCII empty string (0x03) when no ISRC is set.

**Sources:** [src/pdb/string.rs:87-105](), [src/pdb/string.rs:203-204](), [src/pdb/string.rs:301-319]()

## Code API

The `DeviceSQLString` struct provides methods for construction and conversion:

```mermaid
graph TD
    API["DeviceSQLString API"]
    
    API --> Construction["Construction Methods"]
    API --> Conversion["Conversion Methods"]
    API --> Utility["Utility Methods"]
    
    Construction --> NewMethod["new(string: &str)<br/>→ Result<DeviceSQLString, StringError>"]
    Construction --> NewISRC["new_isrc(string: String)<br/>→ Result<DeviceSQLString, StringError>"]
    Construction --> Empty["empty()<br/>→ DeviceSQLString"]
    
    Conversion --> IntoString["into_string(self)<br/>→ Result<String, StringError>"]
    Conversion --> FromStr["FromStr::from_str(s: &str)<br/>→ Result<DeviceSQLString, StringError>"]
    
    NewMethod -.automatically chooses.-> ShortASCII
    NewMethod -.automatically chooses.-> LongASCII
    NewMethod -.automatically chooses.-> LongUCS2
    NewISRC -.creates.-> ISRC["ISRC Format"]
    
    ShortASCII["ShortASCII<br/>(if ≤126 ASCII)"]
    LongASCII["Long ASCII<br/>(if >126 ASCII)"]
    LongUCS2["Long UCS-2LE<br/>(if non-ASCII)"]
```

### Method Details

| Method | Purpose | Notes |
|--------|---------|-------|
| `new(string: &str)` | Create from Rust string | Automatically chooses optimal variant |
| `new_isrc(string: String)` | Create ISRC format | Validates 12-char ASCII requirement |
| `empty()` | Create empty string | Returns ShortASCII with header 0x03 |
| `into_string(self)` | Extract Rust string | Consumes the `DeviceSQLString` |

### Error Handling

The `StringError` enum defines possible failures:

| Error | Cause |
|-------|-------|
| `TooLong` | String exceeds `i16::MAX` bytes |
| `InvalidISRC` | ISRC is not 12 ASCII characters |
| `Encoding` | Invalid UTF-8/UTF-16 data during decode |

**Sources:** [src/pdb/string.rs:20-35](), [src/pdb/string.rs:61-156]()

## Usage in PDB Rows

`DeviceSQLString` is used extensively throughout PDB row types:

### Direct String Fields

Many simple row types store strings directly:

```mermaid
graph TD
    RowTypes["PDB Row Types Using DeviceSQLString"]
    
    RowTypes --> Simple["Simple String Fields"]
    RowTypes --> Complex["OffsetArray Fields"]
    
    Simple --> Genre["Genre::name<br/>(string.rs line 737)"]
    Simple --> Label["Label::name<br/>(string.rs line 785)"]
    Simple --> Key["Key::name<br/>(string.rs line 774)"]
    Simple --> Color["Color::name<br/>(string.rs line 726)"]
    Simple --> Artwork["Artwork::path<br/>(string.rs line 709)"]
    Simple --> Playlist["PlaylistTreeNode::name<br/>(string.rs line 804)"]
    Simple --> History["HistoryPlaylist::name<br/>(string.rs line 748)"]
    Simple --> Column["ColumnEntry::column_name<br/>(string.rs line 848)"]
    
    Complex --> TrackStrings["TrackStrings<br/>(23 string fields)"]
    Complex --> TrailingName["TrailingName<br/>(Artist, Album)"]
    Complex --> TagStrings["TagOrCategoryStrings<br/>(exportExt.pdb)"]
```

### Examples from Actual Rows

**Genre Row** (simple field):
```rust
pub struct Genre {
    id: GenreId,
    name: DeviceSQLString,  // e.g., "Techno"
}
```

**Key Row** (simple field):
```rust
pub struct Key {
    id: KeyId,
    id2: u32,
    name: DeviceSQLString,  // e.g., "Dm", "A♯m"
}
```

**Artwork Row** (file path):
```rust
pub struct Artwork {
    id: ArtworkId,
    path: DeviceSQLString,  // e.g., "/PIONEER/Artwork/00001/a1.jpg"
}
```

**Sources:** [src/pdb/mod.rs:729-786](), [src/pdb/mod.rs:701-710]()

### Complex OffsetArray Fields

Track rows use `OffsetArrayContainer` with 23 string fields:

```mermaid
graph LR
    TrackRow["Track Row"]
    TrackRow --> OffsetContainer["OffsetArrayContainer<br/><TrackStrings, 23>"]
    
    OffsetContainer --> Metadata["Metadata Strings"]
    OffsetContainer --> Dates["Date Strings"]
    OffsetContainer --> Paths["Path Strings"]
    
    Metadata --> Title["title: DeviceSQLString"]
    Metadata --> Comment["comment: DeviceSQLString"]
    Metadata --> MixName["mix_name: DeviceSQLString"]
    
    Dates --> DateAdded["date_added: DeviceSQLString"]
    Dates --> ReleaseDate["release_date: DeviceSQLString"]
    Dates --> AnalyzeDate["analyze_date: DeviceSQLString"]
    
    Paths --> FilePath["file_path: DeviceSQLString"]
    Paths --> Filename["filename: DeviceSQLString"]
    Paths --> AnalyzePath["analyze_path: DeviceSQLString"]
    
    ISRC["isrc: DeviceSQLString<br/>(special ISRC format)"]
    OffsetContainer --> ISRC
```

**Track String Field Examples:**

| Field | Example Value | Notes |
|-------|---------------|-------|
| `isrc` | "GBAYE6700149" | Uses ISRC special format |
| `title` | "Demo Track 1" | Short ASCII or Long depending on length |
| `file_path` | "/Contents/Music/track.mp3" | Long ASCII for paths |
| `date_added` | "2018-05-25" | ISO date format |
| `autoload_hotcues` | "ON" or "" | Flag stored as string |
| `kuvo_public` | "ON" or "" | Flag stored as string |

**Sources:** [src/pdb/mod.rs:851-962](), [src/pdb/mod.rs:964-1044]()

### Artist and Album Rows

These rows use `TrailingName` which wraps a single `DeviceSQLString`:

```rust
pub struct TrailingName {
    name: DeviceSQLString,
}

pub struct Artist {
    subtype: Subtype,
    index_shift: u16,
    id: ArtistId,
    offsets: OffsetArrayContainer<TrailingName, 2>,
    // ...
}

pub struct Album {
    subtype: Subtype,
    index_shift: u16,
    unknown2: u32,
    artist_id: ArtistId,
    id: AlbumId,
    unknown3: u32,
    offsets: OffsetArrayContainer<TrailingName, 2>,
    // ...
}
```

**Sources:** [src/pdb/mod.rs:622-633](), [src/pdb/mod.rs:659-676](), [src/pdb/mod.rs:635-657]()

## Binary Parsing Implementation

The `DeviceSQLString` uses `binrw` for declarative binary I/O:

```mermaid
graph TD
    BinRW["binrw Parsing"]
    
    BinRW --> ReadFirst["Read first byte"]
    ReadFirst --> CheckLSB["Check LSB (bit 0)"]
    
    CheckLSB -->|"LSB = 1"| ParseShort["Parse ShortASCII<br/>Length from header"]
    CheckLSB -->|"LSB = 0"| ParseLong["Parse Long format"]
    
    ParseLong --> ReadFlags["Read flags byte"]
    ParseLong --> ReadLength["Read 16-bit length"]
    ParseLong --> ReadPadding["Read padding (0x00)"]
    
    ReadFlags --> CheckFlags["Check flag value"]
    CheckFlags -->|"0x40"| ParseASCII["Parse ASCII bytes"]
    CheckFlags -->|"0x90 + 0x03"| ParseISRC["Parse ISRC<br/>(NullString)"]
    CheckFlags -->|"0x90"| ParseUCS2["Parse UCS-2LE<br/>(u16 array)"]
    
    ParseShort --> Content1["Vec<u8> content"]
    ParseASCII --> Content2["Vec<u8> content"]
    ParseISRC --> Content3["NullString content"]
    ParseUCS2 --> Content4["Vec<u16> content"]
```

### Discriminator Logic

The format uses the LSB of the first byte as a discriminator:
- **LSB = 1:** ShortASCII format
- **LSB = 0:** Long format

This allows single-byte lookahead to determine parsing strategy.

```rust
// ShortASCII variant
#[br(temp, assert(header & 0b1 == 1))]
header: u8,

// Long variant  
#[br(temp)]
#[br(assert(flags & 0b1 == 0))]
flags: u8,
```

**Sources:** [src/pdb/string.rs:158-192]()

## Examples from Test Data

### Playlist Tree Names

From [data/pdb/unit_tests/playlist_tree_page.bin]():

```
Row: PlaylistTreeNode { name: "folder", ... }
Binary: 0x0D 0x66 0x6F 0x6C 0x64 0x65 0x72
  - Header: 0x0D = (6+1)<<1 | 1
  - Length: 6
  - Content: "folder"

Row: PlaylistTreeNode { name: "listaa", ... }
Binary: 0x0D 0x6C 0x69 0x73 0x74 0x61 0x61
  - Header: 0x0D
  - Length: 6
  - Content: "listaa"
```

### Artwork Paths

From [data/pdb/unit_tests/artworks_page.bin]():

```
Row: Artwork { id: 1, path: "/PIONEER/Artwork/00001/a1.jpg" }
Binary: 0x3D 0x2F 0x50 0x49 0x4F 0x4E ... 0x6A 0x70 0x67
  - Header: 0x3D = (30+1)<<1 | 1
  - Length: 30
  - Content: "/PIONEER/Artwork/00001/a1.jpg"
```

### Track Strings

From [src/pdb/test.rs:183-271]():

```
Track title: "Demo Track 1"
isrc: "" (empty ISRC)
comment: "Tracks by www.loopmasters.com"
file_path: "/Contents/Loopmasters/UnknownAlbum/Demo Track 1.mp3"
autoload_hotcues: "ON"
date_added: "2018-05-25"
```

**Sources:** [data/pdb/unit_tests/playlist_tree_page.bin](), [data/pdb/unit_tests/artworks_page.bin](), [src/pdb/test.rs:183-271]()

## String Size Limits

| Variant | Maximum Length | Reason |
|---------|----------------|--------|
| ShortASCII | 126 characters | Header uses 7 bits for (length+1) |
| Long ASCII | 32,767 bytes | Length field is `i16` |
| Long UCS-2LE | 16,383 characters | Length field is `i16`, 2 bytes per char |

The implementation uses `i16::MAX` as the length limit and returns `StringError::TooLong` if exceeded.

**Sources:** [src/pdb/string.rs:18](), [src/pdb/string.rs:70-84](), [src/pdb/string.rs:285-299]()

---

# Page: Complex Field Layouts (OffsetArrayContainer)

# Complex Field Layouts (OffsetArrayContainer)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/pdb/unit_tests/artworks_page.bin](data/pdb/unit_tests/artworks_page.bin)
- [data/pdb/unit_tests/playlist_tree_page.bin](data/pdb/unit_tests/playlist_tree_page.bin)
- [src/pdb/ext.rs](src/pdb/ext.rs)
- [src/pdb/mod.rs](src/pdb/mod.rs)
- [src/pdb/offset_array.rs](src/pdb/offset_array.rs)
- [src/pdb/test.rs](src/pdb/test.rs)

</details>



The `OffsetArrayContainer` system provides a mechanism for storing variable-length fields within fixed-size table rows in PDB files. Rather than embedding variable-length data directly in row structures, this system uses an array of offsets that point to where each field is located within the row's data section. This allows rows to contain multiple strings and other variable-length data while maintaining efficient parsing and serialization.

For information about the string encoding used within these fields, see [String Encoding (DeviceSQLString)](#4.5). For the overall PDB row structure, see [PDB Row Types](#4.3).

## Purpose and Motivation

PDB rows contain both fixed-size fields (integers, IDs) and variable-length fields (strings, paths). The `OffsetArrayContainer` solves the problem of efficiently storing these variable-length fields by:

1. **Separating metadata from data**: Fixed offsets are stored at the beginning, followed by the actual variable-length data
2. **Supporting flexible layouts**: Different rows can have different numbers of variable-length fields
3. **Enabling efficient parsing**: The offsets allow direct seeking to specific fields without parsing all preceding data
4. **Accommodating different scales**: Using either 8-bit or 16-bit offsets depending on row size

Sources: [src/pdb/offset_array.rs:1-44](), [src/pdb/offset_array.rs:94-100]()

## Structure Overview

```mermaid
graph TB
    subgraph "OffsetArrayContainer&lt;T, N&gt;"
        OAC["OffsetArrayContainer"]
        OA["offsets: OffsetArray&lt;N&gt;"]
        INNER["inner: T"]
    end
    
    subgraph "OffsetArray&lt;N&gt; Enum"
        U8["U8([u8; N])"]
        U16["U16([u16; N])"]
    end
    
    subgraph "Example: TrackStrings"
        TS["TrackStrings struct"]
        ISRC["isrc: DeviceSQLString"]
        TITLE["title: DeviceSQLString"]
        PATH["file_path: DeviceSQLString"]
        MORE["... (20 more fields)"]
    end
    
    OAC --> OA
    OAC --> INNER
    OA -.can be.-> U8
    OA -.can be.-> U16
    INNER -.example.-> TS
    TS --> ISRC
    TS --> TITLE
    TS --> PATH
    TS --> MORE
```

**Structure Overview: OffsetArrayContainer and its components**

The system consists of three main components:

| Component | Type | Description |
|-----------|------|-------------|
| `OffsetArrayContainer<T, N>` | Generic struct | Main container holding offsets and inner data |
| `OffsetArray<N>` | Enum | Array of N offsets, either u8 or u16 |
| `T` (inner type) | Generic | Struct containing the actual variable-length fields |

Sources: [src/pdb/offset_array.rs:94-100](), [src/pdb/offset_array.rs:199-210]()

## Binary Layout

The data layout in a PDB file follows this pattern:

```mermaid
graph LR
    subgraph "Row Structure (example: Track)"
        FIXED["Fixed Fields<br/>(IDs, integers)"]
        OFFSETS["Offset Array<br/>(2 or 4 bytes)"]
        DATA["Variable Data<br/>(strings, etc.)"]
        PAD["Padding"]
    end
    
    FIXED --> OFFSETS
    OFFSETS --> DATA
    DATA --> PAD
    
    subgraph "Offset Array Detail"
        O1["offset[0]"]
        O2["offset[1]"]
        O3["offset[2]"]
        ON["offset[N-1]"]
    end
    
    OFFSETS -.contains.-> O1
    OFFSETS -.contains.-> O2
    OFFSETS -.contains.-> O3
    OFFSETS -.contains.-> ON
    
    O1 -.points to.-> DATA
    O2 -.points to.-> DATA
    O3 -.points to.-> DATA
    ON -.points to.-> DATA
```

**Binary Layout: How offsets and data are arranged in memory**

Each offset is relative to a calculated **base position**:
```
base_position = start_of_offset_array - offset_adjustment
actual_field_position = base_position + offset_value
```

The `offset_adjustment` parameter (passed during construction) allows the base to be positioned before the offset array starts, enabling compact encoding.

Sources: [src/pdb/offset_array.rs:124-140](), [src/pdb/offset_array.rs:219-243]()

## Offset Size Selection

The offset size (8-bit vs 16-bit) is determined by the `Subtype` field present in most row types:

```mermaid
graph TD
    SUBTYPE["Subtype field<br/>(in row header)"]
    CHECK{"Bit 0x04<br/>set?"}
    U8SIZE["OffsetSize::U8<br/>(8-bit offsets)"]
    U16SIZE["OffsetSize::U16<br/>(16-bit offsets)"]
    
    SUBTYPE --> CHECK
    CHECK -->|No| U8SIZE
    CHECK -->|Yes| U16SIZE
    
    U8SIZE --> U8LIMIT["Max offset: 255<br/>Compact storage"]
    U16SIZE --> U16LIMIT["Max offset: 65535<br/>Larger rows"]
```

**Offset Size Selection: How Subtype determines offset width**

The `Subtype::get_offset_size()` method extracts this information:

```rust
pub fn get_offset_size(&self) -> OffsetSize {
    if self.0 & 0x04 == 0 {
        OffsetSize::U8
    } else {
        OffsetSize::U16
    }
}
```

Common subtype values:
- `0x24` (Track) → U8 offsets
- `0x60` (Artist) → U8 offsets  
- `0x64` (Artist, alternate) → U16 offsets
- `0x80` (Album) → U8 offsets

Sources: [src/pdb/mod.rs:553-566](), [src/pdb/offset_array.rs:48-55]()

## Reading Process

```mermaid
sequenceDiagram
    participant Reader as "BinRead<br/>Reader"
    participant Container as "OffsetArrayContainer"
    participant OffsetArray as "OffsetArray"
    participant InnerType as "Inner Type T"
    participant Field as "Individual Field"
    
    Reader->>Container: read_options(offset_adj, offset_size, args)
    Container->>Container: Calculate start position
    Container->>OffsetArray: Read N offsets (u8 or u16)
    Container->>Container: Calculate base = start - offset_adj
    Container->>InnerType: read_options(base, &offsets, args)
    
    loop For each field in T
        InnerType->>OffsetArray: read_offset(index)
        OffsetArray->>OffsetArray: Calculate position = base + offset[index]
        OffsetArray->>Reader: Seek to position
        OffsetArray->>Field: Read field data
        Field-->>InnerType: Return field value
    end
    
    InnerType-->>Container: Return inner instance
    Container-->>Reader: Return OffsetArrayContainer
```

**Reading Process: Sequence of operations when parsing offset-based fields**

The reading process involves:

1. **Read offset array**: Parse N offsets from the stream (size determined by `OffsetSize`)
2. **Calculate base position**: `base = stream_start - offset_adjustment`
3. **Read inner type**: Pass base and offsets reference to inner type's reader
4. **Field-by-field reading**: Inner type uses `offsets.read_offset(index)` for each field
5. **Position calculation**: Each field's position is `base + offset[index]`

Sources: [src/pdb/offset_array.rs:142-165](), [src/pdb/offset_array.rs:249-258]()

## Writing Process

The writing process reverses the reading logic:

```mermaid
sequenceDiagram
    participant Writer as "BinWrite<br/>Writer"
    participant Container as "OffsetArrayContainer"
    participant OffsetArray as "OffsetArray"
    participant InnerType as "Inner Type T"
    participant Field as "Individual Field"
    
    Writer->>Container: write_options(offset_adj, offset_size, args)
    Container->>Container: Calculate start position
    Container->>OffsetArray: Write N offsets (u8 or u16)
    Container->>Container: Calculate base = start - offset_adj
    Container->>InnerType: write_options(base, &offsets, args)
    
    loop For each field in T
        InnerType->>OffsetArray: write_offset(index)
        OffsetArray->>OffsetArray: Calculate position = base + offset[index]
        OffsetArray->>Writer: Seek to position
        InnerType->>Field: Write field data
        Field-->>InnerType: Complete
    end
    
    InnerType-->>Container: Complete
    Container-->>Writer: Complete
```

**Writing Process: Sequence of operations when serializing offset-based fields**

Key aspects:
- The offsets must already be correctly set in the `OffsetArrayContainer` before writing
- The writer seeks to the calculated position for each field
- The `write_offset()` method handles seeking and writing for individual fields

Sources: [src/pdb/offset_array.rs:167-192](), [src/pdb/offset_array.rs:265-274]()

## Usage in Row Types

The `OffsetArrayContainer` is used by several row types in the PDB format:

### Track Row

The most complex usage, with 23 variable-length string fields:

```mermaid
graph TB
    subgraph "Track Row Structure"
        TRACK_FIXED["Fixed Fields<br/>(90 bytes)<br/>subtype, sample_rate,<br/>IDs, tempo, etc."]
        TRACK_OFFSETS["OffsetArrayContainer<br/>&lt;TrackStrings, 23&gt;"]
        TRACK_PAD["Padding<br/>(alignment)"]
    end
    
    subgraph "TrackStrings (23 fields)"
        TS_ISRC["isrc"]
        TS_UNKNOWN["unknown_string1..8"]
        TS_DATES["date_added, release_date, analyze_date"]
        TS_PATHS["analyze_path, file_path"]
        TS_TEXT["title, filename, comment, mix_name"]
        TS_FLAGS["kuvo_public, autoload_hotcues, message"]
    end
    
    TRACK_FIXED --> TRACK_OFFSETS
    TRACK_OFFSETS --> TRACK_PAD
    TRACK_OFFSETS -.contains.-> TS_ISRC
    TRACK_OFFSETS -.contains.-> TS_UNKNOWN
    TRACK_OFFSETS -.contains.-> TS_DATES
    TRACK_OFFSETS -.contains.-> TS_PATHS
    TRACK_OFFSETS -.contains.-> TS_TEXT
    TRACK_OFFSETS -.contains.-> TS_FLAGS
```

**Track Row: Most complex example with 23 offset-based fields**

The Track row at [src/pdb/mod.rs:965-1044]() uses:
```rust
offsets: OffsetArrayContainer<TrackStrings, 23>
```

With construction arguments:
```rust
#[brw(args(0x5A, subtype.get_offset_size(), ()))]
```

Where `0x5A` (90 bytes) is the offset adjustment, accounting for all fixed fields before the offset array.

Sources: [src/pdb/mod.rs:965-1044](), [src/pdb/mod.rs:851-962]()

### Artist Row

Simpler structure with just a name field:

```mermaid
graph TB
    subgraph "Artist Row Structure"
        ARTIST_FIXED["Fixed Fields<br/>(8 bytes)<br/>subtype, index_shift, id"]
        ARTIST_OFFSETS["OffsetArrayContainer<br/>&lt;TrailingName, 2&gt;"]
        ARTIST_PAD["Padding<br/>(0x30 bytes)"]
    end
    
    subgraph "TrailingName (2 offsets)"
        TN_OFFSET0["offset[0]<br/>(unused/reserved)"]
        TN_NAME["offset[1] → name"]
    end
    
    ARTIST_FIXED --> ARTIST_OFFSETS
    ARTIST_OFFSETS --> ARTIST_PAD
    ARTIST_OFFSETS -.contains.-> TN_OFFSET0
    ARTIST_OFFSETS -.contains.-> TN_NAME
```

**Artist Row: Simpler structure with trailing name**

The Artist row at [src/pdb/mod.rs:659-676]() uses:
```rust
offsets: OffsetArrayContainer<TrailingName, 2>
```

With construction arguments:
```rust
#[brw(args(8, subtype.get_offset_size(), ()))]
```

Sources: [src/pdb/mod.rs:659-676](), [src/pdb/mod.rs:622-633]()

### Album Row

Similar structure to Artist:

```mermaid
graph TB
    subgraph "Album Row Structure"
        ALBUM_FIXED["Fixed Fields<br/>(20 bytes)<br/>subtype, index_shift,<br/>artist_id, id, etc."]
        ALBUM_OFFSETS["OffsetArrayContainer<br/>&lt;TrailingName, 2&gt;"]
        ALBUM_PAD["Padding"]
    end
    
    ALBUM_FIXED --> ALBUM_OFFSETS
    ALBUM_OFFSETS --> ALBUM_PAD
```

**Album Row: Similar to Artist with album name**

The Album row at [src/pdb/mod.rs:635-657]() uses:
```rust
offsets: OffsetArrayContainer<TrailingName, 2>
```

With construction arguments:
```rust
#[brw(args(20, subtype.get_offset_size(), ()))]
```

Sources: [src/pdb/mod.rs:635-657]()

### TagOrCategory Row (Extended DB)

Used in the extended PDB format:

```mermaid
graph TB
    subgraph "TagOrCategory Row Structure"
        TAG_FIXED["Fixed Fields<br/>(28 bytes)<br/>subtype, index_shift,<br/>parent_id, position, id, etc."]
        TAG_OFFSETS["OffsetArrayContainer<br/>&lt;TagOrCategoryStrings, 3&gt;"]
        TAG_PAD["Padding<br/>(11 bytes)"]
    end
    
    subgraph "TagOrCategoryStrings (3 offsets)"
        TCS_0["offset[0]<br/>(unused/reserved)"]
        TCS_NAME["offset[1] → name"]
        TCS_UNK["offset[2] → unknown"]
    end
    
    TAG_FIXED --> TAG_OFFSETS
    TAG_OFFSETS --> TAG_PAD
    TAG_OFFSETS -.contains.-> TCS_0
    TAG_OFFSETS -.contains.-> TCS_NAME
    TAG_OFFSETS -.contains.-> TCS_UNK
```

**TagOrCategory Row: Extended database row with tag/category strings**

The TagOrCategory row at [src/pdb/ext.rs:60-94]() uses:
```rust
offsets: OffsetArrayContainer<TagOrCategoryStrings, 3>
```

With construction arguments:
```rust
#[brw(args(0x1C, subtype.get_offset_size(), ()), pad_after = 11)]
```

Sources: [src/pdb/ext.rs:60-94](), [src/pdb/ext.rs:42-58]()

## Implementation Details

### Type Parameters and Constraints

The `OffsetArrayContainer<T, N>` has specific requirements for the inner type `T`:

```mermaid
graph TB
    subgraph "Inner Type Requirements"
        T["Type T must implement:"]
        BINREAD["BinRead with<br/>Args = (i64, &OffsetArray&lt;N&gt;, IA)"]
        BINWRITE["BinWrite with<br/>Args = (i64, &OffsetArray&lt;N&gt;, IA)"]
    end
    
    T --> BINREAD
    T --> BINWRITE
    
    subgraph "Args Tuple Components"
        BASE["i64: base offset position"]
        OFFSETS["&OffsetArray&lt;N&gt;:<br/>reference to offset array"]
        INNER_ARGS["IA: additional args<br/>for inner fields"]
    end
    
    BINREAD --> BASE
    BINREAD --> OFFSETS
    BINREAD --> INNER_ARGS
```

**Type Constraints: Requirements for inner type T**

The inner type must use the provided base offset and offset array to read/write its fields. For example, `TrackStrings` uses:

```rust
#[br(parse_with = offsets.read_offset(index))]
#[bw(write_with = offsets.write_offset(index))]
field_name: DeviceSQLString
```

Sources: [src/pdb/offset_array.rs:142-165](), [src/pdb/offset_array.rs:167-192]()

### Helper Methods

The `OffsetArray` provides two key methods for field access:

| Method | Purpose | Signature |
|--------|---------|-----------|
| `read_offset(index)` | Returns a parser function for reading a field at the given offset index | `fn(&mut R, Endian, (i64, T::Args)) -> BinResult<T>` |
| `write_offset(index)` | Returns a writer function for writing a field at the given offset index | `fn(&T, &mut W, Endian, (i64, T::Args)) -> BinResult<()>` |

Both methods:
1. Calculate the absolute position: `base + offset[index]`
2. Seek to that position
3. Read or write the field using the provided args

Sources: [src/pdb/offset_array.rs:244-258](), [src/pdb/offset_array.rs:260-274]()

### Deref Implementation

The `OffsetArrayContainer` implements `Deref` to provide direct access to the inner type:

```rust
impl<T, const N: usize> std::ops::Deref for OffsetArrayContainer<T, N> {
    type Target = T;
    fn deref(&self) -> &Self::Target {
        &(self.inner)
    }
}
```

This allows accessing inner fields directly:
```rust
let track: Track = ...;
let title: &DeviceSQLString = &track.offsets.title;  // Direct access via Deref
```

Sources: [src/pdb/offset_array.rs:102-107]()

## Test Coverage

The implementation includes comprehensive tests covering various scenarios:

| Test Case | Description | File |
|-----------|-------------|------|
| `empty()` | Empty offset array with no data | [src/pdb/offset_array.rs:325-353]() |
| `near_u8()` | Single u8 offset with small data | [src/pdb/offset_array.rs:355-366]() |
| `buffer()` | Multi-byte data with u8 offset | [src/pdb/offset_array.rs:368-379]() |
| `near_remote()` | u8 offset with padding before data | [src/pdb/offset_array.rs:381-392]() |
| `far_remote()` | u16 offset for distant data | [src/pdb/offset_array.rs:394-405]() |
| `near_offset()` | Using offset adjustment parameter | [src/pdb/offset_array.rs:407-419]() |
| `multiple()` | Multiple fields with different offsets | [src/pdb/offset_array.rs:442-456]() |
| `switched_ordering()` | Fields written in non-sequential order | [src/pdb/offset_array.rs:458-472]() |

Real-world integration tests use actual PDB file data:
- `track_row()` test at [src/pdb/test.rs:183-271]()
- `artist_row()` test at [src/pdb/test.rs:274-294]()
- `album_row()` test at [src/pdb/test.rs:297-346]()

Sources: [src/pdb/offset_array.rs:289-473](), [src/pdb/test.rs:183-346]()

## Common Patterns

### Pattern 1: TrailingName

Simple rows (Artist, Album) use a 2-element offset array where only the second offset is used:

```rust
pub struct TrailingName {
    #[brw(args(base, args))]
    #[br(parse_with = offsets.read_offset(1))]  // Note: index 1, not 0
    #[bw(write_with = offsets.write_offset(1))]
    name: DeviceSQLString,
}
```

The first offset (index 0) is typically set to 3 and appears to be reserved or unused.

Sources: [src/pdb/mod.rs:622-633]()

### Pattern 2: Multiple Fields

Complex rows (Track) use all offset indices:

```rust
pub struct TrackStrings {
    #[br(parse_with = offsets.read_offset(2))]   // Skip 0 and 1
    isrc: DeviceSQLString,
    #[br(parse_with = offsets.read_offset(3))]
    unknown_string1: DeviceSQLString,
    // ... continues through offset index 22
}
```

The first two offsets (indices 0 and 1) have special purposes and contain smaller values.

Sources: [src/pdb/mod.rs:851-962]()

### Pattern 3: Subtype-Driven Construction

All rows with offset arrays follow this pattern:

```rust
pub struct RowType {
    subtype: Subtype,
    // ... fixed fields ...
    #[brw(args(FIXED_SIZE, subtype.get_offset_size(), ()))]
    offsets: OffsetArrayContainer<InnerType, N>,
}
```

The `subtype.get_offset_size()` dynamically selects u8 vs u16 offsets based on the subtype's bit flags.

Sources: [src/pdb/mod.rs:553-566](), [src/pdb/mod.rs:1027-1028]()

---

# Page: ANLZ Analysis Format

# ANLZ Analysis Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/anlz.rs](src/anlz.rs)
- [src/util.rs](src/util.rs)
- [tests/tests_anlz.rs.in](tests/tests_anlz.rs.in)

</details>



## Purpose and Scope

This document describes the ANLZ file format used by Pioneer Rekordbox for storing track analysis data. ANLZ files contain beatgrids, cue points, waveforms, and song structure information that supplements the database information stored in PDB files (see [PDB Database Format](#4)). For information about the encryption system used in ANLZ files, see [ANLZ Encryption](#5.3). For a complete reference of all section types, see [ANLZ Section Types](#5.2).

**Sources:** [src/anlz.rs:9-25]()

## File Structure Overview

ANLZ files are binary files found in the `PIONEER/USBANLZ` directory on USB device exports, or in `%APPDATA%\Pioneer\rekordbox\share\PIONEER\USBANLZ` for local Rekordbox databases. They use one of three file extensions:

| Extension | Description |
|-----------|-------------|
| `.DAT` | Original analysis format with basic sections |
| `.EXT` | Extended format with additional sections (colored waveforms, detailed waveforms, song structure) |
| `.2EX` | Alternative extended format variant |

The evolution of Pioneer hardware introduced new section types that older devices could not handle due to memory limitations. To maintain backward compatibility, new sections were added only to separate files with the `.EXT` extension, while the original `.DAT` files remained compatible with older hardware.

**Sources:** [src/anlz.rs:10-25]()

### Section-Based Architecture

ANLZ files consist of a file header followed by a sequence of sections. Each section is self-contained with its own header and content. The top-level structure is represented by the `ANLZ` struct:

```mermaid
graph TD
    ANLZ["ANLZ Struct<br/>(File Root)"]
    ANLZ --> FileHeader["Header<br/>(ContentKind::File)"]
    ANLZ --> HeaderData["header_data: Vec&lt;u8&gt;<br/>(Additional header bytes)"]
    ANLZ --> Sections["sections: Vec&lt;Section&gt;<br/>(Content sections)"]
    
    Sections --> Section1["Section"]
    Sections --> Section2["Section"]
    Sections --> SectionN["Section..."]
    
    Section1 --> SH1["header: Header"]
    Section1 --> SC1["content: Content"]
    
    SH1 --> Kind["kind: ContentKind"]
    SH1 --> Size["size: u32<br/>(Header length)"]
    SH1 --> TotalSize["total_size: u32<br/>(Header + content)"]
```

**Sources:** [src/anlz.rs:104-124](), [src/anlz.rs:932-959]()

## Core Data Structures

### Header Structure

Every section in an ANLZ file begins with a `Header` that identifies the section type and size:

```mermaid
classDiagram
    class Header {
        +ContentKind kind
        +u32 size
        +u32 total_size
        +remaining_size() u32
        +content_size() u32
    }
    
    class ContentKind {
        <<enumeration>>
        File
        BeatGrid
        CueList
        ExtendedCueList
        Cue
        ExtendedCue
        Path
        VBR
        WaveformPreview
        TinyWaveformPreview
        WaveformDetail
        WaveformColorPreview
        WaveformColorDetail
        SongStructure
        Unknown
    }
    
    Header --> ContentKind
```

The `Header` struct provides two helper methods:
- `remaining_size()`: Returns `size - 12` (header fields minus the 12 bytes for `kind`, `size`, and `total_size`)
- `content_size()`: Returns `total_size - size` (actual content bytes after the header)

**Sources:** [src/anlz.rs:104-124](), [src/anlz.rs:38-101]()

### Content Enum

The `Content` enum represents the actual data within each section type. It uses a discriminated union pattern where the variant is determined by the `Header::kind` field:

```mermaid
graph TB
    Content["Content Enum"]
    
    Content --> BeatGrid["BeatGrid<br/>(beats: Vec&lt;Beat&gt;)"]
    Content --> CueList["CueList<br/>(cues: Vec&lt;Cue&gt;)"]
    Content --> ExtCueList["ExtendedCueList<br/>(cues: Vec&lt;ExtendedCue&gt;)"]
    Content --> Path["Path<br/>(path: NullWideString)"]
    Content --> VBR["VBR<br/>(seek data)"]
    Content --> WavePreview["WaveformPreview<br/>(data: Vec&lt;Column&gt;)"]
    Content --> TinyWave["TinyWaveformPreview<br/>(data: Vec&lt;Column&gt;)"]
    Content --> WaveDetail["WaveformDetail<br/>(data: Vec&lt;Column&gt;)"]
    Content --> ColorPreview["WaveformColorPreview<br/>(data: Vec&lt;Column&gt;)"]
    Content --> ColorDetail["WaveformColorDetail<br/>(data: Vec&lt;Column&gt;)"]
    Content --> SongStruct["SongStructure<br/>(data: SongStructureData)"]
    Content --> Unknown["Unknown<br/>(raw bytes)"]
    
    style SongStruct fill:#f9f9f9
```

Note: `SongStructure` is highlighted because it may contain encrypted data in Rekordbox 6+.

**Sources:** [src/anlz.rs:545-599]()

## Section Type Details

### BeatGrid Section

The `BeatGrid` section contains all detected beats in the track. Each `Beat` includes timing, tempo, and position within the bar:

| Field | Type | Description |
|-------|------|-------------|
| `beat_number` | `u16` | Position within the bar (1-4) |
| `tempo` | `u16` | Tempo in centi-BPM (1/100 BPM) |
| `time` | `u32` | Time in milliseconds at normal playback speed |

**Sources:** [src/anlz.rs:127-137](), [src/anlz.rs:602-618]()

### Cue Point Sections

ANLZ files support two cue list formats:

#### CueList (Original Format)

The `CueList` struct contains either memory cues or hot cues, specified by the `list_type` field:

```mermaid
graph LR
    CueList["CueList"]
    CueList --> ListType["list_type: CueListType<br/>(MemoryCues=0, HotCues=1)"]
    CueList --> Cues["cues: Vec&lt;Cue&gt;"]
    
    Cues --> Cue1["Cue"]
    Cues --> Cue2["Cue"]
    
    Cue1 --> Header1["header: Header"]
    Cue1 --> HotCue1["hot_cue: u32<br/>(0=memory, 1-N=hot cue A-N)"]
    Cue1 --> Time1["time: u32<br/>(milliseconds)"]
    Cue1 --> LoopTime1["loop_time: u32"]
    Cue1 --> CueType1["cue_type: CueType<br/>(Point=1, Loop=2)"]
```

**Sources:** [src/anlz.rs:140-148](), [src/anlz.rs:151-159](), [src/anlz.rs:162-225](), [src/anlz.rs:621-637]()

#### ExtendedCueList (Nexus 2+)

The `ExtendedCueList` format was introduced with the Nexus 2 series and adds support for colors, comments, and quantized loop information:

| Field | Type | Description |
|-------|------|-------------|
| `hot_cue` | `u32` | Hot cue number (0 = memory cue) |
| `cue_type` | `CueType` | Point (1) or Loop (2) |
| `time` | `u32` | Cue time in milliseconds |
| `loop_time` | `u32` | Loop end time in milliseconds |
| `color` | `ColorIndex` | Color for memory cues |
| `loop_numerator` | `u16` | Quantized loop size numerator |
| `loop_denominator` | `u16` | Quantized loop size denominator |
| `comment` | `NullWideString` | UTF-16BE encoded comment |
| `hot_cue_color_index` | `u8` | Rekordbox hot cue color index (0x00-0x3E) |
| `hot_cue_color_rgb` | `(u8, u8, u8)` | RGB color for LED illumination |

**Sources:** [src/anlz.rs:228-358](), [src/anlz.rs:644-658]()

### Waveform Sections

ANLZ files can contain multiple waveform representations with varying detail levels and color information:

```mermaid
graph TB
    Waveforms["Waveform Sections"]
    
    Waveforms --> MonoPreview["WaveformPreview<br/>.DAT files<br/>Fixed-width monochrome"]
    Waveforms --> TinyPreview["TinyWaveformPreview<br/>.DAT files<br/>Smaller fixed-width for CDJ-900"]
    Waveforms --> MonoDetail["WaveformDetail<br/>.EXT files<br/>Variable-width monochrome"]
    Waveforms --> ColorPreview["WaveformColorPreview<br/>.EXT files<br/>Fixed-width colored"]
    Waveforms --> ColorDetail["WaveformColorDetail<br/>.EXT files<br/>Variable-width colored"]
    
    MonoPreview --> MonoCol["WaveformPreviewColumn<br/>5-bit height<br/>3-bit whiteness"]
    TinyPreview --> TinyCol["TinyWaveformPreviewColumn<br/>4-bit height"]
    MonoDetail --> MonoDetailCol["WaveformPreviewColumn<br/>150 entries per second"]
    ColorPreview --> ColorCol["WaveformColorPreviewColumn<br/>6 bytes: frequency energy data"]
    ColorDetail --> ColorDetailCol["WaveformColorDetailColumn<br/>3-bit RGB + 5-bit height"]
```

Detail waveforms contain 150 entries per second of audio (75 frames per second × 2 half-frames per frame).

**Sources:** [src/anlz.rs:367-376](), [src/anlz.rs:385-394](), [src/anlz.rs:400-416](), [src/anlz.rs:425-441](), [src/anlz.rs:689-799]()

### SongStructure Section

The `SongStructure` section describes the musical structure of a track (Intro, Verse, Chorus, Outro, etc.) and is used for Lightning mode. This section may be encrypted in Rekordbox 6+ files:

```mermaid
graph TD
    SongStructure["SongStructure Section"]
    SongStructure --> Header["header: Header"]
    SongStructure --> IsEncrypted["is_encrypted: bool<br/>(Virtual field)"]
    SongStructure --> Data["data: SongStructureData"]
    
    Data --> Mood["mood: Mood<br/>(High/Mid/Low)"]
    Data --> EndBeat["end_beat: u16"]
    Data --> Bank["bank: Bank<br/>(Cool/Natural/Hot/etc)"]
    Data --> Phrases["phrases: Vec&lt;Phrase&gt;"]
    
    Phrases --> Phrase1["Phrase"]
    Phrase1 --> Index["index: u16"]
    Phrase1 --> Beat["beat: u16"]
    Phrase1 --> Kind["kind: u16"]
    Phrase1 --> Flags["k1, k2, k3: u8<br/>(Variation flags)"]
    Phrase1 --> BeatInfo["beat2, beat3, beat4: u16"]
    Phrase1 --> Fill["fill: u8<br/>beat_fill: u16"]
```

The `Mood` enum determines how phrase types are labeled:
- `High`: "Intro", "Up 1-3", "Down", "Chorus 1-2", "Outro 1-2"
- `Mid`: "Intro", "Verse 1-6", "Chorus", "Bridge", "Outro"
- `Low`: "Intro", "Verse 1-2" (3 variants each), "Chorus", "Bridge", "Outro"

**Sources:** [src/anlz.rs:445-461](), [src/anlz.rs:464-486](), [src/anlz.rs:489-542](), [src/anlz.rs:804-855]()

## Encryption System

### Detection and Processing

The `SongStructureData` section uses XOR encryption in Rekordbox 6+ files. The encryption status is detected dynamically by attempting to decrypt the `mood` field:

```mermaid
sequenceDiagram
    participant Parser
    participant SongStructureData
    participant XorStream
    
    Parser->>SongStructureData: Read raw_mood bytes
    SongStructureData->>SongStructureData: check_if_encrypted(raw_mood, len_entries)
    Note over SongStructureData: Try XOR decryption with key
    SongStructureData->>SongStructureData: Verify if Mood is valid
    
    alt Is Encrypted
        SongStructureData->>XorStream: with_key(reader, key)
        XorStream->>SongStructureData: Decrypted data
    else Not Encrypted
        SongStructureData->>Parser: Read plain data
    end
```

### Key Generation

The encryption key is derived from a constant key data array modified by the number of phrase entries:

```
KEY_DATA = [0xCB, 0xE1, 0xEE, 0xFA, 0xE5, 0xEE, 0xAD, 0xEE, 0xE9, 
            0xD2, 0xE9, 0xEB, 0xE1, 0xE9, 0xF3, 0xE8, 0xE9, 0xF4, 0xE1]

actual_key[i] = (KEY_DATA[i] + len_entries) % 256
```

The `XorStream` type (from the `xor` module) wraps the reader/writer and performs XOR operations transparently during read/write operations.

**Sources:** [src/anlz.rs:819-828](), [src/anlz.rs:858-916]()

## Code Organization

The ANLZ module is implemented in a single file with the following structure:

```mermaid
graph TB
    subgraph "src/anlz.rs"
        Enums["Enumerations<br/>ContentKind, CueListType,<br/>CueType, Mood, Bank"]
        Bitfields["Bitfield Structs<br/>WaveformPreviewColumn,<br/>TinyWaveformPreviewColumn,<br/>WaveformColorDetailColumn"]
        Sections["Section Content Structs<br/>BeatGrid, CueList, Path,<br/>Waveforms, SongStructure"]
        Main["Main Structs<br/>Header, Content,<br/>Section, ANLZ"]
        Helpers["Helper Types<br/>Beat, Cue, ExtendedCue,<br/>Phrase, SongStructureData"]
        Encryption["Encryption Methods<br/>SongStructureData::get_key()<br/>check_if_encrypted()<br/>read_encrypted()<br/>write_encrypted()"]
        Parsing["Custom Parsing<br/>ANLZ::parse_sections()"]
    end
    
    subgraph "Dependencies"
        BinRW["binrw crate<br/>(Binary parsing)"]
        XOR["xor module<br/>(XorStream)"]
        Util["util module<br/>(ColorIndex)"]
        ModularBitfield["modular_bitfield<br/>(Bitfield macros)"]
    end
    
    Main --> Enums
    Main --> Sections
    Sections --> Helpers
    Sections --> Bitfields
    Sections --> Encryption
    Main --> Parsing
    
    Main -.uses.-> BinRW
    Sections -.uses.-> BinRW
    Encryption -.uses.-> XOR
    Helpers -.uses.-> Util
    Bitfields -.uses.-> ModularBitfield
```

### Key Implementation Patterns

1. **Declarative Binary Parsing**: All structs use `#[binrw]` attributes with `#[brw(big)]` for big-endian byte order
2. **Pre-assertions**: The `Content` enum uses `#[br(pre_assert(...))]` to match section types with their data structures
3. **Import Arguments**: Many structs use `#[br(import(...))]` to receive the `Header` for size validation
4. **Custom Methods**: The `SongStructureData` type implements custom `read_encrypted()` and `write_encrypted()` methods for conditional encryption
5. **Unknown Handling**: The `ContentKind::Unknown` and `Content::Unknown` variants allow parsing files with unrecognized section types

**Sources:** [src/anlz.rs:1-979]()

## Usage Example

Parsing an ANLZ file and iterating through its sections:

```rust
use rekordcrate::anlz::{ANLZ, Content};
use std::io::Cursor;

// Read ANLZ file
let data = std::fs::read("PIONEER/USBANLZ/1234.DAT")?;
let mut reader = Cursor::new(data);
let anlz = ANLZ::read(&mut reader)?;

// Iterate sections
for section in &anlz.sections {
    match &section.content {
        Content::BeatGrid(beatgrid) => {
            println!("Found {} beats", beatgrid.beats.len());
        }
        Content::ExtendedCueList(cues) => {
            for cue in &cues.cues {
                println!("Cue at {}ms", cue.time);
            }
        }
        Content::SongStructure(structure) => {
            println!("Song structure with {} phrases", structure.data.phrases.len());
        }
        _ => {}
    }
}
```

**Sources:** [tests/tests_anlz.rs.in:1-14]()

---

# Page: ANLZ Overview

# ANLZ Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/anlz.rs](src/anlz.rs)
- [src/util.rs](src/util.rs)
- [tests/tests_anlz.rs.in](tests/tests_anlz.rs.in)

</details>



## Purpose and Scope

This page introduces the ANLZ file format, which stores track analysis data for Pioneer Rekordbox exports. ANLZ files contain beatgrids, cue points, waveforms, and song structure information that complement the database information stored in PDB files (see [PDB Database Format](#4)).

For detailed documentation of individual section types (BeatGrid, CueList, Waveforms, etc.), see [ANLZ Section Types](#5.2). For information about the XOR encryption used in Rekordbox 6+ files, see [ANLZ Encryption](#5.3).

**Sources:** [src/anlz.rs:9-25]()

## What Are ANLZ Files?

ANLZ files are binary analysis files that store track-specific metadata generated by Rekordbox's audio analysis engine. These files are found in the `PIONEER/USBANLZ` directory on USB device exports, typically in nested subdirectories organized by track ID.

```
PIONEER/
├── rekordbox/
│   ├── export.pdb          # Database (see Section 4)
│   └── exportExt.pdb
└── USBANLZ/
    ├── 0001/
    │   ├── ANLZ0001.DAT    # Original analysis
    │   ├── ANLZ0001.EXT    # Extended analysis
    │   └── ANLZ0001.2EX    # Further extensions
    └── 0002/
        ├── ANLZ0002.DAT
        └── ...
```

ANLZ files are not exclusive to device exports. The same format is used for local Rekordbox databases, where files are stored at:
- **Windows:** `%APPDATA%\Pioneer\rekordbox\share\PIONEER\USBANLZ`
- **macOS:** `~/Library/Pioneer/rekordbox/share/PIONEER/USBANLZ`

**Key characteristics:**
- One set of ANLZ files per track
- Store analysis data not included in PDB files
- Required for proper track playback on CDJ/XDJ hardware
- Support both reading and writing via the `binrw` declarative parser

**Sources:** [src/anlz.rs:9-15]()

## File Extensions and Hardware Evolution

ANLZ files come in three extension variants, each supporting progressively more advanced features:

| Extension | Description | Introduced With | Key Features |
|-----------|-------------|-----------------|--------------|
| `.DAT` | Original analysis format | CDJ-2000 | Basic beatgrids, cue points, monochrome waveforms |
| `.EXT` | Extended analysis format | CDJ-2000 Nexus | High-resolution waveforms, colored waveforms, song structure |
| `.2EX` | Further extensions | Later hardware | Additional future extensions |

### Why Multiple Files?

Pioneer uses multiple files for **backward compatibility**. Older CDJ hardware has memory limitations and cannot process newer section types. By splitting extended features into separate files, Rekordbox ensures:

1. **Older players** read only `.DAT` files with compatible sections
2. **Newer players** read `.EXT` and `.2EX` files for enhanced features
3. **No compatibility breaks** when new section types are added

```mermaid
graph TB
    RB["Rekordbox Analysis"]
    RB --> DAT[".DAT File"]
    RB --> EXT[".EXT File"]
    
    DAT --> BASIC["Basic Sections:<br/>• BeatGrid (PQTZ)<br/>• CueList (PCOB)<br/>• WaveformPreview (PWAV)<br/>• TinyWaveformPreview (PWV2)"]
    
    EXT --> EXTENDED["Extended Sections:<br/>• WaveformDetail (PWV3)<br/>• WaveformColorPreview (PWV4)<br/>• WaveformColorDetail (PWV5)<br/>• SongStructure (PSSI)"]
    
    BASIC --> CDJ2000["CDJ-2000<br/>CDJ-900"]
    EXTENDED --> NEXUS["CDJ-2000 Nexus<br/>XDJ-1000<br/>CDJ-3000"]
    
    style DAT fill:#f9f9f9
    style EXT fill:#f9f9f9
    style BASIC fill:#e8e8e8
    style EXTENDED fill:#e8e8e8
```

**Sources:** [src/anlz.rs:19-25]()

## Section-Based File Structure

Every ANLZ file uses a **section-based architecture**. The file is a container section that holds multiple nested sections, where each section consists of:

1. **Header** - Type identifier, size information
2. **Content** - The actual data for that section type

### File Structure Hierarchy

```mermaid
graph TD
    FILE["ANLZ File<br/>(ContentKind::File)"]
    FILE --> HEADER["Header<br/>kind: ContentKind<br/>size: u32<br/>total_size: u32"]
    FILE --> HDATA["header_data: Vec&lt;u8&gt;"]
    FILE --> SECTIONS["sections: Vec&lt;Section&gt;"]
    
    SECTIONS --> S1["Section 1"]
    SECTIONS --> S2["Section 2"]
    SECTIONS --> SN["Section N"]
    
    S1 --> S1H["Header"]
    S1 --> S1C["Content"]
    
    S1H --> KIND1["kind: ContentKind::BeatGrid"]
    S1H --> SIZE1["size: u32"]
    S1H --> TOTAL1["total_size: u32"]
    
    S1C --> BEATGRID["BeatGrid<br/>beats: Vec&lt;Beat&gt;"]
    
    style FILE fill:#f9f9f9
    style SECTIONS fill:#e8e8e8
    style S1 fill:#f9f9f9
    style S1C fill:#e8e8e8
```

**Sources:** [src/anlz.rs:17-25](), [src/anlz.rs:103-124](), [src/anlz.rs:942-978]()

### Section Header Format

Every section begins with a 12-byte header:

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0x00 | 4 | `kind` | Four-byte magic identifier (e.g., `PMAI`, `PQTZ`, `PCOB`) |
| 0x04 | 4 | `size` | Header size in bytes (includes these 12 bytes) |
| 0x08 | 4 | `total_size` | Total section size including header and content |

The `Header` struct provides helper methods:
- `remaining_size()` - Returns `size - 12` (extra header data after the standard 12 bytes)
- `content_size()` - Returns `total_size - size` (size of the content portion)

**Sources:** [src/anlz.rs:103-124]()

## Content Types

The `ContentKind` enum defines all supported section types:

```mermaid
graph LR
    CK["ContentKind"]
    
    CK --> FILE["File (PMAI)<br/>Container for all sections"]
    CK --> BEAT["BeatGrid (PQTZ)<br/>Tempo and beat positions"]
    CK --> CUE["CueList (PCOB)<br/>Memory/hot cues"]
    CK --> ECUE["ExtendedCueList (PCO2)<br/>Nexus 2+ cues with colors"]
    CK --> PATH["Path (PPTH)<br/>Audio file path"]
    CK --> VBR["VBR (PVBR)<br/>Variable bitrate seek info"]
    CK --> WAVE["Waveforms<br/>PWAV, PWV2, PWV3, PWV4, PWV5"]
    CK --> SONG["SongStructure (PSSI)<br/>Phrase analysis"]
    CK --> UNK["Unknown<br/>Forward compatibility"]
    
    style FILE fill:#f9f9f9
    style BEAT fill:#e8e8e8
    style CUE fill:#e8e8e8
    style ECUE fill:#e8e8e8
    style WAVE fill:#e8e8e8
    style SONG fill:#e8e8e8
```

The `Unknown` variant enables forward compatibility - files with unrecognized section types can still be parsed, and known sections later in the file remain accessible.

**Sources:** [src/anlz.rs:37-101](), [src/anlz.rs:96-100]()

## Code Structure Overview

### Core Types

The ANLZ module is organized around these primary types:

```mermaid
graph TB
    subgraph "Top-Level File"
        ANLZ["ANLZ<br/>src/anlz.rs:942-978"]
    end
    
    subgraph "Section Container"
        SECTION["Section<br/>src/anlz.rs:932-940"]
        SECTION --> SHEADER["header: Header"]
        SECTION --> SCONTENT["content: Content"]
    end
    
    subgraph "Section Metadata"
        HEADER["Header<br/>src/anlz.rs:103-124"]
        HEADER --> KIND["kind: ContentKind"]
        HEADER --> SIZE["size: u32"]
        HEADER --> TSIZE["total_size: u32"]
    end
    
    subgraph "Section Type"
        CONTENTKIND["ContentKind<br/>src/anlz.rs:37-101"]
        CONTENTKIND --> CKFILE["File"]
        CONTENTKIND --> CKBEAT["BeatGrid"]
        CONTENTKIND --> CKCUE["CueList"]
        CONTENTKIND --> CKEXT["ExtendedCueList"]
        CONTENTKIND --> CKWAVE["Waveform types"]
        CONTENTKIND --> CKSONG["SongStructure"]
        CONTENTKIND --> CKOTHER["Path, VBR, Unknown..."]
    end
    
    subgraph "Section Data"
        CONTENT["Content<br/>src/anlz.rs:544-599"]
        CONTENT --> CBEAT["BeatGrid"]
        CONTENT --> CCUE["CueList"]
        CONTENT --> CEXT["ExtendedCueList"]
        CONTENT --> CWAVE["WaveformPreview"]
        CONTENT --> CSONG["SongStructure"]
        CONTENT --> COTHER["Path, VBR, Unknown..."]
    end
    
    ANLZ --> SECTION
    SECTION --> HEADER
    HEADER --> CONTENTKIND
    SECTION --> CONTENT
    
    style ANLZ fill:#f9f9f9
    style SECTION fill:#e8e8e8
    style HEADER fill:#f9f9f9
    style CONTENTKIND fill:#e8e8e8
    style CONTENT fill:#f9f9f9
```

**Sources:** [src/anlz.rs:37-101](), [src/anlz.rs:103-124](), [src/anlz.rs:544-599](), [src/anlz.rs:932-940](), [src/anlz.rs:942-978]()

### Parsing Flow

ANLZ files are parsed using the `binrw` crate's declarative parsing approach:

```mermaid
graph TD
    START["File Reader"]
    START --> PARSE_ANLZ["ANLZ::read()<br/>src/anlz.rs:942-978"]
    
    PARSE_ANLZ --> ANLZ_HEADER["Parse ANLZ header<br/>ContentKind::File"]
    ANLZ_HEADER --> HEADER_DATA["Read header_data<br/>Vec&lt;u8&gt;"]
    HEADER_DATA --> PARSE_SECTIONS["parse_sections()<br/>src/anlz.rs:962-977"]
    
    PARSE_SECTIONS --> LOOP["Loop until<br/>content_size reached"]
    
    LOOP --> SECTION_READ["Section::read()<br/>src/anlz.rs:932-940"]
    
    SECTION_READ --> SEC_HEADER["Parse Header<br/>kind, size, total_size"]
    SEC_HEADER --> SEC_CONTENT["Parse Content<br/>Based on ContentKind"]
    
    SEC_CONTENT --> BEATGRID["BeatGrid::read()<br/>src/anlz.rs:601-618"]
    SEC_CONTENT --> CUELIST["CueList::read()<br/>src/anlz.rs:620-637"]
    SEC_CONTENT --> WAVEFORM["WaveformPreview::read()<br/>src/anlz.rs:688-703"]
    SEC_CONTENT --> SONGSTRUCT["SongStructure::read()<br/>src/anlz.rs:804-828"]
    SEC_CONTENT --> OTHER["Other section types..."]
    
    BEATGRID --> COLLECT["Add to sections Vec"]
    CUELIST --> COLLECT
    WAVEFORM --> COLLECT
    SONGSTRUCT --> COLLECT
    OTHER --> COLLECT
    
    COLLECT --> LOOP
    
    LOOP --> DONE["Return ANLZ"]
    
    style PARSE_ANLZ fill:#f9f9f9
    style PARSE_SECTIONS fill:#e8e8e8
    style SECTION_READ fill:#f9f9f9
    style SEC_CONTENT fill:#e8e8e8
```

The parsing process:
1. Reads the file-level `ANLZ` header (magic `PMAI`)
2. Calls custom `parse_sections()` to iterate through content
3. For each section, parses `Header` then dispatches to appropriate `Content` variant
4. Continues until `content_size` bytes have been consumed
5. Returns fully populated `ANLZ` struct with all sections

**Sources:** [src/anlz.rs:942-978](), [src/anlz.rs:962-977](), [src/anlz.rs:932-940]()

### Writing and Roundtrip Testing

The ANLZ module supports full serialization via `binrw::BinWrite`. Test templates verify roundtrip consistency:

```rust
// From tests/tests_anlz.rs.in
let anlz = ANLZ::read(&mut reader)?;
let mut writer = Cursor::new(&mut new_data);
anlz.write(&mut writer)?;
assert_eq!(data, new_data);  // Verify byte-for-byte match
```

This ensures that parsing and serialization are **perfectly invertible** - any ANLZ file can be read, modified in memory, and written back without corruption.

**Sources:** [tests/tests_anlz.rs.in:1-14]()

## Integration with Other Modules

The ANLZ module depends on several other rekordcrate components:

| Module | Usage | File Reference |
|--------|-------|----------------|
| `util` | `ColorIndex` enum for cue colors | [src/anlz.rs:29]() |
| `xor` | `XorStream` for decrypting SongStructure sections in RB6+ | [src/anlz.rs:29]() |
| `binrw` | Declarative binary parsing/writing | [src/anlz.rs:30-34]() |
| `modular_bitfield` | Bitfield types for waveform columns | [src/anlz.rs:35]() |

The `xor` module is particularly important for Rekordbox 6+ files, where `SongStructure` sections are encrypted. See [ANLZ Encryption](#5.3) for details.

**Sources:** [src/anlz.rs:29-35]()

## Usage Example

Basic usage for reading an ANLZ file:

```rust
use rekordcrate::anlz::ANLZ;
use std::fs::File;
use std::io::Cursor;

// Read ANLZ file
let data = std::fs::read("PIONEER/USBANLZ/0001/ANLZ0001.DAT")?;
let mut reader = Cursor::new(data);
let anlz = ANLZ::read(&mut reader)?;

// Access file header
println!("Content kind: {:?}", anlz.header.kind);
println!("Number of sections: {}", anlz.sections.len());

// Iterate through sections
for section in &anlz.sections {
    match &section.content {
        Content::BeatGrid(bg) => {
            println!("Found beatgrid with {} beats", bg.beats.len());
        }
        Content::CueList(cl) => {
            println!("Found cue list with {} cues", cl.cues.len());
        }
        Content::WaveformPreview(wp) => {
            println!("Found waveform preview with {} columns", wp.data.len());
        }
        _ => {}
    }
}
```

For detailed examples of working with specific section types, see [ANLZ Section Types](#5.2).

**Sources:** [src/anlz.rs:942-978]()

## References

- **Deep Symmetry Analysis:** The primary reference for ANLZ format details is the [djl-analysis documentation](https://djl-analysis.deepsymmetry.org/rekordbox-export-analysis/anlz.html) by James Elliott
- **Reverse Engineering Discussion:** [Stack Exchange question](https://reverseengineering.stackexchange.com/questions/4311/help-reversing-a-edb-database-file-for-pioneers-rekordbox-software) that helped document the format

**Sources:** [src/anlz.rs:24-25]()

---

# Page: ANLZ Section Types

# ANLZ Section Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/anlz.rs](src/anlz.rs)
- [src/util.rs](src/util.rs)
- [tests/tests_anlz.rs.in](tests/tests_anlz.rs.in)

</details>



## Purpose and Scope

This page documents all section types that can appear within ANLZ files (`.DAT`, `.EXT`, `.2EX`). Each section contains a specific type of analysis data such as beatgrids, cue points, waveforms, or song structure information. For an overview of ANLZ file structure and extensions, see [ANLZ Overview](#5.1). For information about SongStructure encryption in Rekordbox 6+, see [ANLZ Encryption](#5.3).

Sources: [src/anlz.rs:9-26]()

## Section Type Architecture

ANLZ files use a tag-based section system where each section is identified by a 4-byte magic value and contains typed data. The `ContentKind` enum defines all known section types, while the `Content` enum holds the parsed data for each type.

```mermaid
graph TB
    subgraph "Section Structure"
        SECTION["Section"]
        HEADER["Header<br/>(kind, size, total_size)"]
        CONTENT["Content enum"]
        
        SECTION --> HEADER
        SECTION --> CONTENT
    end
    
    subgraph "ContentKind Variants"
        FILE["File (PMAI)"]
        BEATGRID["BeatGrid (PQTZ)"]
        CUELIST["CueList (PCOB)"]
        EXTCUELIST["ExtendedCueList (PCO2)"]
        CUE["Cue (PCPT)"]
        EXTCUE["ExtendedCue (PCP2)"]
        PATH["Path (PPTH)"]
        VBR["VBR (PVBR)"]
        WAVPREV["WaveformPreview (PWAV)"]
        TINYWAVPREV["TinyWaveformPreview (PWV2)"]
        WAVDETAIL["WaveformDetail (PWV3)"]
        WAVCOLORPREV["WaveformColorPreview (PWV4)"]
        WAVCOLORDETAIL["WaveformColorDetail (PWV5)"]
        SONGSTRUCT["SongStructure (PSSI)"]
        UNKNOWN["Unknown"]
    end
    
    subgraph "Content Data Structs"
        BEATGRID_DATA["BeatGrid<br/>{beats: Vec&lt;Beat&gt;}"]
        CUELIST_DATA["CueList<br/>{list_type, cues}"]
        EXTCUELIST_DATA["ExtendedCueList<br/>{list_type, cues}"]
        PATH_DATA["Path<br/>{path: NullWideString}"]
        VBR_DATA["VBR<br/>{unknown data}"]
        WAVPREV_DATA["WaveformPreview<br/>{data: Vec&lt;Column&gt;}"]
        SONGSTRUCT_DATA["SongStructure<br/>{data: SongStructureData}"]
    end
    
    HEADER -->|"kind field"| FILE
    HEADER -->|"kind field"| BEATGRID
    HEADER -->|"kind field"| CUELIST
    
    CONTENT -->|"BeatGrid variant"| BEATGRID_DATA
    CONTENT -->|"CueList variant"| CUELIST_DATA
    CONTENT -->|"ExtendedCueList variant"| EXTCUELIST_DATA
    CONTENT -->|"Path variant"| PATH_DATA
    CONTENT -->|"SongStructure variant"| SONGSTRUCT_DATA
```

Sources: [src/anlz.rs:37-101](), [src/anlz.rs:103-124](), [src/anlz.rs:545-599](), [src/anlz.rs:932-940]()

## Section Type Reference

### Overview Table

| Magic Bytes | ContentKind Enum | Content Struct | File Extension | Purpose |
|-------------|------------------|----------------|----------------|---------|
| `PMAI` | `File` | N/A | All | Container section for entire file |
| `PQTZ` | `BeatGrid` | `BeatGrid` | All | Beat grid with tempo information |
| `PCOB` | `CueList` | `CueList` | All | Memory or hot cues (original format) |
| `PCO2` | `ExtendedCueList` | `ExtendedCueList` | All | Memory or hot cues (extended format) |
| `PCPT` | `Cue` | N/A | All | Individual cue entry (child of CueList) |
| `PCP2` | `ExtendedCue` | N/A | All | Individual cue entry (child of ExtendedCueList) |
| `PPTH` | `Path` | `Path` | All | Audio file path |
| `PVBR` | `VBR` | `VBR` | All | Variable bitrate seek information |
| `PWAV` | `WaveformPreview` | `WaveformPreview` | `.DAT` | Fixed-width monochrome waveform |
| `PWV2` | `TinyWaveformPreview` | `TinyWaveformPreview` | `.DAT` | Smaller monochrome waveform (CDJ-900) |
| `PWV3` | `WaveformDetail` | `WaveformDetail` | `.EXT`, `.2EX` | Variable-width monochrome waveform |
| `PWV4` | `WaveformColorPreview` | `WaveformColorPreview` | `.EXT`, `.2EX` | Fixed-width colored waveform |
| `PWV5` | `WaveformColorDetail` | `WaveformColorDetail` | `.EXT`, `.2EX` | Variable-width colored waveform |
| `PSSI` | `SongStructure` | `SongStructure` | `.EXT`, `.2EX` | Song structure phrases (may be encrypted) |
| Unknown | `Unknown([u8; 4])` | `Unknown` | All | Unrecognized section type |

Sources: [src/anlz.rs:37-101](), [src/anlz.rs:545-599]()

## BeatGrid Section

The `BeatGrid` section (magic: `PQTZ`) contains all detected beats in the track with tempo information. Each beat entry includes the beat number within the bar, tempo in centi-BPM, and timing in milliseconds.

### Structure

```mermaid
graph LR
    BEATGRID["BeatGrid"]
    UNKNOWN1["unknown1: u32"]
    UNKNOWN2["unknown2: u32<br/>(always 0x00800000)"]
    BEATS["beats: Vec&lt;Beat&gt;"]
    
    BEATGRID --> UNKNOWN1
    BEATGRID --> UNKNOWN2
    BEATGRID --> BEATS
    
    BEAT["Beat"]
    BEATNUM["beat_number: u16<br/>(1-4)"]
    TEMPO["tempo: u16<br/>(centi-BPM)"]
    TIME["time: u32<br/>(milliseconds)"]
    
    BEATS --> BEAT
    BEAT --> BEATNUM
    BEAT --> TEMPO
    BEAT --> TIME
```

### Beat Structure

The `Beat` struct represents a single beat in the grid:

| Field | Type | Description |
|-------|------|-------------|
| `beat_number` | `u16` | Beat number within the bar (1-4) |
| `tempo` | `u16` | Current tempo in centi-BPM (1/100 BPM, e.g., 12000 = 120.00 BPM) |
| `time` | `u32` | Time in milliseconds when this beat occurs at normal playback speed |

Sources: [src/anlz.rs:126-137](), [src/anlz.rs:601-618]()

## Cue List Sections

ANLZ files support two formats for cue lists: the original `CueList` (magic: `PCOB`) and the extended `ExtendedCueList` (magic: `PCO2`) introduced with Nexus 2 players.

### CueList vs ExtendedCueList

```mermaid
graph TB
    subgraph "CueList (PCOB) - Original Format"
        CL["CueList"]
        CL_TYPE["list_type: CueListType<br/>(MemoryCues=0, HotCues=1)"]
        CL_CUES["cues: Vec&lt;Cue&gt;"]
        
        CL --> CL_TYPE
        CL --> CL_CUES
        
        CUE["Cue"]
        CUE_HOT["hot_cue: u32"]
        CUE_TYPE["cue_type: CueType"]
        CUE_TIME["time: u32"]
        CUE_LOOP["loop_time: u32"]
        
        CL_CUES --> CUE
        CUE --> CUE_HOT
        CUE --> CUE_TYPE
        CUE --> CUE_TIME
        CUE --> CUE_LOOP
    end
    
    subgraph "ExtendedCueList (PCO2) - Nexus 2+"
        ECL["ExtendedCueList"]
        ECL_TYPE["list_type: CueListType"]
        ECL_CUES["cues: Vec&lt;ExtendedCue&gt;"]
        
        ECL --> ECL_TYPE
        ECL --> ECL_CUES
        
        ECUE["ExtendedCue"]
        ECUE_HOT["hot_cue: u32"]
        ECUE_TYPE["cue_type: CueType"]
        ECUE_TIME["time: u32"]
        ECUE_LOOP["loop_time: u32"]
        ECUE_COLOR["color: ColorIndex"]
        ECUE_COMMENT["comment: NullWideString"]
        ECUE_HOTCOLOR["hot_cue_color_index: u8"]
        ECUE_RGB["hot_cue_color_rgb: (u8,u8,u8)"]
        ECUE_LOOPNUM["loop_numerator: u16"]
        ECUE_LOOPDEN["loop_denominator: u16"]
        
        ECL_CUES --> ECUE
        ECUE --> ECUE_HOT
        ECUE --> ECUE_TYPE
        ECUE --> ECUE_TIME
        ECUE --> ECUE_LOOP
        ECUE --> ECUE_COLOR
        ECUE --> ECUE_COMMENT
        ECUE --> ECUE_HOTCOLOR
        ECUE --> ECUE_RGB
        ECUE --> ECUE_LOOPNUM
        ECUE --> ECUE_LOOPDEN
    end
```

### CueListType Enum

Both cue list formats specify whether they contain memory cues or hot cues:

| Value | CueListType | Description |
|-------|-------------|-------------|
| `0` | `MemoryCues` | Memory cues or loops |
| `1` | `HotCues` | Hot cues or loops |

### CueType Enum

| Value | CueType | Description |
|-------|---------|-------------|
| `1` | `Point` | Cue is a single point |
| `2` | `Loop` | Cue is a loop |

### Cue Structure (Original)

The `Cue` struct has these key fields:

| Field | Type | Description |
|-------|------|-------------|
| `hot_cue` | `u32` | Hot cue number (0 = not a hot cue, 1 = A, 2 = B, etc.) |
| `status` | `u32` | Loop status (4 if active loop, 0 otherwise) |
| `order_first` | `u16` | Used for sorting cues (0xFFFF for first cue) |
| `order_last` | `u16` | Used for sorting cues (0xFFFF for last cue) |
| `cue_type` | `CueType` | Point or loop |
| `time` | `u32` | Time in milliseconds when cue occurs |
| `loop_time` | `u32` | Time in milliseconds when loop jumps back to `time` |

### ExtendedCue Structure (Nexus 2+)

The `ExtendedCue` struct adds these additional fields:

| Field | Type | Description |
|-------|------|-------------|
| `color` | `ColorIndex` | Color for memory cues (see [util module](#9.1)) |
| `comment` | `NullWideString` | UTF-16BE encoded comment |
| `loop_numerator` | `u16` | Loop size numerator for quantized loops |
| `loop_denominator` | `u16` | Loop size denominator for quantized loops |
| `hot_cue_color_index` | `u8` | Rekordbox hot cue color palette index (0x00-0x3E) |
| `hot_cue_color_rgb` | `(u8, u8, u8)` | RGB color for player LED illumination |

The `hot_cue_color_index` maps to 63 predefined colors in Rekordbox's palette (0x01-0x3E), with 0x00 indicating no color.

Sources: [src/anlz.rs:139-148](), [src/anlz.rs:150-159](), [src/anlz.rs:161-225](), [src/anlz.rs:227-358](), [src/anlz.rs:620-658]()

## Waveform Sections

ANLZ files contain multiple waveform representations optimized for different hardware capabilities and display contexts. The original `.DAT` files contain fixed-width monochrome waveforms, while `.EXT` and `.2EX` files add variable-width and colored variants.

### Waveform Types Overview

```mermaid
graph TB
    subgraph ".DAT Files - Monochrome"
        WPREV["WaveformPreview (PWAV)<br/>Fixed-width, monochrome"]
        WTINY["TinyWaveformPreview (PWV2)<br/>Smaller fixed-width for CDJ-900"]
    end
    
    subgraph ".EXT/.2EX Files - Enhanced"
        WDETAIL["WaveformDetail (PWV3)<br/>Variable-width, monochrome<br/>150 entries per second"]
        WCOLORPREV["WaveformColorPreview (PWV4)<br/>Fixed-width, colored<br/>Frequency band energy"]
        WCOLORDETAIL["WaveformColorDetail (PWV5)<br/>Variable-width, colored<br/>RGB components"]
    end
    
    WPREV -.upgrade.-> WCOLORPREV
    WTINY -.upgrade.-> WCOLORPREV
    WDETAIL -.colored version.-> WCOLORDETAIL
```

### WaveformPreview (PWAV)

Fixed-width monochrome waveform preview for standard displays.

**Column Structure:** `WaveformPreviewColumn` (8-bit bitfield)
- `height` (5 bits): Column height in pixels
- `whiteness` (3 bits): Shade of white

### TinyWaveformPreview (PWV2)

Smaller monochrome waveform optimized for CDJ-900 displays.

**Column Structure:** `TinyWaveformPreviewColumn` (8-bit bitfield)
- `height` (4 bits): Column height in pixels
- `unused` (4 bits): Reserved

### WaveformDetail (PWV3)

Variable-width monochrome waveform with higher temporal resolution. Contains 150 entries per second of audio (75 frames/sec × 2 half-frames).

**Column Structure:** `WaveformPreviewColumn` (same as PWAV)

**Key Fields:**
- `len_entry_bytes`: Always 1
- `len_entries`: Number of half-frame entries
- `data`: Vector of `WaveformPreviewColumn`

### WaveformColorPreview (PWV4)

Fixed-width colored waveform showing frequency band energy distribution.

**Column Structure:** `WaveformColorPreviewColumn` (6 bytes)

| Field | Type | Description |
|-------|------|-------------|
| `unknown1` | `u8` | Encodes whiteness (undocumented) |
| `unknown2` | `u8` | Encodes whiteness (undocumented) |
| `energy_bottom_half_freq` | `u8` | Sound energy < 10 KHz |
| `energy_bottom_third_freq` | `u8` | Sound energy in bottom third |
| `energy_mid_third_freq` | `u8` | Sound energy in mid third |
| `energy_top_third_freq` | `u8` | Sound energy in top third |

### WaveformColorDetail (PWV5)

Variable-width colored waveform with RGB components and height information. Contains 150 entries per second of audio.

**Column Structure:** `WaveformColorDetailColumn` (16-bit bitfield)

| Field | Bits | Description |
|-------|------|-------------|
| `red` | 3 | Red color component (0-7) |
| `green` | 3 | Green color component (0-7) |
| `blue` | 3 | Blue color component (0-7) |
| `height` | 5 | Column height (0-31) |
| `unknown` | 2 | Reserved |

**Key Fields:**
- `len_entry_bytes`: Always 2
- `len_entries`: Number of half-frame entries
- `data`: Vector of `WaveformColorDetailColumn`

Sources: [src/anlz.rs:360-376](), [src/anlz.rs:378-394](), [src/anlz.rs:396-416](), [src/anlz.rs:418-441](), [src/anlz.rs:688-799]()

## SongStructure Section

The `SongStructure` section (magic: `PSSI`) contains phrase-level analysis describing the track's structure (Intro, Verse, Chorus, Outro, etc.). This section is used by Lightning Mode on compatible CDJ players. **Note:** In Rekordbox 6+, this section may be encrypted using XOR encryption (see [ANLZ Encryption](#5.3)).

### Structure Overview

```mermaid
graph TB
    SS["SongStructure"]
    ENTRYSIZE["len_entry_bytes: u32<br/>(always 24)"]
    ENTRYCOUNT["len_entries: u16"]
    ENCRYPTED["is_encrypted: bool<br/>(virtual field)"]
    DATA["data: SongStructureData"]
    
    SS --> ENTRYSIZE
    SS --> ENTRYCOUNT
    SS --> ENCRYPTED
    SS --> DATA
    
    SSD["SongStructureData"]
    MOOD["mood: Mood<br/>(High/Mid/Low)"]
    ENDBEAT["end_beat: u16"]
    BANK["bank: Bank<br/>(Lightning Mode style)"]
    PHRASES["phrases: Vec&lt;Phrase&gt;"]
    
    DATA --> SSD
    SSD --> MOOD
    SSD --> ENDBEAT
    SSD --> BANK
    SSD --> PHRASES
    
    PHRASE["Phrase"]
    INDEX["index: u16"]
    BEAT["beat: u16"]
    KIND["kind: u16"]
    K1["k1: u8 (variant flags)"]
    K2["k2: u8 (variant flags)"]
    K3["k3: u8 (variant flags)"]
    B["b: u8 (beat flag)"]
    BEAT2["beat2: u16"]
    BEAT3["beat3: u16"]
    BEAT4["beat4: u16"]
    FILL["fill: u8"]
    BEATFILL["beat_fill: u16"]
    
    PHRASES --> PHRASE
    PHRASE --> INDEX
    PHRASE --> BEAT
    PHRASE --> KIND
    PHRASE --> K1
    PHRASE --> K2
    PHRASE --> K3
    PHRASE --> B
    PHRASE --> BEAT2
    PHRASE --> BEAT3
    PHRASE --> BEAT4
    PHRASE --> FILL
    PHRASE --> BEATFILL
```

### Mood Enum

The `Mood` enum determines phrase labeling style:

| Value | Mood | Phrase Types |
|-------|------|--------------|
| `1` | `High` | Intro, Up (1/2/3), Down, Chorus, Outro (with variants 1/2) |
| `2` | `Mid` | Intro, Verse 1-6, Chorus, Bridge, Outro |
| `3` | `Low` | Intro, Verse 1-2 (with variants), Chorus, Bridge, Outro |

### Bank Enum

The `Bank` enum specifies the stylistic bank for Lightning Mode:

| Value | Bank | Description |
|-------|------|-------------|
| `0` | `Default` | Treated as Cool |
| `1` | `Cool` | Cool style |
| `2` | `Natural` | Natural style |
| `3` | `Hot` | Hot style |
| `4` | `Subtle` | Subtle style |
| `5` | `Warm` | Warm style |
| `6` | `Vivid` | Vivid style |
| `7` | `Club1` | Club 1 style |
| `8` | `Club2` | Club 2 style |

### Phrase Structure

Each `Phrase` entry represents a structural section of the track:

| Field | Type | Description |
|-------|------|-------------|
| `index` | `u16` | Phrase number (starting at 1) |
| `beat` | `u16` | Beat number where phrase begins |
| `kind` | `u16` | Phrase type identifier |
| `k1`, `k2`, `k3` | `u8` | Flag bytes for numbered variations (High mood) |
| `b` | `u8` | 0 = use only beat2, 1 = use beat2/beat3/beat4 |
| `beat2`, `beat3`, `beat4` | `u16` | Additional beat numbers |
| `fill` | `u8` | Non-zero if fill beats exist at phrase end |
| `beat_fill` | `u16` | Beat number where fill begins |

The `k1`, `k2`, and `k3` fields are used to determine numbered variations when `mood` is `High` (e.g., "Intro 1" vs "Intro 2").

Sources: [src/anlz.rs:443-486](), [src/anlz.rs:488-542](), [src/anlz.rs:801-828](), [src/anlz.rs:830-916]()

## Path and VBR Sections

### Path (PPTH)

The `Path` section contains the file path of the audio file that this analysis belongs to.

**Structure:**
- `len_path`: Length of path in bytes (calculated as `(path.len() + 1) * 2`)
- `path`: UTF-16BE encoded `NullWideString` (includes trailing `0x0000`)

### VBR (PVBR)

The `VBR` section contains seek information for variable bitrate audio files. The exact format is not fully documented.

**Structure:**
- `unknown1`: Unknown 32-bit field
- `unknown2`: Vector of unknown bytes

Sources: [src/anlz.rs:660-686]()

## File and Unknown Sections

### File (PMAI)

The `File` section (magic: `PMAI`) is a special container section that wraps all other sections in an ANLZ file. It appears as the outermost section with a header containing the total file size.

The `ANLZ` struct represents the entire file:
- `header`: File section header with `ContentKind::File`
- `header_data`: Additional header bytes
- `sections`: Vector of all contained sections

Sources: [src/anlz.rs:42-44](), [src/anlz.rs:942-978]()

### Unknown Sections

The `Unknown` section type handles unrecognized magic bytes gracefully, allowing the parser to continue processing subsequent sections rather than failing on encountering new or undocumented section types.

**Structure:**
- `header_data`: Remaining header bytes
- `content_data`: Content bytes

This design ensures forward compatibility with future Rekordbox versions that may introduce new section types.

Sources: [src/anlz.rs:96-100](), [src/anlz.rs:918-929]()

## Section Parsing Flow

```mermaid
graph LR
    FILE["ANLZ file"]
    READER["BinRead reader"]
    ANLZ_STRUCT["ANLZ struct"]
    HEADER["File header<br/>(PMAI)"]
    SECTIONS["sections: Vec&lt;Section&gt;"]
    
    FILE --> READER
    READER -->|"ANLZ::read()"| ANLZ_STRUCT
    ANLZ_STRUCT --> HEADER
    ANLZ_STRUCT --> SECTIONS
    
    SECTION["Section"]
    SEC_HEADER["Header<br/>(kind, size, total_size)"]
    CONTENT["Content enum"]
    
    SECTIONS --> SECTION
    SECTION --> SEC_HEADER
    SECTION --> CONTENT
    
    PARSE["Content::read()<br/>dispatches based on<br/>header.kind"]
    
    CONTENT --> PARSE
    
    PARSE -->|"PQTZ"| BG["BeatGrid"]
    PARSE -->|"PCOB"| CL["CueList"]
    PARSE -->|"PCO2"| ECL["ExtendedCueList"]
    PARSE -->|"PWAV"| WP["WaveformPreview"]
    PARSE -->|"PWV5"| WCD["WaveformColorDetail"]
    PARSE -->|"PSSI"| SS["SongStructure"]
    PARSE -->|"Unknown"| UNK["Unknown"]
```

The parsing process:
1. `ANLZ::read()` parses the file header
2. `ANLZ::parse_sections()` iterates through sections until reaching the end position
3. Each `Section::read()` parses the section header
4. `Content::read()` dispatches to the appropriate struct based on `header.kind`
5. Unknown section types are captured as `Content::Unknown` without failing

Sources: [src/anlz.rs:932-978](), [tests/tests_anlz.rs.in:1-14]()

---

# Page: ANLZ Encryption

# ANLZ Encryption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/anlz.rs](src/anlz.rs)
- [src/lib.rs](src/lib.rs)
- [src/util.rs](src/util.rs)
- [src/xor.rs](src/xor.rs)
- [tests/tests_anlz.rs.in](tests/tests_anlz.rs.in)

</details>



This page documents the XOR-based encryption used for `SongStructure` sections in ANLZ files created by Rekordbox 6 and later. This encryption protects phrase analysis data (Intro, Chorus, Verse, etc.) from unauthorized access.

For general information about ANLZ files and their structure, see [ANLZ Overview](#5.1). For details about all section types including non-encrypted sections, see [ANLZ Section Types](#5.2).

## Purpose and Scope

Starting with Rekordbox 6, Pioneer introduced XOR encryption for the `SongStructure` section (`PSSI` tag) in ANLZ files. This section contains phrase structure information used by features like Lightning Mode. The encryption uses a simple but effective XOR stream cipher with a dynamically-generated key based on the number of phrase entries in the section.

Only the `SongStructureData` portion of the `SongStructure` section is encrypted—the section header and initial metadata remain in plaintext. This allows the parser to detect encryption and decrypt the data transparently during reading.

## Encrypted Section Structure

```mermaid
graph TB
    subgraph "SongStructure Section"
        Header["Header<br/>(ContentKind::SongStructure)"]
        LenEntryBytes["len_entry_bytes: u32<br/>(always 24)"]
        LenEntries["len_entries: u16<br/>(number of phrases)"]
        
        Header --> LenEntryBytes
        LenEntryBytes --> LenEntries
        
        subgraph "SongStructureData (May be Encrypted)"
            Mood["mood: Mood<br/>(High/Mid/Low)"]
            Unknown1["unknown1: u32"]
            Unknown2["unknown2: u16"]
            EndBeat["end_beat: u16"]
            Unknown3["unknown3: u16"]
            Bank["bank: Bank<br/>(Cool/Natural/Hot/etc)"]
            Unknown4["unknown4: u8"]
            Phrases["phrases: Vec<Phrase><br/>(len_entries count)"]
            
            Mood --> Unknown1
            Unknown1 --> Unknown2
            Unknown2 --> EndBeat
            EndBeat --> Unknown3
            Unknown3 --> Bank
            Bank --> Unknown4
            Unknown4 --> Phrases
        end
        
        LenEntries --> Mood
    end
    
    style Mood fill:#ffcccc
    style Unknown1 fill:#ffcccc
    style Unknown2 fill:#ffcccc
    style EndBeat fill:#ffcccc
    style Unknown3 fill:#ffcccc
    style Bank fill:#ffcccc
    style Unknown4 fill:#ffcccc
    style Phrases fill:#ffcccc
```

**Encryption Boundary Diagram**: The red-shaded area represents the `SongStructureData` content that may be encrypted.

Sources: [src/anlz.rs:804-828](), [src/anlz.rs:830-856]()

## Encryption Key Generation

The encryption key is generated dynamically based on the number of phrase entries (`len_entries`) in the section. This makes each file's encryption unique while keeping the algorithm simple.

### Key Data Array

The base key data is a fixed 19-byte array stored in the `SongStructureData` implementation:

| Offset | Value | Offset | Value | Offset | Value | Offset | Value |
|--------|-------|--------|-------|--------|-------|--------|-------|
| 0      | 0xCB  | 5      | 0xEE  | 10     | 0xE9  | 15     | 0xE8  |
| 1      | 0xE1  | 6      | 0xAD  | 11     | 0xEB  | 16     | 0xE9  |
| 2      | 0xEE  | 7      | 0xEE  | 12     | 0xE1  | 17     | 0xF4  |
| 3      | 0xFA  | 8      | 0xE9  | 13     | 0xE9  | 18     | 0xE1  |
| 4      | 0xE5  | 9      | 0xD2  | 14     | 0xF3  | -      | -     |

### Key Generation Algorithm

The actual encryption key is derived by adding `len_entries` to each byte of the base key data and taking the result modulo 256:

```
For each byte in KEY_DATA:
    key_byte = (KEY_DATA[i] + len_entries) % 256
```

This creates a cyclic key stream that repeats every 19 bytes when XOR'ing the encrypted data.

Sources: [src/anlz.rs:858-869]()

## Encryption Detection

```mermaid
graph TB
    ReadHeader["Read Section Header"]
    ReadLenEntryBytes["Read len_entry_bytes<br/>(should be 24)"]
    ReadLenEntries["Read len_entries"]
    SavePosition["Save current position"]
    ReadRawMood["Read 2 bytes<br/>(raw_mood)"]
    RestorePosition["Restore position"]
    
    GenerateKey["Generate key from<br/>len_entries"]
    XorMood["XOR raw_mood with<br/>first 2 key bytes"]
    TryParseMood["Try to parse as Mood enum"]
    
    IsMoodValid{"Is Mood valid?"}
    IsEncrypted["Data is encrypted:<br/>is_encrypted = true"]
    IsNotEncrypted["Data is not encrypted:<br/>is_encrypted = false"]
    
    ReadHeader --> ReadLenEntryBytes
    ReadLenEntryBytes --> ReadLenEntries
    ReadLenEntries --> SavePosition
    SavePosition --> ReadRawMood
    ReadRawMood --> RestorePosition
    RestorePosition --> GenerateKey
    GenerateKey --> XorMood
    XorMood --> TryParseMood
    TryParseMood --> IsMoodValid
    IsMoodValid -->|Yes| IsEncrypted
    IsMoodValid -->|No| IsNotEncrypted
```

**Encryption Detection Flow**: The parser probes the data by attempting to decrypt and parse the `mood` field.

The encryption is detected using a clever heuristic implemented in `SongStructureData::check_if_encrypted()`:

1. Read the first 2 bytes (which should contain the `Mood` enum value)
2. Generate the encryption key based on `len_entries`
3. XOR the 2 bytes with the first 2 bytes of the key
4. Attempt to parse the result as a valid `Mood` enum value
5. If parsing succeeds, the data is encrypted; otherwise, it's plaintext

The `Mood` enum has only three valid values (1, 2, 3), making this a reliable detection method. Invalid values indicate the data is not encrypted.

Sources: [src/anlz.rs:871-882](), [src/anlz.rs:819-823]()

## XorStream Implementation

The actual XOR encryption is handled by the `XorStream` wrapper type, which wraps any `Read`, `Write`, or `Seek`-able stream and transparently XORs all bytes with a cyclic key.

```mermaid
graph LR
    subgraph "Reading Encrypted Data"
        RawData["Raw Encrypted Bytes"]
        XorStreamRead["XorStream<R>"]
        KeyCycle1["Cyclic Key Iterator"]
        DecryptedData["Decrypted Bytes"]
        
        RawData --> XorStreamRead
        KeyCycle1 -.provides key bytes.-> XorStreamRead
        XorStreamRead --> DecryptedData
    end
    
    subgraph "Writing Encrypted Data"
        PlainData["Plain Bytes"]
        XorStreamWrite["XorStream<W>"]
        KeyCycle2["Cyclic Key Iterator"]
        EncryptedData["Encrypted Bytes"]
        
        PlainData --> XorStreamWrite
        KeyCycle2 -.provides key bytes.-> XorStreamWrite
        XorStreamWrite --> EncryptedData
    end
```

**XorStream Bidirectional Operation**: The same stream wrapper handles both encryption and decryption.

### Key Components

| Component | Type | Description |
|-----------|------|-------------|
| `stream` | Generic `T` | The underlying stream being wrapped |
| `key` | `Cycle<std::vec::IntoIter<u8>>` | Infinite cyclic iterator over key bytes |
| `key_size` | `u64` | Size of the key for seek operations |

### Stream Operations

**Reading**: Each byte read from the underlying stream is XOR'd with the next key byte before being returned:

```
byte_out = byte_in ^ key_byte
```

**Writing**: Each byte is XOR'd with the next key byte before being written to the underlying stream:

```
byte_written = byte_in ^ key_byte
```

**Seeking**: When the stream position changes, the key iterator must be advanced or rewound to maintain synchronization:

```
offset = (new_position - old_position) % key_size
advance_key_iterator(offset)
```

Sources: [src/xor.rs:14-88]()

## Reading Encrypted SongStructure Data

```mermaid
sequenceDiagram
    participant Parser
    participant SongStructure
    participant SongStructureData
    participant XorStream
    participant Reader
    
    Parser->>SongStructure: read header
    Parser->>SongStructure: read len_entry_bytes (24)
    Parser->>SongStructure: read len_entries
    
    SongStructure->>SongStructureData: check_if_encrypted(raw_mood, len_entries)
    SongStructureData->>SongStructureData: generate key
    SongStructureData->>SongStructureData: XOR raw_mood with key[0..2]
    SongStructureData->>SongStructureData: try parse as Mood
    SongStructureData-->>SongStructure: return is_encrypted
    
    alt is_encrypted == true
        SongStructure->>SongStructureData: read_encrypted(reader, is_encrypted=true, len_entries)
        SongStructureData->>SongStructureData: generate full key
        SongStructureData->>XorStream: create with key
        SongStructureData->>XorStream: read_options(&mut xor_reader)
        XorStream->>Reader: read bytes
        Reader-->>XorStream: encrypted bytes
        XorStream->>XorStream: XOR with key
        XorStream-->>SongStructureData: decrypted bytes
        SongStructureData-->>SongStructure: SongStructureData
    else is_encrypted == false
        SongStructure->>SongStructureData: read_encrypted(reader, is_encrypted=false, len_entries)
        SongStructureData->>Reader: read_options(reader)
        Reader-->>SongStructureData: plaintext bytes
        SongStructureData-->>SongStructure: SongStructureData
    end
    
    SongStructure-->>Parser: SongStructure
```

**Reading Sequence**: The parsing flow with automatic encryption detection and decryption.

The `SongStructureData::read_encrypted()` method handles both encrypted and plaintext data transparently:

1. If `is_encrypted` is `true`:
   - Generate the full key using `get_key(len_entries)`
   - Create an `XorStream` wrapper around the reader with the generated key
   - Use `binrw` to read the `SongStructureData` through the `XorStream`
   - The `XorStream` automatically decrypts all bytes as they're read

2. If `is_encrypted` is `false`:
   - Read the `SongStructureData` directly from the reader without decryption

Sources: [src/anlz.rs:884-898]()

## Writing Encrypted SongStructure Data

```mermaid
sequenceDiagram
    participant Writer
    participant SongStructure
    participant SongStructureData
    participant XorStream
    participant Stream
    
    Writer->>SongStructure: write header
    Writer->>SongStructure: write len_entry_bytes (24)
    Writer->>SongStructure: write len_entries
    
    alt is_encrypted == true
        SongStructure->>SongStructureData: write_encrypted(writer, is_encrypted=true, len_entries)
        SongStructureData->>SongStructureData: generate full key
        SongStructureData->>XorStream: create with key
        SongStructureData->>XorStream: write_options(&mut xor_writer)
        SongStructureData->>XorStream: plaintext bytes
        XorStream->>XorStream: XOR with key
        XorStream->>Stream: encrypted bytes
    else is_encrypted == false
        SongStructure->>SongStructureData: write_encrypted(writer, is_encrypted=false, len_entries)
        SongStructureData->>Stream: write_options(writer)
        SongStructureData->>Stream: plaintext bytes
    end
```

**Writing Sequence**: The serialization flow with optional encryption.

The `SongStructureData::write_encrypted()` method mirrors the reading process:

1. If `is_encrypted` is `true`:
   - Generate the full key using `get_key(len_entries)`
   - Create an `XorStream` wrapper around the writer with the generated key
   - Use `binrw` to write the `SongStructureData` through the `XorStream`
   - The `XorStream` automatically encrypts all bytes before writing

2. If `is_encrypted` is `false`:
   - Write the `SongStructureData` directly to the writer without encryption

Sources: [src/anlz.rs:900-916]()

## Code Integration Points

```mermaid
graph TB
    subgraph "anlz Module (src/anlz.rs)"
        ContentEnum["Content enum<br/>(line 545)"]
        SongStructureStruct["SongStructure struct<br/>(line 804)"]
        SongStructureDataStruct["SongStructureData struct<br/>(line 834)"]
        
        KeyData["KEY_DATA: [u8; 19]<br/>(line 858)"]
        GetKeyFn["get_key(len_entries)<br/>(line 864)"]
        CheckEncryptedFn["check_if_encrypted()<br/>(line 871)"]
        ReadEncryptedFn["read_encrypted()<br/>(line 884)"]
        WriteEncryptedFn["write_encrypted()<br/>(line 900)"]
        
        ContentEnum -.contains.-> SongStructureStruct
        SongStructureStruct -.contains.-> SongStructureDataStruct
        SongStructureDataStruct -.defines.-> KeyData
        SongStructureDataStruct -.defines.-> GetKeyFn
        SongStructureDataStruct -.defines.-> CheckEncryptedFn
        SongStructureDataStruct -.defines.-> ReadEncryptedFn
        SongStructureDataStruct -.defines.-> WriteEncryptedFn
        
        GetKeyFn -.uses.-> KeyData
        CheckEncryptedFn -.uses.-> GetKeyFn
        ReadEncryptedFn -.uses.-> GetKeyFn
        WriteEncryptedFn -.uses.-> GetKeyFn
    end
    
    subgraph "xor Module (src/xor.rs)"
        XorStreamStruct["XorStream<T> struct<br/>(line 17)"]
        WithKeyFn["with_key(stream, key)<br/>(line 26)"]
        ReadImpl["impl Read for XorStream<br/>(line 38)"]
        WriteImpl["impl Write for XorStream<br/>(line 51)"]
        SeekImpl["impl Seek for XorStream<br/>(line 69)"]
        
        XorStreamStruct -.defines.-> WithKeyFn
        XorStreamStruct -.implements.-> ReadImpl
        XorStreamStruct -.implements.-> WriteImpl
        XorStreamStruct -.implements.-> SeekImpl
    end
    
    ReadEncryptedFn -.creates.-> XorStreamStruct
    WriteEncryptedFn -.creates.-> XorStreamStruct
```

**Code Entity Map**: Key structures and functions involved in ANLZ encryption.

### Main Types and Functions

| Entity | Location | Purpose |
|--------|----------|---------|
| `SongStructure` | [src/anlz.rs:804-828]() | Section wrapper containing encrypted data |
| `SongStructureData` | [src/anlz.rs:830-856]() | The actual data that may be encrypted |
| `KEY_DATA` | [src/anlz.rs:858-861]() | Base key material for encryption |
| `get_key()` | [src/anlz.rs:864-869]() | Generates the cyclic key from base data |
| `check_if_encrypted()` | [src/anlz.rs:871-882]() | Detects if data is encrypted |
| `read_encrypted()` | [src/anlz.rs:884-898]() | Reads data with optional decryption |
| `write_encrypted()` | [src/anlz.rs:900-916]() | Writes data with optional encryption |
| `XorStream<T>` | [src/xor.rs:14-35]() | Stream wrapper for XOR cipher |
| `XorStream::with_key()` | [src/xor.rs:26-35]() | Creates XorStream with key |
| `XorStream::read()` | [src/xor.rs:38-49]() | Decrypts bytes while reading |
| `XorStream::write()` | [src/xor.rs:51-67]() | Encrypts bytes while writing |
| `XorStream::seek()` | [src/xor.rs:69-88]() | Maintains key sync during seeks |

Sources: [src/anlz.rs:804-916](), [src/xor.rs:1-89]()

## Encryption Properties

### Security Characteristics

The XOR cipher used for ANLZ encryption is **not cryptographically secure** and should not be considered a strong protection mechanism. Its properties include:

- **Symmetry**: The same operation (XOR with key) both encrypts and decrypts
- **Deterministic**: Same `len_entries` always produces the same key
- **Reversible**: Anyone with knowledge of the key generation algorithm can decrypt the data
- **Key Reuse**: The 19-byte key repeats cyclically for data longer than 19 bytes

This encryption serves primarily as an **obfuscation mechanism** to prevent casual inspection of phrase structure data, not as a security feature against determined attackers.

### Performance Characteristics

The XOR cipher provides several advantages for this use case:

- **Fast**: XOR is one of the fastest CPU operations
- **Simple**: No complex cryptographic primitives required
- **Streaming**: Can decrypt data incrementally without buffering
- **Bidirectional**: Same code handles both encryption and decryption
- **Seekable**: Can seek to arbitrary positions in encrypted data

Sources: [src/xor.rs:14-88]()

## Testing and Validation

The test infrastructure automatically validates encryption handling through roundtrip tests. Each ANLZ file in the test data directory is:

1. Parsed (including automatic decryption if needed)
2. Serialized back to binary (including automatic re-encryption if needed)
3. Compared byte-for-byte with the original file

This ensures that encryption detection, decryption, and re-encryption all work correctly without manual intervention.

Sources: [tests/tests_anlz.rs.in:1-14]()

## Summary

The ANLZ encryption system provides a lightweight obfuscation layer for `SongStructure` sections in Rekordbox 6+ files. Key design features include:

- **Automatic Detection**: Encryption is detected transparently during parsing
- **Transparent Handling**: The `XorStream` wrapper makes encryption/decryption invisible to `binrw`
- **Dynamic Keys**: Each file gets a unique key based on its phrase count
- **Backwards Compatible**: Non-encrypted files from older Rekordbox versions still parse correctly
- **Efficient**: XOR cipher provides minimal performance overhead

The implementation demonstrates good software engineering practices by separating concerns: the `xor` module handles the stream cipher mechanics, while the `anlz` module handles detection and integration with the binary parsing infrastructure.

Sources: [src/anlz.rs:1-979](), [src/xor.rs:1-89](), [src/lib.rs:26-31]()

---

# Page: Setting Files

# Setting Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/setting.rs](src/setting.rs)
- [tests/test_devsetting.rs](tests/test_devsetting.rs)

</details>



Setting files (`*SETTING.DAT`) are binary configuration files that store device and user preferences for Pioneer CDJ/XDJ players and DJM mixers. These files contain settings such as LCD brightness, language, tempo range, crossfader curves, and other hardware-specific configurations. The `setting` module provides parsers and serializers for reading and writing these files.

For information about track analysis data, see [ANLZ Analysis Format](#5). For database structures, see [PDB Database Format](#4).

## File Types and Locations

Setting files are found in two locations:
- **USB Device Exports**: In the `PIONEER` directory of USB drives prepared by Rekordbox
- **Local Rekordbox Installation**: In `%APPDATA%\Pioneer\rekordbox6` on Windows

There are four distinct setting file types, each with a different structure and purpose:

| File Name | Size | Purpose | Brand String |
|-----------|------|---------|--------------|
| `DEVSETTING.DAT` | 32 bytes data | Device display settings (waveform colors, key format) | `PIONEER DJ` |
| `MYSETTING.DAT` | 40 bytes data | Primary player DJ settings (language, LCD, quantize, tempo) | `PIONEER` |
| `MYSETTING2.DAT` | 40 bytes data | Extended player settings (vinyl speed, jog display, waveform) | `PIONEER` |
| `DJMMYSETTING.DAT` | 52 bytes data | Mixer settings (fader curves, headphones, MIDI, talk over) | `PioneerDJ` |

**Sources**: [src/setting.rs:9-18](), [src/setting.rs:40-47]()

## Binary Structure

All setting files share a common envelope structure with a type-specific data payload:

```mermaid
graph TB
    subgraph "Setting File Binary Layout"
        FILE["*SETTING.DAT File"]
        FILE --> HEADER["Header Section<br/>104 bytes"]
        FILE --> DATA["Data Section<br/>32-52 bytes<br/>(type-dependent)"]
        FILE --> CHECKSUM["CRC16 Checksum<br/>2 bytes"]
        FILE --> UNKNOWN["Unknown/Padding<br/>2 bytes (0x0000)"]
        
        HEADER --> LEN_STRING["len_stringdata: u32<br/>(always 0x60)"]
        HEADER --> BRAND["brand: NullString<br/>32 bytes<br/>PIONEER/PIONEER DJ/PioneerDJ"]
        HEADER --> SOFTWARE["software: NullString<br/>32 bytes<br/>'rekordbox'"]
        HEADER --> VERSION["version: NullString<br/>32 bytes<br/>'6.6.1'"]
        HEADER --> LEN_DATA["len_data: u32<br/>32/40/52 bytes"]
        
        DATA --> VARIANT["SettingData enum:<br/>DevSetting (32)<br/>MySetting (40)<br/>MySetting2 (40)<br/>DJMMySetting (52)"]
    end
```

**Sources**: [src/setting.rs:28-77](), [src/setting.rs:157-186]()

### CRC16 Checksum Validation

The checksum field uses the **CRC16 XMODEM** algorithm but with file-type-specific behavior:

- **`DJMMYSETTING.DAT`**: Checksum calculated over all preceding bytes including header (offset 0 to end of data)
- **All other files**: Checksum calculated only over the data section (offset 104 to end of data)

This is implemented in the `calculate_checksum` method:

**Sources**: [src/setting.rs:63-70](), [src/setting.rs:132-154]()

## Data Model and Type Hierarchy

```mermaid
graph TD
    subgraph "Rust Type Hierarchy"
        SETTING["Setting struct<br/>(src/setting.rs:33)"]
        SETTING --> METADATA["Metadata:<br/>brand, software, version"]
        SETTING --> SETTINGDATA["data: SettingData enum"]
        SETTING --> METHODS["Methods:<br/>default_devsetting()<br/>default_mysetting()<br/>default_mysetting2()<br/>default_djmmysetting()<br/>calculate_checksum()"]
        
        SETTINGDATA --> DEVSETTING["DevSetting(DevSetting)<br/>32 bytes"]
        SETTINGDATA --> MYSETTING["MySetting(MySetting)<br/>40 bytes"]
        SETTINGDATA --> MYSETTING2["MySetting2(MySetting2)<br/>40 bytes"]
        SETTINGDATA --> DJMMYSETTING["DJMMySetting(DJMMySetting)<br/>52 bytes"]
        
        DEVSETTING --> DS_FIELDS["Fields:<br/>overview_waveform_type<br/>waveform_color<br/>key_display_format<br/>waveform_current_position"]
        
        MYSETTING --> MS_FIELDS["Fields:<br/>on_air_display, lcd_brightness<br/>quantize, auto_cue_level<br/>language, jog_ring_brightness<br/>disc_slot_illumination<br/>eject_lock, sync, play_mode<br/>tempo_range, phase_meter"]
        
        MYSETTING2 --> MS2_FIELDS["Fields:<br/>vinyl_speed_adjust<br/>jog_display_mode<br/>pad_button_brightness<br/>jog_lcd_brightness<br/>waveform_divisions<br/>beat_jump_beat_value"]
        
        DJMMYSETTING --> DJM_FIELDS["Fields:<br/>channel_fader_curve<br/>crossfader_curve<br/>headphones_pre_eq<br/>headphones_mono_split<br/>beat_fx_quantize<br/>midi_channel, midi_button_type<br/>display_brightness"]
    end
```

**Sources**: [src/setting.rs:33-77](), [src/setting.rs:157-186](), [src/setting.rs:188-433]()

## DEVSETTING.DAT - Device Display Settings

The `DevSetting` struct contains 32 bytes of display-related settings that affect waveform rendering on CDJ players. These settings are found on the "General" page in Rekordbox preferences.

| Field | Type | Values | Default |
|-------|------|--------|---------|
| `overview_waveform_type` | `OverviewWaveformType` | `HalfWaveform`, `FullWaveform` | `HalfWaveform` |
| `waveform_color` | `WaveformColor` | `Blue`, `Rgb`, `TriBand` | `Blue` |
| `key_display_format` | `KeyDisplayFormat` | `Classic`, `Alphanumeric` | `Classic` |
| `waveform_current_position` | `WaveformCurrentPosition` | `Left`, `Center` | `Center` |

**Sources**: [src/setting.rs:188-224](), [src/setting.rs:1228-1288]()

## MYSETTING.DAT - Primary Player Settings

The `MySetting` struct contains 40 bytes of player configuration, including DJ workflow settings, display options, and playback behavior. These correspond to the "DJ System > My Settings" page in Rekordbox.

### Player DJ Settings

| Field | Type | Description | Default |
|-------|------|-------------|---------|
| `on_air_display` | `OnAirDisplay` | Show ON AIR indicator | `On` |
| `quantize` | `Quantize` | Beat quantization | `On` |
| `auto_cue` | `AutoCue` | Automatic cue point | `On` |
| `auto_cue_level` | `AutoCueLevel` | Auto cue threshold (-78dB to -36dB, or Memory) | `Memory` |
| `sync` | `Sync` | Sync functionality | `Off` |
| `play_mode` | `PlayMode` | Continue/On or Single/Off | `Single` |
| `quantize_beat_value` | `QuantizeBeatValue` | 1/8, 1/4, 1/2, or 1 Beat | `FullBeat` |
| `hotcue_autoload` | `HotCueAutoLoad` | Off, rekordbox SETTING, or On | `On` |
| `hotcue_color` | `HotCueColor` | Display hot cue colors | `Off` |

### Player Display Settings

| Field | Type | Description | Default |
|-------|------|-------------|---------|
| `language` | `Language` | UI language (17 options) | `English` |
| `lcd_brightness` | `LCDBrightness` | Screen brightness (1-5) | `Three` |
| `jog_ring_brightness` | `JogRingBrightness` | Off, Dark, or Bright | `Bright` |
| `jog_ring_indicator` | `JogRingIndicator` | Jog ring LED indicator | `On` |
| `slip_flashing` | `SlipFlashing` | Slip mode indicator flashing | `On` |
| `disc_slot_illumination` | `DiscSlotIllumination` | Off, Dark, or Bright | `Bright` |

### Player Control Settings

| Field | Type | Description | Default |
|-------|------|-------------|---------|
| `eject_lock` | `EjectLock` | Lock or Unlock eject | `Unlock` |
| `needle_lock` | `NeedleLock` | Lock or Unlock needle search | `Lock` |
| `time_mode` | `TimeMode` | Elapsed or Remain | `Remain` |
| `jog_mode` | `JogMode` | Vinyl or CDJ | `Vinyl` |
| `master_tempo` | `MasterTempo` | Key lock | `Off` |
| `tempo_range` | `TempoRange` | ±6%, ±10%, ±16%, or Wide | `TenPercent` |
| `phase_meter` | `PhaseMeter` | Type 1 or Type 2 | `Type1` |

**Sources**: [src/setting.rs:288-387](), [src/setting.rs:435-812]()

## MYSETTING2.DAT - Extended Player Settings

The `MySetting2` struct contains 40 bytes of additional player settings, primarily related to jog wheels and waveform display.

| Field | Type | Values | Default |
|-------|------|--------|---------|
| `vinyl_speed_adjust` | `VinylSpeedAdjust` | `TouchRelease`, `Touch`, `Release` | `Touch` |
| `jog_display_mode` | `JogDisplayMode` | `Auto`, `Info`, `Simple`, `Artwork` | `Auto` |
| `pad_button_brightness` | `PadButtonBrightness` | 1-4 | `Three` |
| `jog_lcd_brightness` | `JogLCDBrightness` | 1-5 | `Three` |
| `waveform_divisions` | `WaveformDivisions` | `TimeScale`, `Phrase` | `Phrase` |
| `waveform` | `Waveform` | `Waveform`, `PhaseMeter` | `Waveform` |
| `beat_jump_beat_value` | `BeatJumpBeatValue` | 1/2 to 64 beats | `SixteenBeat` |

**Sources**: [src/setting.rs:389-433](), [src/setting.rs:702-749]()

## DJMMYSETTING.DAT - Mixer Settings

The `DJMMySetting` struct contains 52 bytes of mixer-specific configuration for DJM mixers. These settings are found under "MIXER > DJ SETTING" in Rekordbox.

### Fader Curves

| Field | Type | Values | Default |
|-------|------|--------|---------|
| `channel_fader_curve` | `ChannelFaderCurve` | `SteepTop`, `Linear`, `SteepBottom` | `Linear` |
| `crossfader_curve` | `CrossfaderCurve` | `ConstantPower`, `SlowCut`, `FastCut` | `FastCut` |
| `channel_fader_curve_long_fader` | `ChannelFaderCurveLongFader` | `Exponential`, `Smooth`, `Linear` | `Exponential` |

### Audio Routing

| Field | Type | Values | Default |
|-------|------|--------|---------|
| `headphones_pre_eq` | `HeadphonesPreEQ` | `PostEQ`, `PreEQ` | `PostEQ` |
| `headphones_mono_split` | `HeadphonesMonoSplit` | `MonoSplit`, `Stereo` | `Stereo` |
| `beat_fx_quantize` | `BeatFXQuantize` | Off, On | `On` |

### Microphone Settings

| Field | Type | Values | Default |
|-------|------|--------|---------|
| `mic_low_cut` | `MicLowCut` | Off, On(for MC) | `On` |
| `talk_over_mode` | `TalkOverMode` | `Advanced`, `Normal` | `Advanced` |
| `talk_over_level` | `TalkOverLevel` | -24dB, -18dB, -12dB, -6dB | `Minus18dB` |

### MIDI Settings

| Field | Type | Values | Default |
|-------|------|--------|---------|
| `midi_channel` | `MidiChannel` | 1-16 | `One` |
| `midi_button_type` | `MidiButtonType` | `Toggle`, `Trigger` | `Toggle` |

### Display Brightness

| Field | Type | Values | Default |
|-------|------|--------|---------|
| `display_brightness` | `MixerDisplayBrightness` | White, 1-5 | `Five` |
| `indicator_brightness` | `MixerIndicatorBrightness` | 1-3 | `Three` |

**Sources**: [src/setting.rs:226-286](), [src/setting.rs:972-1226]()

## Parsing and Serialization

```mermaid
graph LR
    subgraph "Read Operation"
        FILE_IN["*.SETTING.DAT file"]
        FILE_IN --> BINREAD["BinRead::read()"]
        BINREAD --> SETTING_IN["Setting struct"]
        SETTING_IN --> VALIDATE["Validate CRC16<br/>Assert field values<br/>Match data length"]
        VALIDATE --> RESULT_IN["SettingData enum"]
    end
    
    subgraph "Write Operation"
        SETTING_OUT["Setting struct"]
        SETTING_OUT --> CALC_CRC["calculate_checksum()<br/>Serialize twice:<br/>1. With no_checksum=true<br/>2. Compute CRC16-XMODEM"]
        CALC_CRC --> BINWRITE["BinWrite::write()"]
        BINWRITE --> FILE_OUT["*.SETTING.DAT file"]
    end
    
    subgraph "Default Constructors"
        DEFAULT["default_devsetting()<br/>default_mysetting()<br/>default_mysetting2()<br/>default_djmmysetting()"]
        DEFAULT --> SETTING_NEW["Setting with<br/>correct brand string<br/>and default values"]
    end
```

The module uses the `binrw` crate for declarative binary parsing. All setting structures implement `BinRead` and `BinWrite` traits for bidirectional conversion.

### Reading Setting Files

```rust
use binrw::BinRead;
use rekordcrate::setting::Setting;
use std::fs::File;

let mut file = File::open("PIONEER/MYSETTING.DAT")?;
let setting = Setting::read(&mut file)?;

match setting.data {
    SettingData::MySetting(my_setting) => {
        println!("Language: {}", my_setting.language);
        println!("Tempo Range: {}", my_setting.tempo_range);
    },
    _ => println!("Not a MYSETTING.DAT file"),
}
```

### Writing Setting Files

```rust
use binrw::BinWrite;
use rekordcrate::setting::{Setting, MySetting, SettingData};

// Create with defaults
let mut setting = Setting::default_mysetting();

// Modify settings
if let SettingData::MySetting(ref mut data) = setting.data {
    data.tempo_range = TempoRange::Wide;
    data.language = Language::German;
}

// Write to file (checksum calculated automatically)
let mut file = File::create("MYSETTING.DAT")?;
setting.write(&mut file)?;
```

**Sources**: [src/setting.rs:79-126](), [src/setting.rs:128-155](), [tests/test_devsetting.rs:12-24]()

## Enum Representation and Display

All setting value enums use the `#[brw(repr = u8)]` attribute to specify their binary representation. Most enums also implement the `Display` trait via the `parse_display` crate for human-readable output:

```rust
#[binrw]
#[derive(Display, Debug, PartialEq, Eq, Default, Clone, Copy)]
#[brw(repr = u8)]
pub enum TempoRange {
    #[display("±6%")]
    SixPercent = 0x80,
    #[display("±10%")]
    #[default]
    TenPercent,
    #[display("±16%")]
    SixteenPercent,
    Wide,
}
```

The binary values are specified either explicitly (e.g., `= 0x80`) or implicitly (incrementing from the last explicit value). This allows direct mapping between the byte values in the binary file and Rust enum variants.

**Sources**: [src/setting.rs:602-618]()

## Validation and Assertions

The parser includes several validation checks using `binrw`'s assertion attributes:

1. **String Length Assertion**: The `len_stringdata` field must always be `0x60` (96 bytes)
2. **Brand String Size**: Brand strings must fit within 32 bytes (31 characters + null terminator)
3. **Unknown Fields**: Several unknown byte sequences are validated to match expected patterns
4. **Data Length**: The `len_data` field must match the expected size for each `SettingData` variant (32, 40, or 52 bytes)

These assertions ensure that only valid, well-formed setting files are parsed successfully.

**Sources**: [src/setting.rs:35-36](), [src/setting.rs:48-55](), [src/setting.rs:161-175]()

## Relationship to Rekordbox UI

```mermaid
graph TB
    subgraph "Rekordbox Preferences UI"
        GENERAL["General Page"]
        MYSETTINGS["DJ System > My Settings Page"]
        
        GENERAL --> GEN_SETTINGS["- Waveform Color<br/>- Overview Waveform Type<br/>- Key Display Format<br/>- Waveform Current Position"]
        
        MYSETTINGS --> PLAYER["PLAYER Section"]
        MYSETTINGS --> MIXER["MIXER Section"]
        
        PLAYER --> DJ_SETTING["DJ SETTING:<br/>- Play Mode, Eject Lock<br/>- Quantize, Auto Cue<br/>- Tempo Range, Sync<br/>- Hot Cue settings"]
        PLAYER --> DISPLAY_LCD["DISPLAY(LCD):<br/>- Language<br/>- LCD/Jog LCD Brightness<br/>- Jog Display Mode"]
        PLAYER --> DISPLAY_IND["DISPLAY(INDICATOR):<br/>- On Air Display<br/>- Jog Ring settings<br/>- Slip Flashing<br/>- Disc Slot Illumination"]
        
        MIXER --> MIX_DJ["DJ SETTING:<br/>- Fader Curves<br/>- Headphones settings<br/>- Talk Over, Mic Low Cut<br/>- MIDI settings"]
        MIXER --> MIX_BRIGHT["BRIGHTNESS:<br/>- Display<br/>- Indicator"]
    end
    
    subgraph "Setting File Mapping"
        GEN_SETTINGS --> DEVSETTING_FILE["DEVSETTING.DAT<br/>DevSetting struct"]
        DJ_SETTING --> MYSETTING_FILE["MYSETTING.DAT<br/>MySetting struct"]
        DISPLAY_LCD --> MYSETTING_FILE
        DISPLAY_IND --> MYSETTING_FILE
        DJ_SETTING --> MYSETTING2_FILE["MYSETTING2.DAT<br/>MySetting2 struct"]
        DISPLAY_LCD --> MYSETTING2_FILE
        MIX_DJ --> DJMMYSETTING_FILE["DJMMYSETTING.DAT<br/>DJMMySetting struct"]
        MIX_BRIGHT --> DJMMYSETTING_FILE
    end
```

Each field in the setting structs corresponds to a specific option in Rekordbox's preferences. The documentation comments in the source code include the exact path in the UI (e.g., "PLAYER > DJ SETTING > TEMPO RANGE") and the names as they appear in Rekordbox.

**Sources**: [src/setting.rs:435-812](), [src/setting.rs:972-1226]()

## Testing

The test suite uses a macro-based approach to read setting files from the `data/` directory and validate specific field values:

```mermaid
graph LR
    TEST_DATA["data/complete_export/<br/>data/devsetting/"]
    TEST_DATA --> MACRO["read_devsetting! macro"]
    MACRO --> PARSE["BinRead::read()"]
    PARSE --> EXTRACT["Extract DevSetting<br/>from SettingData"]
    EXTRACT --> ASSERT["Assert field values<br/>match expected"]
```

Test files are organized by setting variation (e.g., `waveformcolor-rgb/`, `waveformcurrentposition-left/`) to validate that each enum variant can be correctly parsed.

**Sources**: [tests/test_devsetting.rs:1-67]()

## Default Values

All setting structs implement the `Default` trait, providing the same default values used by Rekordbox 6.6.1. These defaults can be accessed through convenience constructors on the `Setting` struct:

- `Setting::default_devsetting()` - Creates `DEVSETTING.DAT` with defaults
- `Setting::default_mysetting()` - Creates `MYSETTING.DAT` with defaults
- `Setting::default_mysetting2()` - Creates `MYSETTING2.DAT` with defaults
- `Setting::default_djmmysetting()` - Creates `DJMMYSETTING.DAT` with defaults

Each constructor sets the appropriate `brand` string and instantiates the corresponding `SettingData` variant with default field values.

**Sources**: [src/setting.rs:20-23](), [src/setting.rs:79-126](), [src/setting.rs:212-224]()

---

# Page: Setting File Types

# Setting File Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/setting.rs](src/setting.rs)
- [tests/test_devsetting.rs](tests/test_devsetting.rs)
- [tests/test_djmmysetting.rs](tests/test_djmmysetting.rs)
- [tests/test_loader.rs](tests/test_loader.rs)
- [tests/test_mysetting.rs](tests/test_mysetting.rs)
- [tests/test_mysetting2.rs](tests/test_mysetting2.rs)

</details>



This page provides an overview of the four types of `*SETTING.DAT` files that rekordcrate can parse. These files store device and user configuration settings for Pioneer DJ equipment and Rekordbox software. For information about the binary structure, CRC validation, and serialization/deserialization process, see [Setting Structure and Validation](#6.2).

## Purpose and Context

Setting files store the configuration preferences found in Rekordbox's "DJ System" > "My Settings" page. These binary files allow settings to be transferred between the Rekordbox software and Pioneer hardware devices (CDJs, XDJs, DJM mixers) via USB drives.

The rekordcrate library handles four distinct setting file types, each serving a different purpose and containing different configuration options. All four types share a common binary structure but differ in their payload sizes and the specific settings they store.

**Sources:** [src/setting.rs:9-23]()

## File Locations

Setting files are found in two primary locations depending on the context:

| Context | Directory Path | Files Present |
|---------|---------------|---------------|
| USB Device Export | `PIONEER/` (root of USB drive) | `DEVSETTING.DAT`, `MYSETTING.DAT`, `MYSETTING2.DAT`, `DJMMYSETTING.DAT` |
| Local Rekordbox 6 Installation | `%APPDATA%\Pioneer\rekordbox6\` (Windows) | Same files |

```mermaid
graph LR
    subgraph "USB Export Context"
        USB["USB Drive"]
        USB --> PIONEER["PIONEER/ directory"]
        PIONEER --> DEV["DEVSETTING.DAT"]
        PIONEER --> MY1["MYSETTING.DAT"]
        PIONEER --> MY2["MYSETTING2.DAT"]
        PIONEER --> DJM["DJMMYSETTING.DAT"]
    end
    
    subgraph "Local Installation Context"
        APPDATA["%APPDATA%\Pioneer\rekordbox6"]
        APPDATA --> DEV2["DEVSETTING.DAT"]
        APPDATA --> MY1_2["MYSETTING.DAT"]
        APPDATA --> MY2_2["MYSETTING2.DAT"]
        APPDATA --> DJM2["DJMMYSETTING.DAT"]
    end
    
    subgraph "Device Targets"
        CDJ["CDJ/XDJ Players"]
        MIXER["DJM Mixers"]
    end
    
    DEV --> CDJ
    MY1 --> CDJ
    MY2 --> CDJ
    DJM --> MIXER
```

**Diagram:** File locations and device contexts for setting files

**Sources:** [src/setting.rs:10-12]()

## Type Hierarchy

All setting files are parsed into the `Setting` struct, which contains a `SettingData` enum that represents the four specific file types:

```mermaid
graph TD
    FILE["*SETTING.DAT File"]
    FILE --> SETTING["Setting struct"]
    SETTING --> HEADER["Header Fields:<br/>len_stringdata<br/>brand<br/>software<br/>version<br/>len_data"]
    SETTING --> DATA["data: SettingData enum"]
    SETTING --> FOOTER["Footer Fields:<br/>checksum<br/>unknown"]
    
    DATA --> VARIANT1["DevSetting<br/>(32 bytes)"]
    DATA --> VARIANT2["MySetting<br/>(40 bytes)"]
    DATA --> VARIANT3["MySetting2<br/>(40 bytes)"]
    DATA --> VARIANT4["DJMMySetting<br/>(52 bytes)"]
    
    VARIANT1 --> DEV_FIELDS["waveform settings<br/>key display format<br/>waveform position"]
    VARIANT2 --> MY_FIELDS["language<br/>LCD brightness<br/>quantize settings<br/>jog ring settings<br/>tempo range<br/>sync/auto cue"]
    VARIANT3 --> MY2_FIELDS["vinyl speed adjust<br/>jog display mode<br/>pad brightness<br/>waveform divisions<br/>beat jump values"]
    VARIANT4 --> DJM_FIELDS["fader curves<br/>headphones settings<br/>MIDI settings<br/>mixer brightness<br/>talk over settings"]
```

**Diagram:** Type hierarchy from Setting struct to specific payload variants

**Sources:** [src/setting.rs:28-77](), [src/setting.rs:157-186]()

## The Four File Types

### Overview Table

| File Name | Enum Variant | Payload Size | Target Device | Purpose |
|-----------|-------------|--------------|---------------|---------|
| `DEVSETTING.DAT` | `SettingData::DevSetting` | 32 bytes | CDJ/XDJ Players | Device-level display and waveform settings |
| `MYSETTING.DAT` | `SettingData::MySetting` | 40 bytes | CDJ/XDJ Players | Primary DJ operation settings (player behavior) |
| `MYSETTING2.DAT` | `SettingData::MySetting2` | 40 bytes | CDJ/XDJ Players | Additional player settings (display and control) |
| `DJMMYSETTING.DAT` | `SettingData::DJMMySetting` | 52 bytes | DJM Mixers | Mixer-specific settings (faders, EQ, MIDI) |

**Sources:** [src/setting.rs:164-174]()

### Brand Field Identifier

Each file type is distinguished by a different `brand` string in the `Setting` struct header:

| File Name | Brand Value | Struct Location |
|-----------|-------------|-----------------|
| `DEVSETTING.DAT` | `"PIONEER DJ"` | [src/setting.rs:44]() |
| `DJMMYSETTING.DAT` | `"PioneerDJ"` | [src/setting.rs:45]() |
| `MYSETTING.DAT` | `"PIONEER"` | [src/setting.rs:46]() |
| `MYSETTING2.DAT` | `"PIONEER"` | [src/setting.rs:47]() |

```mermaid
graph TD
    PARSE["Parse *SETTING.DAT file"]
    PARSE --> READ_BRAND["Read brand field<br/>(offset 4-35)"]
    READ_BRAND --> READ_LEN["Read len_data field<br/>(offset 100-103)"]
    
    READ_LEN --> CHECK1{"len == 32?"}
    READ_LEN --> CHECK2{"len == 52?"}
    READ_LEN --> CHECK3{"len == 40?"}
    
    CHECK1 -->|Yes| DEV["SettingData::DevSetting"]
    CHECK2 -->|Yes| DJM["SettingData::DJMMySetting"]
    CHECK3 -->|Yes| MY_CHECK{"brand == 'PIONEER'?"}
    
    MY_CHECK -->|Check payload| MY1["SettingData::MySetting"]
    MY_CHECK -->|Check payload| MY2["SettingData::MySetting2"]
```

**Diagram:** File type discrimination logic based on brand and payload length

**Sources:** [src/setting.rs:39-56](), [src/setting.rs:164-174]()

## DevSetting (DEVSETTING.DAT)

The `DevSetting` struct stores device-level settings that control waveform display and visual presentation on CDJ/XDJ players.

### Key Settings

| Field Name | Enum Type | Rekordbox Location | Options |
|------------|-----------|-------------------|---------|
| `overview_waveform_type` | `OverviewWaveformType` | Type of the overview Waveform | `FullWaveform`, `HalfWaveform` (default) |
| `waveform_color` | `WaveformColor` | Waveform color | `Blue` (default), `TriBand`, `Rgb` |
| `key_display_format` | `KeyDisplayFormat` | Key display format | `Flat` (default), `Sharp`, `Alphanumeric` |
| `waveform_current_position` | `WaveformCurrentPosition` | Waveform Current Position | `Center` (default), `Left` |

```mermaid
graph LR
    DEVSETTING["DevSetting struct<br/>(32 bytes)"]
    DEVSETTING --> VISUAL["Visual Settings"]
    DEVSETTING --> UNKNOWN["Unknown Fields<br/>(18 bytes)"]
    
    VISUAL --> OVERVIEW["overview_waveform_type:<br/>OverviewWaveformType"]
    VISUAL --> COLOR["waveform_color:<br/>WaveformColor"]
    VISUAL --> KEY["key_display_format:<br/>KeyDisplayFormat"]
    VISUAL --> POSITION["waveform_current_position:<br/>WaveformCurrentPosition"]
```

**Diagram:** DevSetting struct field organization

**Sources:** [src/setting.rs:188-224]()

## MySetting (MYSETTING.DAT)

The `MySetting` struct contains the primary DJ operation settings for player behavior, including playback controls, display options, and performance features.

### Key Settings Categories

```mermaid
graph TD
    MYSETTING["MySetting struct<br/>(40 bytes)"]
    
    MYSETTING --> DISPLAY["Display Settings"]
    MYSETTING --> DJ_SETTINGS["DJ Settings"]
    MYSETTING --> PLAYBACK["Playback Settings"]
    
    DISPLAY --> LANG["language: Language<br/>17 language options"]
    DISPLAY --> LCD["lcd_brightness: LCDBrightness<br/>1-5"]
    DISPLAY --> AIR["on_air_display: OnAirDisplay"]
    DISPLAY --> JOG_RING["jog_ring_brightness<br/>jog_ring_indicator"]
    DISPLAY --> DISC["disc_slot_illumination"]
    
    DJ_SETTINGS --> QUANT["quantize: Quantize<br/>quantize_beat_value"]
    DJ_SETTINGS --> HOTCUE["hotcue_autoload<br/>hotcue_color"]
    DJ_SETTINGS --> NEEDLE["needle_lock: NeedleLock"]
    DJ_SETTINGS --> EJECT["eject_lock: EjectLock"]
    DJ_SETTINGS --> SYNC["sync: Sync"]
    
    PLAYBACK --> CUE["auto_cue: AutoCue<br/>auto_cue_level: AutoCueLevel"]
    PLAYBACK --> TEMPO["tempo_range: TempoRange<br/>master_tempo: MasterTempo"]
    PLAYBACK --> JOG["jog_mode: JogMode"]
    PLAYBACK --> TIME["time_mode: TimeMode"]
    PLAYBACK --> PLAY["play_mode: PlayMode"]
    PLAYBACK --> PHASE["phase_meter: PhaseMeter"]
```

**Diagram:** MySetting field organization by category

**Sources:** [src/setting.rs:288-387]()

### Notable Enums

- **`Language`**: Supports 17 languages including English (default), French, German, Italian, Japanese, Korean, Chinese (Simplified/Traditional), and others ([src/setting.rs:751-811]())
- **`TempoRange`**: `±6%`, `±10%` (default), `±16%`, `WIDE` ([src/setting.rs:600-618]())
- **`AutoCueLevel`**: 8 dB levels from `-78dB` to `-36dB`, plus `Memory` (default) ([src/setting.rs:526-559]())

**Sources:** [src/setting.rs:288-387]()

## MySetting2 (MYSETTING2.DAT)

The `MySetting2` struct contains additional player settings focused on display modes, control sensitivity, and waveform presentation.

### Key Settings

| Field Name | Enum Type | Options | Default |
|------------|-----------|---------|---------|
| `vinyl_speed_adjust` | `VinylSpeedAdjust` | `Touch`, `Release`, `TouchRelease` | `Touch` |
| `jog_display_mode` | `JogDisplayMode` | `Auto`, `Info`, `Simple`, `Artwork` | `Auto` |
| `pad_button_brightness` | `PadButtonBrightness` | `1`-`4` | `3` |
| `jog_lcd_brightness` | `JogLCDBrightness` | `1`-`5` | `3` |
| `waveform_divisions` | `WaveformDivisions` | `TimeScale`, `Phrase` | `Phrase` |
| `waveform` | `Waveform` | `Waveform`, `PhaseMeter` | `Waveform` |
| `beat_jump_beat_value` | `BeatJumpBeatValue` | `1/2` to `64` beats | `16 Beat` |

```mermaid
graph LR
    MYSETTING2["MySetting2 struct<br/>(40 bytes)"]
    
    MYSETTING2 --> CONTROL["Control Settings"]
    MYSETTING2 --> DISPLAY2["Display Settings"]
    MYSETTING2 --> WAVEFORM["Waveform Settings"]
    MYSETTING2 --> UNKNOWN2["Unknown Fields<br/>(33 bytes)"]
    
    CONTROL --> VINYL["vinyl_speed_adjust"]
    CONTROL --> BEAT["beat_jump_beat_value"]
    
    DISPLAY2 --> JOG_DISP["jog_display_mode"]
    DISPLAY2 --> PAD["pad_button_brightness"]
    DISPLAY2 --> JOG_LCD["jog_lcd_brightness"]
    
    WAVEFORM --> DIV["waveform_divisions"]
    WAVEFORM --> TYPE["waveform"]
```

**Diagram:** MySetting2 struct field organization

**Sources:** [src/setting.rs:389-433]()

## DJMMySetting (DJMMYSETTING.DAT)

The `DJMMySetting` struct contains mixer-specific settings for DJM hardware, including fader curves, audio routing, MIDI configuration, and mixer display/indicator brightness.

### Key Settings Categories

```mermaid
graph TD
    DJMMYSETTING["DJMMySetting struct<br/>(52 bytes)"]
    
    DJMMYSETTING --> FADERS["Fader Settings"]
    DJMMYSETTING --> AUDIO["Audio Routing"]
    DJMMYSETTING --> MIDI["MIDI Settings"]
    DJMMYSETTING --> BRIGHTNESS["Brightness Settings"]
    DJMMYSETTING --> UNKNOWN3["Unknown Fields<br/>(39 bytes)"]
    
    FADERS --> CH["channel_fader_curve:<br/>ChannelFaderCurve"]
    FADERS --> CROSS["crossfader_curve:<br/>CrossfaderCurve"]
    FADERS --> LONG["channel_fader_curve_long_fader:<br/>ChannelFaderCurveLongFader"]
    
    AUDIO --> HP["headphones_pre_eq:<br/>HeadphonesPreEQ"]
    AUDIO --> MONO["headphones_mono_split:<br/>HeadphonesMonoSplit"]
    AUDIO --> BEATFX["beat_fx_quantize:<br/>BeatFXQuantize"]
    AUDIO --> MIC["mic_low_cut:<br/>MicLowCut"]
    AUDIO --> TALK["talk_over_mode:<br/>TalkOverMode<br/>talk_over_level:<br/>TalkOverLevel"]
    
    MIDI --> CH_MIDI["midi_channel:<br/>MidiChannel"]
    MIDI --> BTN["midi_button_type:<br/>MidiButtonType"]
    
    BRIGHTNESS --> DISP["display_brightness:<br/>MixerDisplayBrightness"]
    BRIGHTNESS --> IND["indicator_brightness:<br/>MixerIndicatorBrightness"]
```

**Diagram:** DJMMySetting field organization by category

**Sources:** [src/setting.rs:226-286]()

### Fader Curve Options

The mixer settings include sophisticated fader curve controls:

- **`ChannelFaderCurve`**: `SteepTop`, `Linear` (default), `SteepBottom` ([src/setting.rs:972-988]())
- **`CrossfaderCurve`**: `ConstantPower`, `SlowCut`, `FastCut` (default) ([src/setting.rs:990-1008]())
- **`ChannelFaderCurveLongFader`**: `Exponential` (default), `Smooth`, `Linear` ([src/setting.rs:1010-1023]())

### MIDI Configuration

- **`MidiChannel`**: Channels 1-16 (default: 1) ([src/setting.rs:1114-1160]())
- **`MidiButtonType`**: `Toggle` (default), `Trigger` ([src/setting.rs:1162-1171]())

**Sources:** [src/setting.rs:226-286]()

## Default Value Support

All four setting data structs implement the `Default` trait, providing factory default values that match Rekordbox 6.6.1:

```mermaid
graph LR
    DEFAULT_TRAIT["Default trait<br/>implementations"]
    
    DEFAULT_TRAIT --> DEV_DEF["DevSetting::default()"]
    DEFAULT_TRAIT --> MY_DEF["MySetting::default()"]
    DEFAULT_TRAIT --> MY2_DEF["MySetting2::default()"]
    DEFAULT_TRAIT --> DJM_DEF["DJMMySetting::default()"]
    
    SETTING_CLASS["Setting struct"]
    SETTING_CLASS --> DEV_HELPER["Setting::default_devsetting()"]
    SETTING_CLASS --> MY_HELPER["Setting::default_mysetting()"]
    SETTING_CLASS --> MY2_HELPER["Setting::default_mysetting2()"]
    SETTING_CLASS --> DJM_HELPER["Setting::default_djmmysetting()"]
    
    DEV_HELPER --> DEV_DEF
    MY_HELPER --> MY_DEF
    MY2_HELPER --> MY2_DEF
    DJM_HELPER --> DJM_DEF
```

**Diagram:** Default value helper methods on Setting struct

Helper methods on the `Setting` struct create complete setting files with appropriate brand strings:

- `Setting::default_devsetting()` - brand: `"PIONEER DJ"` ([src/setting.rs:91-98]())
- `Setting::default_mysetting()` - brand: `"PIONEER"` ([src/setting.rs:109-116]())
- `Setting::default_mysetting2()` - brand: `"PIONEER"` ([src/setting.rs:118-125]())
- `Setting::default_djmmysetting()` - brand: `"PioneerDJ"` ([src/setting.rs:100-107]())

**Sources:** [src/setting.rs:20-23](), [src/setting.rs:79-126](), [src/setting.rs:212-224](), [src/setting.rs:264-286](), [src/setting.rs:354-387](), [src/setting.rs:418-433]()

## Testing Support

Each file type has dedicated test files that verify parsing of various setting combinations:

| Test File | Purpose | Example Tests |
|-----------|---------|---------------|
| [tests/test_devsetting.rs]() | DevSetting parsing | Waveform color variants, key display formats, current position |
| [tests/test_mysetting.rs]() | MySetting parsing | Language options, tempo ranges, brightness levels, auto cue settings |
| [tests/test_mysetting2.rs]() | MySetting2 parsing | Vinyl speed adjust modes, jog display modes, beat jump values |
| [tests/test_djmmysetting.rs]() | DJMMySetting parsing | Fader curves, MIDI settings, mixer brightness, talk over modes |

**Sources:** [tests/test_devsetting.rs](), [tests/test_mysetting.rs](), [tests/test_mysetting2.rs](), [tests/test_djmmysetting.rs]()

---

# Page: Setting Structure and Validation

# Setting Structure and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/setting.rs](src/setting.rs)
- [tests/test_devsetting.rs](tests/test_devsetting.rs)

</details>



This page documents the binary structure of `*SETTING.DAT` files, including the header format, data section layout, CRC16 checksum validation, and the serialization/deserialization process using binrw. For an overview of the different setting file types and their purposes, see [Setting File Types](#6.1).

## Overview

Setting files follow a consistent binary structure regardless of their type (DEVSETTING, MYSETTING, MYSETTING2, or DJMMYSETTING). Each file consists of:

1. **String Data Section** (96 bytes) - Contains brand, software, and version strings
2. **Data Section** (32-52 bytes) - Contains the actual setting values, varying by file type
3. **Validation Footer** (4 bytes) - CRC16 checksum and unknown field

All setting files use little-endian byte order and are parsed declaratively using the binrw crate.

**Sources:** [src/setting.rs:1-289]()

## Binary File Structure

The following diagram shows the complete binary layout of a setting file:

```mermaid
graph TD
    FILE["Setting File Binary"]
    FILE --> HEADER["Header Section<br/>(104 bytes)"]
    FILE --> DATA["Data Section<br/>(32-52 bytes)"]
    FILE --> FOOTER["Footer<br/>(4 bytes)"]
    
    HEADER --> LEN_STRING["len_stringdata: u32<br/>Always 0x60 (96)"]
    HEADER --> BRAND["brand: NullString<br/>32 bytes padded"]
    HEADER --> SOFTWARE["software: NullString<br/>32 bytes padded<br/>Usually 'rekordbox'"]
    HEADER --> VERSION["version: NullString<br/>32 bytes padded<br/>e.g. '6.6.1'"]
    HEADER --> LEN_DATA["len_data: u32<br/>Size of data section"]
    
    DATA --> VARIANT["SettingData enum<br/>4 possible variants"]
    VARIANT --> DEV["DevSetting<br/>32 bytes"]
    VARIANT --> DJM["DJMMySetting<br/>52 bytes"]
    VARIANT --> MY1["MySetting<br/>40 bytes"]
    VARIANT --> MY2["MySetting2<br/>40 bytes"]
    
    FOOTER --> CRC["checksum: u16<br/>CRC16 XMODEM"]
    FOOTER --> UNK["unknown: u16<br/>Always 0x0000"]
```

**Sources:** [src/setting.rs:28-77]()

## Header Section Structure

The header section is exactly 104 bytes and contains metadata about the setting file:

| Offset | Field | Type | Size | Description |
|--------|-------|------|------|-------------|
| 0x00 | `len_stringdata` | `u32` | 4 bytes | Always `0x60` (96 decimal) |
| 0x04 | `brand` | `NullString` | 32 bytes | "PIONEER DJ", "PioneerDJ", or "PIONEER" |
| 0x24 | `software` | `NullString` | 32 bytes | Always "rekordbox" |
| 0x44 | `version` | `NullString` | 32 bytes | Version string (e.g., "6.6.1") |
| 0x64 | `len_data` | `u32` | 4 bytes | Size of data section (32, 40, or 52) |

The `brand` field value determines which setting file type is being used:

| Brand Value | File Type | Data Section |
|-------------|-----------|--------------|
| `PIONEER DJ` | DEVSETTING.DAT | `DevSetting` (32 bytes) |
| `PioneerDJ` | DJMMYSETTING.DAT | `DJMMySetting` (52 bytes) |
| `PIONEER` | MYSETTING.DAT | `MySetting` (40 bytes) |
| `PIONEER` | MYSETTING2.DAT | `MySetting2` (40 bytes) |

Note that MYSETTING and MYSETTING2 use the same brand value but are distinguished by the file name and data structure.

**Sources:** [src/setting.rs:28-77](), [src/setting.rs:39-55]()

## Setting Struct Implementation

The `Setting` struct is defined with binrw attributes for declarative parsing:

```mermaid
graph LR
    SETTING["Setting struct"]
    SETTING --> ATTRS["Attributes"]
    SETTING --> FIELDS["Fields"]
    SETTING --> METHODS["Methods"]
    
    ATTRS --> BINRW["#[binrw]<br/>Enable binary parsing"]
    ATTRS --> ENDIAN["#[brw(little)]<br/>Little-endian"]
    ATTRS --> IMPORT["#[bw(import(no_checksum: bool))]<br/>Skip checksum when testing"]
    
    FIELDS --> TEMP["Temporary fields<br/>#[br(temp)]"]
    FIELDS --> CALC["Calculated fields<br/>#[bw(calc = ...)]"]
    FIELDS --> ASSERT["Validated fields<br/>#[br(assert(...))]"]
    
    METHODS --> CALC_CRC["calculate_checksum()<br/>Compute CRC16"]
    METHODS --> DEFAULTS["default_devsetting()<br/>default_mysetting()<br/>default_mysetting2()<br/>default_djmmysetting()"]
```

The struct uses several binrw attributes for validation and calculation:

- **Temporary fields** (`#[br(temp)]`): Read during parsing but not stored in the struct
- **Calculated fields** (`#[bw(calc = ...)]`): Computed during serialization
- **Assertions** (`#[br(assert(...))]`): Validation that fails parsing if conditions aren't met

**Sources:** [src/setting.rs:28-77](), [src/setting.rs:79-126]()

## Data Section and SettingData Enum

The data section immediately follows the header at offset 104 (0x68). The `SettingData` enum dispatches to the correct struct variant based on the `len_data` field:

```mermaid
graph TD
    ENUM["SettingData enum<br/>#[br(import(len: u32))]"]
    ENUM --> DISPATCH["Variant selection<br/>based on len parameter"]
    
    DISPATCH -->|"len == 32"| DEV["DevSetting<br/>offset 0x68-0x87<br/>32 bytes"]
    DISPATCH -->|"len == 52"| DJM["DJMMySetting<br/>offset 0x68-0x9B<br/>52 bytes"]
    DISPATCH -->|"len == 40"| MY["MySetting<br/>offset 0x68-0x8F<br/>40 bytes"]
    DISPATCH -->|"len == 40"| MY2["MySetting2<br/>offset 0x68-0x8F<br/>40 bytes"]
    
    DEV --> DEVFIELDS["5 settings +<br/>3 unknown fields"]
    DJM --> DJMFIELDS["13 settings +<br/>2 unknown fields"]
    MY --> MYFIELDS["22 settings +<br/>6 unknown fields"]
    MY2 --> MY2FIELDS["8 settings +<br/>3 unknown fields"]
```

The `SettingData` enum implementation includes a `size()` method that returns the expected byte count for each variant:

**Sources:** [src/setting.rs:157-186](), [src/setting.rs:188-433]()

## CRC16 Checksum Validation

The checksum uses the CRC16 XMODEM algorithm and is calculated differently depending on the file type:

```mermaid
graph TB
    START["Checksum Calculation"]
    START --> TYPE{"File Type?"}
    
    TYPE -->|"DJMMYSETTING"| DJM_CALC["Calculate over ALL bytes<br/>from offset 0x00 to end-4"]
    TYPE -->|"Other types"| OTHER_CALC["Calculate over DATA section<br/>from offset 0x68 (104) to end-4"]
    
    DJM_CALC --> DJM_RANGE["Range: [0..len-4]<br/>Includes header + data"]
    OTHER_CALC --> OTHER_RANGE["Range: [104..len-4]<br/>Only data section"]
    
    DJM_RANGE --> CRC["CRC16::XMODEM::calculate()"]
    OTHER_RANGE --> CRC
    
    CRC --> RESULT["16-bit checksum<br/>Written at offset len-4"]
```

The implementation in `calculate_checksum()` method:

1. Serializes the entire struct to a temporary buffer (with `no_checksum = true`)
2. Determines the start offset based on the data variant
3. Calculates CRC16 over the range `[start..end-4]`
4. Returns the 16-bit checksum value

This approach is inefficient as it requires serializing twice, but is necessary due to the circular dependency between the checksum field and the data it validates.

**Sources:** [src/setting.rs:132-155](), [src/setting.rs:63-71](), [src/setting.rs:143-154]()

## Serialization with binrw

The following diagram shows the binrw parsing and serialization flow:

```mermaid
graph LR
    subgraph "Reading (Deserialization)"
        FILE_R["*.DAT file<br/>on disk"]
        CURSOR_R["Cursor<&[u8]>"]
        READ["Setting::read()<br/>binrw"]
        STRUCT_R["Setting struct<br/>in memory"]
        
        FILE_R --> CURSOR_R
        CURSOR_R --> READ
        READ --> STRUCT_R
    end
    
    subgraph "Writing (Serialization)"
        STRUCT_W["Setting struct<br/>in memory"]
        WRITE["Setting::write_options()<br/>with (no_checksum,) param"]
        CURSOR_W["Cursor<Vec<u8>>"]
        FILE_W["*.DAT file<br/>on disk"]
        
        STRUCT_W --> WRITE
        WRITE --> CURSOR_W
        CURSOR_W --> FILE_W
    end
    
    subgraph "Validation"
        STRUCT_R --> ASSERT["Assertion checks<br/>len_stringdata == 0x60<br/>unknown == 0"]
        STRUCT_R --> SIZE["Size validation<br/>len matches variant"]
    end
```

### Reading Example

The test files demonstrate the reading process:

```rust
let data = include_bytes!("../data/complete_export/empty/PIONEER/DEVSETTING.DAT");
let mut reader = Cursor::new(data);
let setting = Setting::read(&mut reader).expect("failed to parse setting file");

match setting.data {
    SettingData::DevSetting(dev_setting) => {
        // Access dev_setting fields
    },
    _ => panic!("Wrong setting type"),
}
```

### Writing Example

When writing, the checksum can be optionally skipped using the `no_checksum` import parameter:

```rust
let mut data = Vec::<u8>::with_capacity(156);
let mut writer = Cursor::new(&mut data);

// Write with checksum
setting.write_options(&mut writer, Endian::Little, (false,))
    .expect("failed to write");

// Write without checksum (for testing)
setting.write_options(&mut writer, Endian::Little, (true,))
    .expect("failed to write");
```

**Sources:** [tests/test_devsetting.rs:9-24](), [src/setting.rs:139-142]()

## Validation and Assertions

The structs include multiple compile-time and runtime validations:

| Validation Type | Location | Purpose |
|----------------|----------|---------|
| `len_stringdata == 0x60` | Header | Ensures string section is exactly 96 bytes |
| `unknown == 0` | Footer | Validates footer padding is zero |
| `len_data` matches variant | SettingData | Pre-assertion ensures correct variant selection |
| `brand.len() <= 31` | Header | Ensures null-terminated string fits in 32 bytes |
| `unknown` fields | All structs | Various unknown fields must match expected values |

The `DevSetting`, `MySetting`, `MySetting2`, and `DJMMySetting` structs all contain unknown fields with assertions that validate fixed byte patterns. These patterns are used to detect file corruption:

**Sources:** [src/setting.rs:35-76](), [src/setting.rs:164-174](), [src/setting.rs:194-209](), [src/setting.rs:232-261](), [src/setting.rs:294-351](), [src/setting.rs:405-415]()

## Default Values

Each setting struct implements the `Default` trait with values matching Rekordbox 6.6.1 defaults. The `Setting` struct provides convenience constructors for creating default instances:

| Method | Creates | Brand Value |
|--------|---------|-------------|
| `Setting::default_devsetting()` | DEVSETTING.DAT | "PIONEER DJ" |
| `Setting::default_djmmysetting()` | DJMMYSETTING.DAT | "PioneerDJ" |
| `Setting::default_mysetting()` | MYSETTING.DAT | "PIONEER" |
| `Setting::default_mysetting2()` | MYSETTING2.DAT | "PIONEER" |

These methods construct a `Setting` with:
- Software: "rekordbox"
- Version: "6.6.1"
- Appropriate brand string
- Default-initialized data section

**Sources:** [src/setting.rs:79-126](), [src/setting.rs:212-224](), [src/setting.rs:264-286](), [src/setting.rs:354-387](), [src/setting.rs:418-433]()

## Error Handling

Parsing failures occur when:

1. **Assertion failures**: Invalid magic numbers, wrong lengths, or unexpected unknown field values
2. **Size mismatches**: `len_data` doesn't match any known variant size
3. **Checksum validation failures**: The calculated CRC16 doesn't match the stored checksum (manual verification required, not automatic)
4. **String length violations**: Brand, software, or version strings exceed 31 characters

The binrw crate propagates these errors as `binrw::Error` types, which contain detailed information about the parsing failure location and expected values.

**Sources:** [src/setting.rs:28-77](), [src/setting.rs:157-186]()

## Memory Layout

The complete file layout with byte offsets:

```mermaid
graph TD
    subgraph "File Structure (Total: 140-160 bytes)"
        OFF0["0x00-0x03: len_stringdata (u32)<br/>Value: 0x00000060"]
        OFF4["0x04-0x23: brand (NullString)<br/>32 bytes, null-terminated"]
        OFF36["0x24-0x43: software (NullString)<br/>32 bytes, null-terminated"]
        OFF68["0x44-0x63: version (NullString)<br/>32 bytes, null-terminated"]
        OFF100["0x64-0x67: len_data (u32)<br/>Value: 32, 40, or 52"]
        OFF104["0x68-0x87/0x8F/0x9B: data<br/>32/40/52 bytes depending on type"]
        OFFEND["0x88/0x90/0x9C: checksum (u16)<br/>CRC16 XMODEM"]
        OFFEND2["0x8A/0x92/0x9E: unknown (u16)<br/>Value: 0x0000"]
    end
```

The exact total file size depends on the setting type:
- **DEVSETTING.DAT**: 140 bytes (104 + 32 + 4)
- **MYSETTING.DAT**: 148 bytes (104 + 40 + 4)
- **MYSETTING2.DAT**: 148 bytes (104 + 40 + 4)
- **DJMMYSETTING.DAT**: 160 bytes (104 + 52 + 4)

**Sources:** [src/setting.rs:28-77](), [src/setting.rs:177-185]()

---

# Page: XML Format

# XML Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codespellignore](.codespellignore)
- [.gitlint](.gitlint)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.sourceheaders.toml](.sourceheaders.toml)
- [data/xml/database.xml](data/xml/database.xml)
- [src/xml.rs](src/xml.rs)
- [tests/tests_xml.rs.in](tests/tests_xml.rs.in)

</details>



## Purpose and Scope

This document covers the Rekordbox XML export format, a text-based format for sharing playlists. The XML format includes track metadata and hierarchical playlist structures. Unlike the binary formats (PDB for database tables, ANLZ for analysis data, and SETTING for configuration), XML is human-readable and primarily used for playlist import/export between systems.

For binary database format documentation, see [PDB Database Format](#4). For track analysis data, see [ANLZ Analysis Format](#5).

**Sources:** [src/xml.rs:9-17]()

## File Structure and Root Element

The XML format uses a hierarchical structure with `<DJ_PLAYLISTS>` as the root element. The structure contains three main sections: product information, track collection, and playlist hierarchy.

```mermaid
graph TD
    Root["Document<br/>(DJ_PLAYLISTS)"]
    Root --> Product["Product<br/>Software Info"]
    Root --> Collection["Collection<br/>Track Metadata"]
    Root --> Playlists["Playlists<br/>Tree Structure"]
    
    Collection --> Track1["Track"]
    Collection --> Track2["Track"]
    Collection --> TrackN["Track..."]
    
    Track1 --> Tempo["Tempo[]<br/>Beatgrid Points"]
    Track1 --> PositionMark["PositionMark[]<br/>Cues & Loops"]
    
    Playlists --> RootNode["PlaylistFolderNode<br/>(ROOT)"]
    RootNode --> Node1["PlaylistGenericNode"]
    RootNode --> Node2["PlaylistGenericNode"]
    
    Node1 --> Folder["PlaylistFolderNode<br/>(Type=0)"]
    Node2 --> PlaylistNode["PlaylistPlaylistNode<br/>(Type=1)"]
    
    PlaylistNode --> PlaylistTrack["PlaylistTrack[]<br/>Track References"]
```

**Sources:** [src/xml.rs:22-37](), [data/xml/database.xml:1-78]()

### Document Struct

The `Document` struct represents the root `<DJ_PLAYLISTS>` element:

| Field | Type | XML Attribute | Description |
|-------|------|--------------|-------------|
| `version` | `String` | `@Version` | Format version (typically "1.0.0") |
| `product` | `Product` | `PRODUCT` | Software metadata |
| `collection` | `Collection` | `COLLECTION` | Track collection |
| `playlists` | `Playlists` | `PLAYLISTS` | Playlist tree structure |

**Sources:** [src/xml.rs:23-37]()

## Product Information

The `Product` struct contains metadata about the software that generated the XML file:

| Field | Type | XML Attribute | Description |
|-------|------|--------------|-------------|
| `name` | `String` | `@Name` | Product name (e.g., "rekordbox") |
| `version` | `String` | `@Version` | Software version |
| `company` | `String` | `@Company` | Company name (e.g., "Pioneer DJ") |

**Example:**
```xml
<PRODUCT Name="rekordbox" Version="5.8.6" Company="Pioneer DJ"/>
```

**Sources:** [src/xml.rs:39-52](), [data/xml/database.xml:3]()

## Collection and Track Metadata

### Collection Struct

The `Collection` struct contains all tracks in the library:

| Field | Type | XML Attribute | Description |
|-------|------|--------------|-------------|
| `entries` | `i32` | `@Entries` | Number of tracks |
| `track` | `Vec<Track>` | `TRACK` | Track list |

**Sources:** [src/xml.rs:55-62]()

### Track Struct

The `Track` struct contains comprehensive track metadata. Location is the only required field:

```mermaid
graph LR
    Track["Track Struct"]
    
    Track --> Identity["Identity<br/>trackid (required)<br/>name, artist, composer"]
    Track --> Album["Album Info<br/>album, year<br/>discnumber, tracknumber"]
    Track --> Audio["Audio Properties<br/>kind, size, totaltime<br/>bitrate, samplerate"]
    Track --> Analysis["DJ Analysis<br/>averagebpm, tonality<br/>colour, rating"]
    Track --> Meta["Metadata<br/>genre, grouping, label<br/>mix, remixer, comments"]
    Track --> History["History<br/>dateadded, datemodified<br/>lastplayed, playcount"]
    Track --> Location["Location (required)<br/>File path (URI)"]
    Track --> Children["Child Elements<br/>tempos[], position_marks[]"]
```

**Sources:** [src/xml.rs:65-174]()

#### Track Fields

| Field | Type | XML Attribute | Unit/Format | Required | Description |
|-------|------|--------------|-------------|----------|-------------|
| `trackid` | `i32` | `@TrackID` | - | Yes | Track identifier |
| `name` | `Option<String>` | `@Name` | - | No | Track title |
| `artist` | `Option<String>` | `@Artist` | - | No | Artist name |
| `composer` | `Option<String>` | `@Composer` | - | No | Composer/Producer |
| `album` | `Option<String>` | `@Album` | - | No | Album name |
| `grouping` | `Option<String>` | `@Grouping` | - | No | Group name |
| `genre` | `Option<String>` | `@Genre` | - | No | Genre |
| `kind` | `Option<String>` | `@Kind` | - | No | File type (e.g., "MP3 File") |
| `size` | `Option<i64>` | `@Size` | Octets | No | File size in bytes |
| `totaltime` | `Option<f64>` | `@TotalTime` | Seconds | No | Track duration |
| `discnumber` | `Option<i32>` | `@DiscNumber` | - | No | Disc number |
| `tracknumber` | `Option<i32>` | `@TrackNumber` | - | No | Track number |
| `year` | `Option<i32>` | `@Year` | - | No | Release year |
| `averagebpm` | `Option<f64>` | `@AverageBpm` | BPM | No | Average BPM |
| `datemodified` | `Option<NaiveDate>` | `@DateModified` | yyyy-mm-dd | No | Last modified date |
| `dateadded` | `Option<NaiveDate>` | `@DateAdded` | yyyy-mm-dd | No | Date added |
| `bitrate` | `Option<i32>` | `@BitRate` | Kbps | No | Encoding bitrate |
| `samplerate` | `Option<f64>` | `@SampleRate` | Hz | No | Sample rate |
| `comments` | `Option<String>` | `@Comments` | - | No | User comments |
| `playcount` | `Option<i32>` | `@PlayCount` | - | No | Play count |
| `lastplayed` | `Option<NaiveDate>` | `@LastPlayed` | yyyy-mm-dd | No | Last played date |
| `rating` | `Option<i32>` | `@Rating` | 0-255 | No | Star rating (see below) |
| `location` | `String` | `@Location` | URI | Yes | File location |
| `remixer` | `Option<String>` | `@Remixer` | - | No | Remixer name |
| `tonality` | `Option<String>` | `@Tonality` | - | No | Musical key |
| `label` | `Option<String>` | `@Label` | - | No | Record label |
| `mix` | `Option<String>` | `@Mix` | - | No | Mix name |
| `colour` | `Option<String>` | `@Colour` | RGB | No | Track color (see below) |

**Rating Values:**
- 0 stars: `0`
- 1 star: `51`
- 2 stars: `102`
- 3 stars: `153`
- 4 stars: `204`
- 5 stars: `255`

**Color Values (RGB format):**
- Rose: `0xFF007F`
- Red: `0xFF0000`
- Orange: `0xFFA500`
- Lemon: `0xFFFF00`
- Green: `0x00FF00`
- Turquoise: `0x25FDE9`
- Blue: `0x0000FF`
- Violet: `0x660099`

**Sources:** [src/xml.rs:65-174](), [data/xml/database.xml:5-61]()

### Tempo Elements

The `Tempo` struct represents beatgrid information. Multiple `TEMPO` elements can exist per track:

| Field | Type | XML Attribute | Unit | Description |
|-------|------|--------------|------|-------------|
| `inizio` | `f64` | `@Inizio` | Seconds | Start position of beatgrid |
| `bpm` | `f64` | `@Bpm` | BPM | Tempo value |
| `metro` | `String` | `@Metro` | - | Musical meter (e.g., "4/4", "3/4") |
| `battito` | `i32` | `@Battito` | - | Beat number in bar (1-4 for 4/4) |

**Example:**
```xml
<TEMPO Inizio="0.025" Bpm="128.00" Metro="4/4" Battito="1"/>
<TEMPO Inizio="48.026" Bpm="120.00" Metro="4/4" Battito="1"/>
```

**Sources:** [src/xml.rs:189-207](), [data/xml/database.xml:35,47-56]()

### PositionMark Elements

The `PositionMark` struct represents cue points, loops, and other markers:

| Field | Type | XML Attribute | Unit | Description |
|-------|------|--------------|------|-------------|
| `name` | `String` | `@Name` | - | Marker name |
| `mark_type` | `i32` | `@Type` | - | Marker type (see below) |
| `start` | `f64` | `@Start` | Seconds | Start position |
| `end` | `Option<f64>` | `@End` | Seconds | End position (for loops) |
| `num` | `i32` | `@Num` | - | Marker identifier |

**Marker Types:**
- `0`: Cue
- `1`: Fade-In
- `2`: Fade-Out
- `3`: Load
- `4`: Loop

**Marker Numbers:**
- Hot Cues A, B, C: `0`, `1`, `2`
- Memory Cue: `-1`

**Example:**
```xml
<POSITION_MARK Name="" Type="0" Start="0.025" Num="-1"/>
<POSITION_MARK Name="Hot Cue A" Type="0" Start="15.025" Num="0"/>
```

**Sources:** [src/xml.rs:210-232](), [data/xml/database.xml:36-40,57-60]()

## Playlist Structure

The playlist system uses a hierarchical tree structure where nodes can be either folders or playlists.

```mermaid
graph TD
    Playlists["Playlists Struct"]
    Playlists --> RootNode["PlaylistFolderNode<br/>(ROOT)"]
    
    RootNode --> GenNode1["PlaylistGenericNode"]
    RootNode --> GenNode2["PlaylistGenericNode"]
    
    GenNode1 -->|"Type=0"| Folder["PlaylistFolderNode<br/>@Name, @Count<br/>nodes: Vec"]
    GenNode2 -->|"Type=1"| Playlist["PlaylistPlaylistNode<br/>@Name, @Entries, @KeyType<br/>tracks: Vec"]
    
    Folder --> SubNodes["NODE[]<br/>Recursive structure"]
    Playlist --> Tracks["TRACK[]<br/>PlaylistTrack"]
    
    Tracks --> TrackKey["PlaylistTrack<br/>@Key: i32"]
```

**Sources:** [src/xml.rs:234-446]()

### Playlists Struct

The `Playlists` wrapper contains the root node:

| Field | Type | XML Element | Description |
|-------|------|------------|-------------|
| `node` | `PlaylistFolderNode` | `NODE` | Root folder node |

**Sources:** [src/xml.rs:234-238]()

### PlaylistGenericNode Enum

The `PlaylistGenericNode` enum represents either a folder or a playlist, distinguished by the `@Type` attribute:

```rust
#[serde(tag = "@Type")]
enum PlaylistGenericNode {
    #[serde(rename = "0")]
    Folder(PlaylistFolderNode),
    #[serde(rename = "1")]
    Playlist(PlaylistPlaylistNode),
}
```

**Sources:** [src/xml.rs:240-247]()

### PlaylistFolderNode Struct

Represents a folder node (`Type="0"`):

| Field | Type | XML Attribute | Description |
|-------|------|--------------|-------------|
| `name` | `String` | `@Name` | Folder name |
| `nodes` | `Vec<PlaylistGenericNode>` | `NODE` | Child nodes |

The `@Count` attribute is computed during serialization as `nodes.len()`.

**Example:**
```xml
<NODE Type="0" Name="ROOT" Count="2">
  <NODE Name="Folder" Type="0" Count="1">
    <NODE Name="Sub Playlist" Type="1" KeyType="0" Entries="2">
      ...
    </NODE>
  </NODE>
  ...
</NODE>
```

**Sources:** [src/xml.rs:361-399](), [data/xml/database.xml:64-76]()

### PlaylistPlaylistNode Struct

Represents a playlist node (`Type="1"`):

| Field | Type | XML Attribute | Description |
|-------|------|--------------|-------------|
| `name` | `String` | `@Name` | Playlist name |
| `keytype` | `String` | `@KeyType` | ID type: "0" (TrackID) or "1" (Location) |
| `tracks` | `Vec<PlaylistTrack>` | `TRACK` | Track references |

The `@Entries` attribute is computed during serialization as `tracks.len()`.

**Sources:** [src/xml.rs:401-446]()

### PlaylistTrack Struct

References a track from the collection:

| Field | Type | XML Attribute | Description |
|-------|------|--------------|-------------|
| `key` | `i32` | `@Key` | Track identifier (TrackID or Location based on KeyType) |

**Example:**
```xml
<NODE Name="Playlist1" Type="1" KeyType="0" Entries="2">
  <TRACK Key="5"/>
  <TRACK Key="6"/>
</NODE>
```

**Sources:** [src/xml.rs:448-454](), [data/xml/database.xml:71-74]()

## Parsing Implementation

The XML module uses the `quick-xml` crate with `serde` for declarative parsing and serialization.

```mermaid
graph LR
    XMLFile["XML File<br/>(String)"]
    XMLFile -->|"quick_xml::de::from_str"| Document["Document Struct"]
    Document -->|"quick_xml::se::to_string"| SerXML["Serialized XML<br/>(String)"]
    
    Document --> CustomDeser["Custom Deserializer<br/>PlaylistGenericNode"]
    Document --> CustomSer["Custom Serializer<br/>PlaylistFolderNode<br/>PlaylistPlaylistNode"]
    
    CustomSer -->|"computes"| Count["@Count attribute<br/>nodes.len()"]
    CustomSer -->|"computes"| Entries["@Entries attribute<br/>tracks.len()"]
```

**Sources:** [src/xml.rs:9-21](), [tests/tests_xml.rs.in:3-10]()

### Dependencies

The module imports:

| Import | Purpose |
|--------|---------|
| `serde::{Deserialize, Serialize}` | Attribute macros for struct serialization |
| `quick_xml::de::from_str` | XML deserialization |
| `quick_xml::se::to_string` | XML serialization |

**Sources:** [src/xml.rs:19-20]()

### Custom Deserialization

The `PlaylistGenericNode` enum implements a custom `Deserialize` implementation to handle the tagged union based on the `@Type` attribute:

```mermaid
graph TD
    Deser["PlaylistGenericNodeVisitor::visit_map"]
    Deser --> Type["Read @Type attribute"]
    
    Type -->|"Type=0"| Folder["Parse as Folder"]
    Type -->|"Type=1"| Playlist["Parse as Playlist"]
    
    Folder --> FolderFields["Read @Name, @Count"]
    FolderFields --> FolderNodes["Deserialize NODE[] children<br/>using MapAccessDeserializer"]
    FolderNodes --> FolderResult["PlaylistGenericNode::Folder"]
    
    Playlist --> PlaylistFields["Read @Name, @Entries, @KeyType"]
    PlaylistFields --> PlaylistTracks["Deserialize TRACK[] children<br/>using MapAccessDeserializer"]
    PlaylistTracks --> PlaylistResult["PlaylistGenericNode::Playlist"]
```

The implementation reads attributes first, then determines the type, and finally deserializes the remaining content using `MapAccessDeserializer`. This approach allows recursive parsing of nested playlist structures.

**Sources:** [src/xml.rs:249-359]()

### Custom Serialization

The `PlaylistFolderNode` and `PlaylistPlaylistNode` structs implement custom `Serialize` to compute the `@Count` and `@Entries` attributes automatically:

- `PlaylistFolderNode::serialize`: Creates a temporary struct with `count: self.nodes.len()`
- `PlaylistPlaylistNode::serialize`: Creates a temporary struct with `entries: self.tracks.len()`

This ensures that the count attributes always match the actual number of children, avoiding manual synchronization.

**Sources:** [src/xml.rs:373-399,416-445]()

## Testing

The XML module includes roundtrip tests to ensure serialization/deserialization fidelity:

```rust
let original_data = include_str!("path/to/file.xml");
let document: Document = quick_xml::de::from_str(original_data)?;
let serialized_data = quick_xml::se::to_string(&document)?;
let document_after_roundtrip: Document = quick_xml::de::from_str(&serialized_data)?;
assert_eq!(document, document_after_roundtrip);
```

Test data is located in [data/xml/]() and automatically generated into tests via [tests/tests_xml.rs.in:3-10]().

**Sources:** [tests/tests_xml.rs.in:1-10](), [data/xml/database.xml:1-78]()

## External References

The XML format is documented by Pioneer DJ:
- Official developer page: https://rekordbox.com/en/support/developer/
- Format specification PDF: https://cdn.rekordbox.com/files/20200410160904/xml_format_list.pdf

**Sources:** [src/xml.rs:15-17]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [data/pdb/num_rows/export.pdb](data/pdb/num_rows/export.pdb)
- [src/main.rs](src/main.rs)
- [tests/test_pdb_num_rows.rs](tests/test_pdb_num_rows.rs)

</details>



## Purpose and Scope

The Command-Line Interface (CLI) provides a standalone binary tool for inspecting Pioneer Rekordbox device exports from the terminal. This page documents the implementation details of the CLI tool itself, including its architecture, command structure, and integration with the rekordcrate library.

For detailed documentation of individual CLI commands and their usage, see [CLI Commands Reference](#8.1). For practical examples of using the CLI, see [CLI Examples](#8.2). For information about using rekordcrate as a library rather than a CLI tool, see [API Reference](#9).

## CLI Architecture and Feature Gating

The rekordcrate CLI is implemented as an optional, feature-gated binary. This design allows users to depend on rekordcrate as a library without pulling in CLI-specific dependencies.

### Feature Configuration

The CLI functionality is controlled by the `cli` Cargo feature, which conditionally includes the `clap` dependency for command-line argument parsing:

| Feature | Dependencies | Default | Purpose |
|---------|-------------|---------|---------|
| `cli` | `clap` (version 4.5) | Enabled | Activates CLI binary compilation |

The binary target is configured to require the `cli` feature at [Cargo.toml:35-37](), ensuring it only compiles when the feature is active. The `clap` dependency is marked as optional at [Cargo.toml:18]() and only included when the feature is enabled.

```mermaid
graph TB
    subgraph "Feature-Gated Build"
        DEFAULT["default feature"]
        CLI_FEATURE["cli feature"]
        CLAP_DEP["clap dependency<br/>(optional)"]
        
        DEFAULT -->|enables| CLI_FEATURE
        CLI_FEATURE -->|activates| CLAP_DEP
    end
    
    subgraph "Build Outputs"
        LIB["rekordcrate library<br/>(always built)"]
        BIN["rekordcrate binary<br/>(required-features = cli)"]
    end
    
    CLI_FEATURE -.->|enables compilation of| BIN
    LIB -.->|used by| BIN
    
    subgraph "Dependencies"
        BINRW["binrw<br/>(binary parsing)"]
        QUICKXML["quick-xml<br/>(XML parsing)"]
        SERDE["serde<br/>(serialization)"]
    end
    
    LIB --> BINRW
    LIB --> QUICKXML
    LIB --> SERDE
    BIN --> CLAP_DEP
```

**CLI Feature Gating Architecture**

Sources: [Cargo.toml:18](), [Cargo.toml:31-37](), [Cargo.lock:150-157]()

## CLI Structure and Command Dispatch

The CLI implementation follows a standard Rust command-line application pattern using `clap`'s derive macros for declarative argument parsing.

### Core CLI Types

The CLI is built around two primary types defined at [src/main.rs:17-60]():

1. **`Cli` struct**: The top-level command parser that contains metadata (author, version, about text) and delegates to subcommands
2. **`Commands` enum**: Defines all available subcommands with their arguments

```mermaid
graph TB
    subgraph "CLI Entry Point"
        MAIN["main()<br/>[src/main.rs:222-238]"]
        CLI_STRUCT["Cli struct<br/>#[derive(Parser)]<br/>[src/main.rs:17-23]"]
        PARSE["Cli::parse()"]
    end
    
    subgraph "Command Routing"
        COMMANDS_ENUM["Commands enum<br/>#[derive(Subcommand)]<br/>[src/main.rs:25-60]"]
        MATCH["match cli.command"]
    end
    
    subgraph "Command Implementations"
        LIST_PL["list_playlists(path)<br/>[src/main.rs:62-129]"]
        DUMP_PDB["dump_pdb(path, typ)<br/>[src/main.rs:139-167]"]
        DUMP_ANLZ["dump_anlz(path)<br/>[src/main.rs:131-137]"]
        DUMP_SETTING["dump_setting(path)<br/>[src/main.rs:169-176]"]
        DUMP_XML["dump_xml(path)<br/>[src/main.rs:178-185]"]
        GUESS_TYPE["guess_db_type(path, db_type)<br/>[src/main.rs:187-220]"]
    end
    
    subgraph "Library Modules"
        PDB_MOD["pdb::Header<br/>pdb::DatabaseType"]
        ANLZ_MOD["anlz::ANLZ"]
        SETTING_MOD["setting::Setting"]
        XML_MOD["xml::Document"]
    end
    
    MAIN --> CLI_STRUCT
    CLI_STRUCT --> PARSE
    PARSE --> COMMANDS_ENUM
    COMMANDS_ENUM --> MATCH
    
    MATCH -->|"ListPlaylists"| LIST_PL
    MATCH -->|"DumpPDB"| DUMP_PDB
    MATCH -->|"DumpANLZ"| DUMP_ANLZ
    MATCH -->|"DumpSetting"| DUMP_SETTING
    MATCH -->|"DumpXML"| DUMP_XML
    
    DUMP_PDB --> GUESS_TYPE
    
    LIST_PL --> PDB_MOD
    DUMP_PDB --> PDB_MOD
    DUMP_ANLZ --> ANLZ_MOD
    DUMP_SETTING --> SETTING_MOD
    DUMP_XML --> XML_MOD
```

**CLI Command Dispatch Flow**

Sources: [src/main.rs:17-60](), [src/main.rs:222-238]()

### Commands Enum Variants

Each variant in the `Commands` enum represents a CLI subcommand with its specific arguments:

| Command | Variant | Primary Argument | Optional Arguments | Purpose |
|---------|---------|------------------|-------------------|---------|
| `list-playlists` | `ListPlaylists` | `path: PathBuf` | None | Display playlist tree structure |
| `dump-anlz` | `DumpANLZ` | `path: PathBuf` | None | Parse and display analysis file |
| `dump-pdb` | `DumpPDB` | `path: PathBuf` | `db_type: Option<String>` | Parse and display database file |
| `dump-setting` | `DumpSetting` | `path: PathBuf` | None | Parse and display settings file |
| `dump-xml` | `DumpXML` | `path: PathBuf` | None | Parse and display XML file |

Sources: [src/main.rs:25-60]()

## Command Implementation Details

Each CLI command is implemented as a separate function that takes command-specific arguments and returns a `rekordcrate::Result<()>`. The functions follow a consistent pattern: open the file, parse using the appropriate library module, and print the results.

### Database Type Detection

The `guess_db_type()` function at [src/main.rs:187-220]() implements intelligent database type detection for PDB files. It combines explicit user input with filename-based heuristics:

```mermaid
graph TD
    START["guess_db_type(path, db_type)"]
    
    CLI_TYPE{"CLI arg<br/>db_type?"}
    FILE_NAME{"Extract<br/>file name"}
    FILE_CHECK{"File name<br/>matches?"}
    
    PLAIN_CLI["db_type_cli = Plain"]
    EXT_CLI["db_type_cli = Ext"]
    NO_CLI["db_type_cli = None"]
    
    PLAIN_FILE["db_type_file = Plain<br/>(export.pdb)"]
    EXT_FILE["db_type_file = Ext<br/>(exportExt.pdb)"]
    NO_FILE["db_type_file = None"]
    
    COMBINE{"Combine<br/>cli + file"}
    ERROR_NONE["Error:<br/>Cannot determine type"]
    USE_GUESS["Use single<br/>determined type"]
    MATCH_OK["Both match:<br/>Use type"]
    WARN_MISMATCH["Warning: Types differ<br/>Use CLI override"]
    
    RETURN["Return DatabaseType"]
    
    START --> CLI_TYPE
    CLI_TYPE -->|"plain"| PLAIN_CLI
    CLI_TYPE -->|"ext"| EXT_CLI
    CLI_TYPE -->|None| NO_CLI
    
    START --> FILE_NAME
    FILE_NAME --> FILE_CHECK
    FILE_CHECK -->|"export.pdb"| PLAIN_FILE
    FILE_CHECK -->|"exportExt.pdb"| EXT_FILE
    FILE_CHECK -->|other| NO_FILE
    
    PLAIN_CLI --> COMBINE
    EXT_CLI --> COMBINE
    NO_CLI --> COMBINE
    PLAIN_FILE --> COMBINE
    EXT_FILE --> COMBINE
    NO_FILE --> COMBINE
    
    COMBINE -->|"None + None"| ERROR_NONE
    COMBINE -->|"None + Some or Some + None"| USE_GUESS
    COMBINE -->|"Same types"| MATCH_OK
    COMBINE -->|"Different types"| WARN_MISMATCH
    
    ERROR_NONE --> RETURN
    USE_GUESS --> RETURN
    MATCH_OK --> RETURN
    WARN_MISMATCH --> RETURN
```

**Database Type Detection Logic**

The function supports three scenarios:
1. **Explicit specification**: User provides `--db-type` flag with value "plain" or "ext"
2. **Filename inference**: Detects "export.pdb" (Plain) or "exportExt.pdb" (Ext) automatically
3. **Conflict resolution**: If both are provided, uses CLI argument but warns if mismatch detected

Sources: [src/main.rs:187-220]()

### list-playlists Command

The `list_playlists()` function at [src/main.rs:62-129]() implements specialized logic for displaying playlist hierarchies as a tree:

```mermaid
graph LR
    subgraph "Input"
        FILE["PDB file<br/>(PathBuf)"]
    end
    
    subgraph "Parsing"
        READER["std::fs::File"]
        HEADER["Header::read_args()<br/>DatabaseType::Plain"]
        FILTER["Filter tables:<br/>PlainPageType::PlaylistTree"]
        PAGES["read_pages()"]
        ROWS["Extract PlainRow::PlaylistTreeNode"]
    end
    
    subgraph "Data Structure"
        HASHMAP["HashMap<br/>&lt;PlaylistTreeNodeId,<br/>Vec&lt;PlaylistTreeNode&gt;&gt;"]
        TREE["parent_id -> children"]
    end
    
    subgraph "Output"
        RECURSIVE["print_children_of()<br/>Recursive tree printer"]
        CONSOLE["Console output<br/>with folder/file icons"]
    end
    
    FILE --> READER
    READER --> HEADER
    HEADER --> FILTER
    FILTER --> PAGES
    PAGES --> ROWS
    ROWS -->|"group by parent_id"| HASHMAP
    HASHMAP --> TREE
    TREE --> RECURSIVE
    RECURSIVE --> CONSOLE
```

**list-playlists Processing Pipeline**

The function uses a `HashMap<PlaylistTreeNodeId, Vec<PlaylistTreeNode>>` to group playlist nodes by their parent ID, then recursively traverses the tree starting from root (ID 0). It prints folder icons (🗀) for folders and file icons (🗎) for playlists, with indentation reflecting hierarchy depth.

Sources: [src/main.rs:62-129]()

### Dump Commands

The dump commands follow a simpler pattern of parsing and pretty-printing:

| Function | Line Range | Key Library Type | Output Format |
|----------|------------|------------------|---------------|
| `dump_anlz()` | [src/main.rs:131-137]() | `ANLZ` | Debug format (`{:#?}`) |
| `dump_pdb()` | [src/main.rs:139-167]() | `Header` | Debug format with nested iteration |
| `dump_setting()` | [src/main.rs:169-176]() | `Setting` | Debug format with hex (`{:#04x?}`) |
| `dump_xml()` | [src/main.rs:178-185]() | `Document` | Debug format (`{:#?}`) |

The `dump_pdb()` function is unique in that it iterates through all tables, pages, and rows, providing the most detailed output:

```mermaid
graph TD
    START["dump_pdb(path, typ)"]
    OPEN["Open file"]
    HEADER["Parse Header"]
    PRINT_HEADER["Print header debug"]
    
    ITER_TABLES["Iterate tables<br/>(for each table)"]
    PRINT_TABLE["Print table index<br/>and page_type"]
    READ_PAGES["read_pages()<br/>(for table)"]
    
    ITER_PAGES["Iterate pages<br/>(for each page)"]
    PRINT_PAGE["Print page debug"]
    ITER_GROUPS["Iterate row_groups<br/>(for each group)"]
    PRINT_GROUP["Print row_group debug"]
    ITER_ROWS["Iterate present_rows()<br/>(for each row)"]
    PRINT_ROW["Print row debug"]
    
    START --> OPEN
    OPEN --> HEADER
    HEADER --> PRINT_HEADER
    PRINT_HEADER --> ITER_TABLES
    ITER_TABLES --> PRINT_TABLE
    PRINT_TABLE --> READ_PAGES
    READ_PAGES --> ITER_PAGES
    ITER_PAGES --> PRINT_PAGE
    PRINT_PAGE --> ITER_GROUPS
    ITER_GROUPS --> PRINT_GROUP
    PRINT_GROUP --> ITER_ROWS
    ITER_ROWS --> PRINT_ROW
```

**dump-pdb Nested Iteration Structure**

Sources: [src/main.rs:139-167]()

## Main Function and Error Handling

The `main()` function at [src/main.rs:222-238]() serves as the entry point and command dispatcher. It returns `rekordcrate::Result<()>`, allowing errors to propagate naturally using the `?` operator:

```mermaid
graph LR
    subgraph "Entry Point"
        MAIN["fn main()<br/>-> rekordcrate::Result&lt;()&gt;"]
        PARSE["Cli::parse()"]
    end
    
    subgraph "Command Dispatch"
        MATCH["match cli.command"]
        LIST["Commands::ListPlaylists"]
        DUMP_PDB["Commands::DumpPDB"]
        DUMP_ANLZ["Commands::DumpANLZ"]
        DUMP_SETTING["Commands::DumpSetting"]
        DUMP_XML["Commands::DumpXML"]
    end
    
    subgraph "Command Execution"
        CALL_LIST["list_playlists(&path)<br/>returns Result"]
        CALL_DUMP_PDB["guess_db_type() then<br/>dump_pdb(&path, db_type)"]
        CALL_DUMP_ANLZ["dump_anlz(&path)"]
        CALL_DUMP_SETTING["dump_setting(&path)"]
        CALL_DUMP_XML["dump_xml(&path)"]
    end
    
    subgraph "Error Handling"
        PROPAGATE["? operator<br/>propagates errors"]
        EXIT["Exit with error code<br/>or Ok(())"]
    end
    
    MAIN --> PARSE
    PARSE --> MATCH
    MATCH --> LIST
    MATCH --> DUMP_PDB
    MATCH --> DUMP_ANLZ
    MATCH --> DUMP_SETTING
    MATCH --> DUMP_XML
    
    LIST --> CALL_LIST
    DUMP_PDB --> CALL_DUMP_PDB
    DUMP_ANLZ --> CALL_DUMP_ANLZ
    DUMP_SETTING --> CALL_DUMP_SETTING
    DUMP_XML --> CALL_DUMP_XML
    
    CALL_LIST --> PROPAGATE
    CALL_DUMP_PDB --> PROPAGATE
    CALL_DUMP_ANLZ --> PROPAGATE
    CALL_DUMP_SETTING --> PROPAGATE
    CALL_DUMP_XML --> PROPAGATE
    
    PROPAGATE --> EXIT
```

**Main Function Control Flow**

The use of `rekordcrate::Result<()>` as the return type ensures that any errors from parsing, I/O operations, or file format issues are properly reported to the user. The Rust runtime automatically converts `Result::Err` returns from `main()` into non-zero exit codes.

Sources: [src/main.rs:222-238](), [src/main.rs:1-16]()

## Integration with Library Modules

Each command function imports and uses specific types from the rekordcrate library modules:

```mermaid
graph TB
    subgraph "CLI Commands"
        LIST["list_playlists()"]
        DUMP_PDB["dump_pdb()"]
        DUMP_ANLZ["dump_anlz()"]
        DUMP_SETTING["dump_setting()"]
        DUMP_XML["dump_xml()"]
    end
    
    subgraph "pdb Module"
        HEADER["pdb::Header"]
        DB_TYPE["pdb::DatabaseType"]
        PAGE_TYPE["pdb::PageType"]
        PLAIN_PAGE["pdb::PlainPageType"]
        PLAIN_ROW["pdb::PlainRow"]
        TREE_NODE["pdb::PlaylistTreeNode"]
        TREE_ID["pdb::PlaylistTreeNodeId"]
        ROW["pdb::Row"]
    end
    
    subgraph "anlz Module"
        ANLZ["anlz::ANLZ"]
    end
    
    subgraph "setting Module"
        SETTING["setting::Setting"]
    end
    
    subgraph "xml Module"
        DOCUMENT["xml::Document"]
    end
    
    subgraph "binrw Crate"
        BINREAD["BinRead trait"]
    end
    
    LIST --> HEADER
    LIST --> DB_TYPE
    LIST --> PAGE_TYPE
    LIST --> PLAIN_PAGE
    LIST --> PLAIN_ROW
    LIST --> TREE_NODE
    LIST --> TREE_ID
    LIST --> ROW
    
    DUMP_PDB --> HEADER
    DUMP_PDB --> DB_TYPE
    DUMP_PDB --> ROW
    
    DUMP_ANLZ --> ANLZ
    DUMP_SETTING --> SETTING
    DUMP_XML --> DOCUMENT
    
    HEADER -.implements.-> BINREAD
    ANLZ -.implements.-> BINREAD
    SETTING -.implements.-> BINREAD
```

**CLI to Library Module Dependencies**

The CLI leverages the library's type system to provide strongly-typed parsing. All binary formats use the `BinRead` trait from the `binrw` crate (imported at [src/main.rs:9]()), while XML uses `quick-xml`'s deserialization (used at [src/main.rs:181]()).

Sources: [src/main.rs:9-15](), [src/main.rs:62-185]()

## Testing

While the CLI itself has minimal direct test coverage (as it primarily orchestrates library functions), the underlying library modules are extensively tested. The CLI's correctness is validated through:

1. **Library module tests**: Comprehensive tests for PDB, ANLZ, Setting, and XML parsing
2. **Integration tests**: Tests like [tests/test_pdb_num_rows.rs:1-107]() verify that the parsing operations used by CLI commands work correctly
3. **Manual testing**: The CLI commands serve as manual integration test tools during development

The test at [tests/test_pdb_num_rows.rs:13-41]() demonstrates the same parsing pattern used by `list_playlists()` and `dump_pdb()`, validating that the approach correctly reads all rows from database files.

Sources: [tests/test_pdb_num_rows.rs:1-107]()

---

# Page: CLI Commands Reference

# CLI Commands Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/pdb/num_rows/export.pdb](data/pdb/num_rows/export.pdb)
- [src/main.rs](src/main.rs)
- [tests/test_pdb_num_rows.rs](tests/test_pdb_num_rows.rs)

</details>



This document provides a complete reference for all commands available in the rekordcrate command-line tool. Each command is documented with its syntax, arguments, behavior, and output format.

For practical examples of using these commands, see [CLI Examples](#8.2). For information about installing the CLI tool, see [Installation](#2.1).

## Overview

The rekordcrate CLI provides five subcommands for inspecting and analyzing Pioneer Rekordbox export files. Each command corresponds to one of the file formats supported by the rekordcrate library:

| Command | Format | Purpose |
|---------|--------|---------|
| `list-playlists` | PDB | Display hierarchical playlist structure |
| `dump-pdb` | PDB | Output complete database contents |
| `dump-anlz` | ANLZ | Display track analysis data |
| `dump-setting` | Setting | Show device configuration |
| `dump-xml` | XML | Display XML playlist export |

All commands follow the pattern `rekordcrate <COMMAND> [OPTIONS] <FILE>` and output their results to stdout, making them suitable for piping to other tools or redirecting to files.

Sources: [src/main.rs:17-60]()

## Command Structure

The CLI uses the `clap` crate for argument parsing with a subcommand-based structure. The main application struct defines the command hierarchy:

```mermaid
graph TD
    CLI["Cli struct"]
    CLI --> Commands["Commands enum"]
    Commands --> LP["ListPlaylists"]
    Commands --> DANLZ["DumpANLZ"]
    Commands --> DPDB["DumpPDB"]
    Commands --> DSET["DumpSetting"]
    Commands --> DXML["DumpXML"]
    
    LP --> LPPath["path: PathBuf"]
    
    DANLZ --> DANLZPath["path: PathBuf"]
    
    DPDB --> DPDBPath["path: PathBuf"]
    DPDB --> DPDBType["db_type: Option<String>"]
    
    DSET --> DSETPath["path: PathBuf"]
    
    DXML --> DXMLPath["path: PathBuf"]
```

**Command Dispatch Flow**

```mermaid
graph LR
    Main["main()"] --> Parse["Cli::parse()"]
    Parse --> Match["match cli.command"]
    Match --> LP["ListPlaylists"]
    Match --> DANLZ["DumpANLZ"]
    Match --> DPDB["DumpPDB"]
    Match --> DSET["DumpSetting"]
    Match --> DXML["DumpXML"]
    
    LP --> LPFn["list_playlists()"]
    DANLZ --> DANLZFn["dump_anlz()"]
    DPDB --> DPDBFn["dump_pdb()"]
    DSET --> DSETFn["dump_setting()"]
    DXML --> DXMLFn["dump_xml()"]
    
    LPFn --> Result["Result<()>"]
    DANLZFn --> Result
    DPDBFn --> Result
    DSETFn --> Result
    DXMLFn --> Result
```

Sources: [src/main.rs:17-23](), [src/main.rs:25-60](), [src/main.rs:222-238]()

## list-playlists

Reads a PDB file and displays the hierarchical playlist tree structure.

### Syntax

```
rekordcrate list-playlists <PDB_FILE>
```

### Arguments

| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `PDB_FILE` | Path | Yes | Path to a Pioneer Database file (typically `export.pdb`) |

### Behavior

The command performs the following operations:

1. Opens the PDB file and reads the `Header`
2. Filters tables to find those with `PageType::Plain(PlainPageType::PlaylistTree)`
3. Reads all pages from playlist tree tables
4. Extracts `PlaylistTreeNode` rows from each page's row groups
5. Builds a parent-child relationship map using `PlaylistTreeNodeId` and `parent_id`
6. Recursively prints the tree structure starting from root node (ID 0)

### Output Format

The output displays playlists and folders with visual indicators:
- `🗀` (folder icon) for folders
- `🗎` (document icon) for playlists
- Indentation (4 spaces per level) shows hierarchy

Example output structure:
```
🗀 Root Folder
    🗎 Playlist 1
    🗀 Subfolder
        🗎 Playlist 2
```

### Implementation Details

The command uses a recursive helper function `print_children_of()` that traverses the tree by looking up children in the parent-child map. Node names are converted from `DeviceSQLString` to regular strings using `into_string().unwrap()`.

**Library Module Mapping**

```mermaid
graph LR
    LP["list_playlists()"] --> Open["File::open()"]
    Open --> Header["Header::read_args()"]
    Header --> Filter["Filter PlaylistTree tables"]
    Filter --> ReadPages["header.read_pages()"]
    ReadPages --> Extract["Extract PlaylistTreeNode"]
    Extract --> Build["Build HashMap tree"]
    Build --> Print["print_children_of()"]
    
    Header -.uses.-> DBType["DatabaseType::Plain"]
    Extract -.checks.-> RowType["Row::Plain(PlainRow::PlaylistTreeNode)"]
    Print -.checks.-> IsFolder["node.is_folder()"]
    Print -.converts.-> DevSQL["DeviceSQLString::into_string()"]
```

Sources: [src/main.rs:27-32](), [src/main.rs:62-129]()

## dump-anlz

Parses and displays the complete contents of an ANLZ analysis file.

### Syntax

```
rekordcrate dump-anlz <ANLZ_FILE>
```

### Arguments

| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `ANLZ_FILE` | Path | Yes | Path to an ANLZ*.DAT file (e.g., ANLZ0000.DAT, ANLZ0000.EXT, ANLZ0000.2EX) |

### Behavior

The command:

1. Opens the specified ANLZ file
2. Uses `ANLZ::read()` to parse the entire file structure
3. Outputs the parsed structure using Rust's debug formatting (`{:#?}`)

### Output Format

The output is a pretty-printed debug representation of the `ANLZ` struct, showing:
- File header information (magic bytes, file size, tag count)
- All sections with their types (BeatGrid, CueList, Waveforms, etc.)
- Section data including:
  - Beat grid entries with BPM and beat positions
  - Cue points with positions, colors, and labels
  - Waveform preview and detailed waveform data
  - Song structure tags (encrypted in Rekordbox 6+)
  - VBR (Variable Bit Rate) information

**ANLZ Parsing Flow**

```mermaid
graph TD
    Dump["dump_anlz()"] --> FileOpen["File::open()"]
    FileOpen --> ANLZRead["ANLZ::read()"]
    ANLZRead --> Header["Parse ANLZ header"]
    Header --> Sections["Parse all sections"]
    Sections --> BG["BeatGrid sections"]
    Sections --> CL["CueList sections"]
    Sections --> WP["WaveformPreview sections"]
    Sections --> WD["WaveformDetail sections"]
    Sections --> SS["SongStructure sections"]
    Sections --> VBR["VBR sections"]
    
    SS -.may require.-> XOR["XOR decryption"]
    
    BG --> Debug["Print with {:#?}"]
    CL --> Debug
    WP --> Debug
    WD --> Debug
    SS --> Debug
    VBR --> Debug
```

Sources: [src/main.rs:33-38](), [src/main.rs:131-137]()

## dump-pdb

Parses and displays the complete contents of a Pioneer Database file, including all tables, pages, row groups, and rows.

### Syntax

```
rekordcrate dump-pdb [--db-type <DB_TYPE>] <PDB_FILE>
```

### Arguments

| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `PDB_FILE` | Path | Yes | Path to a PDB file |
| `--db-type` | String | No | Database type: "plain" or "ext" |

### Database Type Detection

The command includes an intelligent database type guessing mechanism:

1. If `--db-type` is specified, that value is used
2. If not specified, the filename is checked:
   - `export.pdb` → `DatabaseType::Plain`
   - `exportExt.pdb` → `DatabaseType::Ext`
3. If both are specified and they conflict, a warning is printed and the CLI argument takes precedence
4. If neither is specified nor can be guessed, an error is printed

**Database Type Resolution**

```mermaid
graph TD
    Guess["guess_db_type()"] --> CLIArg["CLI --db-type provided?"]
    CLIArg -->|Yes| ParseCLI["Parse to DatabaseType"]
    CLIArg -->|No| CLIType["cli_type = None"]
    
    Guess --> FileName["Check file name"]
    FileName -->|"export.pdb"| Plain["file_type = Plain"]
    FileName -->|"exportExt.pdb"| Ext["file_type = Ext"]
    FileName -->|Other| NoGuess["file_type = None"]
    
    ParseCLI --> Combine["Combine cli_type and file_type"]
    CLIType --> Combine
    Plain --> Combine
    Ext --> Combine
    NoGuess --> Combine
    
    Combine -->|"Both None"| Error["Print error"]
    Combine -->|"One present"| Use["Use that type"]
    Combine -->|"Both same"| Use
    Combine -->|"Both differ"| Warn["Print warning, use CLI"]
```

### Behavior

The command performs a deep traversal of the database structure:

1. Opens the PDB file and reads the `Header` with the determined `DatabaseType`
2. Prints the header structure (page size, sequence number, table list)
3. For each table in the header:
   - Prints the table index and `PageType`
   - Reads all pages using `header.read_pages()`
   - For each page:
     - Prints page metadata
     - For each row group:
       - Prints row group information
       - For each present row:
         - Prints the complete row structure

### Output Format

The output is hierarchical, matching the database structure:

```
Header { ... }
Table 0: Plain(Tracks)
  Page { ... }
    RowGroup { ... }
      Row::Plain(PlainRow::Track(Track { ... }))
      Row::Plain(PlainRow::Track(Track { ... }))
  Page { ... }
    ...
Table 1: Plain(Artists)
  ...
```

**PDB Traversal Flow**

```mermaid
graph TD
    Dump["dump_pdb()"] --> Open["File::open()"]
    Open --> Header["Header::read_args(typ)"]
    Header --> PrintH["Print header"]
    
    PrintH --> Tables["Iterate tables"]
    Tables --> PrintT["Print table.page_type"]
    PrintT --> ReadPages["header.read_pages()"]
    
    ReadPages --> Pages["Iterate pages"]
    Pages --> PrintP["Print page"]
    PrintP --> RowGroups["Iterate row_groups"]
    
    RowGroups --> PrintRG["Print row_group"]
    PrintRG --> PresentRows["row_group.present_rows()"]
    PresentRows --> Rows["Iterate rows"]
    Rows --> PrintR["Print row"]
```

Sources: [src/main.rs:39-47](), [src/main.rs:139-167](), [src/main.rs:187-220]()

## dump-setting

Parses and displays the contents of a Pioneer Settings file.

### Syntax

```
rekordcrate dump-setting <SETTING_FILE>
```

### Arguments

| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `SETTING_FILE` | Path | Yes | Path to a *SETTING.DAT file (DEVSETTING, MYSETTING, MYSETTING2, or DJMMYSETTING) |

### Behavior

The command:

1. Opens the specified setting file
2. Uses `Setting::read()` to parse the binary structure
3. Validates the CRC checksum during parsing
4. Outputs the parsed structure using hexadecimal debug formatting (`{:#04x?}`)

### Output Format

The output is a hex-formatted debug representation showing:
- File header (magic bytes, length, CRC)
- Setting type (MySetting, DevSetting, MySetting2, or DJMMySetting)
- All configuration fields with their hexadecimal values

The hex formatting (`#04x`) displays all numeric values in base-16, which is useful for comparing with binary dumps or documentation that uses hex values.

**Setting Parsing Flow**

```mermaid
graph LR
    Dump["dump_setting()"] --> Open["File::open()"]
    Open --> SettingRead["Setting::read()"]
    SettingRead --> Header["Parse header"]
    Header --> CRC["Validate CRC"]
    CRC --> Data["Parse SettingData"]
    Data --> MySetting["MySetting variant"]
    Data --> DevSetting["DevSetting variant"]
    Data --> MySetting2["MySetting2 variant"]
    Data --> DJM["DJMMySetting variant"]
    
    MySetting --> Print["Print with {:#04x?}"]
    DevSetting --> Print
    MySetting2 --> Print
    DJM --> Print
```

Sources: [src/main.rs:48-53](), [src/main.rs:169-176]()

## dump-xml

Parses and displays the contents of a Rekordbox XML playlist export file.

### Syntax

```
rekordcrate dump-xml <XML_FILE>
```

### Arguments

| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `XML_FILE` | Path | Yes | Path to a Rekordbox XML file (typically has .xml extension) |

### Behavior

The command:

1. Opens the XML file
2. Wraps it in a `BufReader` for efficient reading
3. Uses `quick_xml::de::from_reader()` to deserialize into a `Document` struct
4. Outputs the parsed structure using Rust's debug formatting (`{:#?}`)

### Output Format

The output is a pretty-printed debug representation of the `Document` struct, showing:
- Document metadata (version, product information)
- Collection of tracks with all metadata fields
- Playlist tree structure
- Playlist entries and track references

**XML Parsing Flow**

```mermaid
graph LR
    Dump["dump_xml()"] --> Open["File::open()"]
    Open --> BufReader["BufReader::new()"]
    BufReader --> Deserialize["quick_xml::de::from_reader()"]
    Deserialize --> Document["Document struct"]
    Document --> Collection["Collection with tracks"]
    Document --> Playlists["Playlists tree"]
    
    Collection --> Print["Print with {:#?}"]
    Playlists --> Print
```

Sources: [src/main.rs:54-59](), [src/main.rs:178-185]()

## Command Implementation Map

This diagram shows how CLI commands map to library modules and parsing functions:

```mermaid
graph TB
    subgraph "CLI Layer src/main.rs"
        Main["main() entry point"]
        Main --> LP["list_playlists()"]
        Main --> DANLZ["dump_anlz()"]
        Main --> DPDB["dump_pdb()"]
        Main --> DSET["dump_setting()"]
        Main --> DXML["dump_xml()"]
    end
    
    subgraph "Library Modules"
        PDBMod["pdb module"]
        ANLZMod["anlz module"]
        SettingMod["setting module"]
        XMLMod["xml module"]
    end
    
    subgraph "Core Types"
        LP --> Header["Header::read_args()"]
        LP --> ReadPages["Header::read_pages()"]
        
        DANLZ --> ANLZRead["ANLZ::read()"]
        
        DPDB --> Header
        DPDB --> ReadPages
        
        DSET --> SettingRead["Setting::read()"]
        
        DXML --> QuickXML["quick_xml::de::from_reader()"]
    end
    
    Header -.defined in.-> PDBMod
    ReadPages -.defined in.-> PDBMod
    ANLZRead -.defined in.-> ANLZMod
    SettingRead -.defined in.-> SettingMod
    QuickXML -.deserializes to.-> XMLMod
```

Sources: [src/main.rs:1-239]()

## Error Handling

All commands return `rekordcrate::Result<()>`, which is a type alias for `Result<(), RekordcrateError>`. When a command encounters an error, it propagates the error to the main function, which returns it to the caller.

Common error scenarios include:
- File not found or permission denied (I/O errors)
- Invalid file format or corrupted data (parsing errors)
- Missing required arguments (handled by clap before reaching the command functions)

The CLI does not implement custom error formatting; it relies on the default error display implementation from the library's error types.

Sources: [src/main.rs:62](), [src/main.rs:131](), [src/main.rs:139](), [src/main.rs:169](), [src/main.rs:178](), [src/main.rs:222]()

## Feature Gates

The entire CLI tool is gated behind the `"cli"` feature flag in `Cargo.toml`. When this feature is disabled, the `main.rs` file and `clap` dependency are excluded from the build, allowing the library to be used without CLI overhead.

To build with CLI support:
```bash
cargo build --features cli
```

To build the library only (no CLI):
```bash
cargo build --no-default-features
```

Sources: [src/main.rs:10]()

---

# Page: CLI Examples

# CLI Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/pdb/num_rows/export.pdb](data/pdb/num_rows/export.pdb)
- [src/main.rs](src/main.rs)
- [tests/test_pdb_num_rows.rs](tests/test_pdb_num_rows.rs)

</details>



This page provides practical examples of using the `rekordcrate` command-line tool to inspect and analyze Pioneer Rekordbox device exports. Each example demonstrates real-world usage scenarios with actual command syntax and expected outputs.

For detailed command-line option reference and argument specifications, see [CLI Commands Reference](#8.1). For information about the underlying file formats being parsed, see [PDB Database Format](#4), [ANLZ Analysis Format](#5), [Setting Files](#6), and [XML Format](#7).

---

## Overview: CLI Command Workflow

The following diagram illustrates how the CLI commands map to file types and parsing modules:

```mermaid
graph LR
    subgraph "USB_Drive[USB Drive Structure]"
        PDB_FILE["PIONEER/rekordbox/<br/>export.pdb<br/>exportExt.pdb"]
        ANLZ_FILE["PIONEER/USBANLZ/<br/>ANLZXXXX.DAT<br/>ANLZXXXX.EXT<br/>ANLZXXXX.2EX"]
        SETTING_FILE["PIONEER/<br/>MYSETTING.DAT<br/>DEVSETTING.DAT<br/>DJMMYSETTING.DAT"]
        XML_FILE["*.xml"]
    end
    
    subgraph "CLI_Commands[CLI Commands]"
        LIST_CMD["list-playlists"]
        DUMP_PDB["dump-pdb"]
        DUMP_ANLZ["dump-anlz"]
        DUMP_SETTING["dump-setting"]
        DUMP_XML["dump-xml"]
    end
    
    subgraph "Parser_Functions[Parser Functions]"
        LIST_FN["list_playlists()"]
        DUMP_PDB_FN["dump_pdb()"]
        DUMP_ANLZ_FN["dump_anlz()"]
        DUMP_SETTING_FN["dump_setting()"]
        DUMP_XML_FN["dump_xml()"]
    end
    
    PDB_FILE --> LIST_CMD
    PDB_FILE --> DUMP_PDB
    ANLZ_FILE --> DUMP_ANLZ
    SETTING_FILE --> DUMP_SETTING
    XML_FILE --> DUMP_XML
    
    LIST_CMD --> LIST_FN
    DUMP_PDB --> DUMP_PDB_FN
    DUMP_ANLZ --> DUMP_ANLZ_FN
    DUMP_SETTING --> DUMP_SETTING_FN
    DUMP_XML --> DUMP_XML_FN
```

**Sources:** [src/main.rs:25-60](), [src/main.rs:62-238]()

---

## Listing Playlists

The `list-playlists` command extracts and displays the hierarchical playlist tree structure from a PDB database file.

### Basic Playlist Listing

```bash
$ rekordcrate list-playlists PIONEER/rekordbox/export.pdb
```

This command reads the `PlaylistTree` table from the database and displays folders (🗀) and playlists (🗎) in a tree structure:

```
🗀 Root
    🗀 Genre
        🗎 House
        🗎 Techno
    🗀 BPM Ranges
        🗎 120-125 BPM
        🗎 126-130 BPM
    🗎 Favorites
```

### Implementation Details

The `list-playlists` command performs the following steps:

```mermaid
graph TD
    START["list-playlists command"] --> OPEN["Open PDB file"]
    OPEN --> READ_HEADER["Header::read_args()<br/>with DatabaseType::Plain"]
    READ_HEADER --> FILTER["Filter tables for<br/>PageType::Plain(PlaylistTree)"]
    FILTER --> READ_PAGES["header.read_pages()<br/>for playlist table"]
    READ_PAGES --> EXTRACT["Extract PlaylistTreeNode rows"]
    EXTRACT --> BUILD["Build HashMap<br/>parent_id -> children"]
    BUILD --> PRINT["print_children_of()<br/>recursive tree display"]
    PRINT --> END["Output tree structure"]
```

**Sources:** [src/main.rs:62-129](), [src/main.rs:66-83]()

The function builds a `HashMap<PlaylistTreeNodeId, Vec<PlaylistTreeNode>>` to organize nodes by their parent ID, then recursively traverses the tree starting from the root (ID 0). The tree structure uses:
- `PlainPageType::PlaylistTree` for the page type filter [src/main.rs:96]()
- `PlainRow::PlaylistTreeNode` for row type matching [src/main.rs:114]()
- Unicode folder (🗀) and document (🗎) icons for visual distinction [src/main.rs:78]()

**Sources:** [src/main.rs:88-124]()

---

## Dumping PDB Database Contents

The `dump-pdb` command parses and displays the complete contents of a PDB database file, including all tables, pages, and rows.

### Basic PDB Dump

```bash
$ rekordcrate dump-pdb PIONEER/rekordbox/export.pdb
```

This automatically detects the database type as `Plain` based on the filename `export.pdb`.

### Specifying Database Type

```bash
$ rekordcrate dump-pdb --db-type plain PIONEER/rekordbox/export.pdb
$ rekordcrate dump-pdb --db-type ext PIONEER/rekordbox/exportExt.pdb
```

The `--db-type` option accepts two values:
- `plain`: For `export.pdb` files (standard database)
- `ext`: For `exportExt.pdb` files (extended database with additional tables)

### Database Type Detection Logic

The CLI implements intelligent database type detection:

```mermaid
graph TD
    INPUT["User input:<br/>path + optional --db-type"] --> GUESS["guess_db_type()"]
    GUESS --> CHECK_CLI{"--db-type<br/>provided?"}
    CHECK_CLI -->|Yes| CLI_TYPE["db_type_cli = parsed value"]
    CHECK_CLI -->|No| CLI_TYPE_NONE["db_type_cli = None"]
    
    CLI_TYPE --> CHECK_NAME
    CLI_TYPE_NONE --> CHECK_NAME
    
    CHECK_NAME{"filename ==<br/>export.pdb or<br/>exportExt.pdb?"}
    CHECK_NAME -->|export.pdb| FILE_PLAIN["db_type_file = Plain"]
    CHECK_NAME -->|exportExt.pdb| FILE_EXT["db_type_file = Ext"]
    CHECK_NAME -->|other| FILE_NONE["db_type_file = None"]
    
    FILE_PLAIN --> MATCH
    FILE_EXT --> MATCH
    FILE_NONE --> MATCH
    
    MATCH{"Match both?"}
    MATCH -->|"Both None"| ERROR1["Error: no DB_TYPE supplied<br/>nor could it be guessed"]
    MATCH -->|"One None"| USE_OTHER["Use provided/guessed value"]
    MATCH -->|"Both same"| USE_VALUE["Use the value"]
    MATCH -->|"Both different"| WARN["Warning + use CLI value"]
    
    ERROR1 --> RETURN_NONE["return None"]
    USE_OTHER --> RETURN_TYPE["return Some(DatabaseType)"]
    USE_VALUE --> RETURN_TYPE
    WARN --> RETURN_TYPE
```

**Sources:** [src/main.rs:187-220]()

### Output Structure

The `dump-pdb` command outputs:
1. Header information (file metadata, table count)
2. For each table:
   - Table index and page type
   - For each page in the table's linked list:
     - Page metadata
     - For each row group:
       - Row group metadata
       - Present rows with full field data

Example output structure:
```
Header {
    len_page: 8192,
    num_tables: 27,
    sequence: 3479,
    ...
}
Table 0: Plain(Tracks)
  Page { ... }
    RowGroup { ... }
      Track { id: 1, title: "Example Track", artist_id: 42, ... }
      Track { id: 2, title: "Another Track", artist_id: 43, ... }
```

**Sources:** [src/main.rs:139-167](), [src/main.rs:145-164]()

---

## Dumping ANLZ Analysis Files

The `dump-anlz` command parses track analysis files containing waveforms, beatgrids, cue points, and song structure data.

### Basic ANLZ Dump

```bash
$ rekordcrate dump-anlz PIONEER/USBANLZ/P016/0000875E/ANLZ0000.DAT
```

ANLZ files come in three extensions:
- `.DAT`: Original format with basic analysis
- `.EXT`: Extended format with additional sections
- `.2EX`: Rekordbox 6+ format with encrypted sections

### ANLZ Processing Pipeline

```mermaid
graph LR
    ANLZ_FILE["ANLZ file<br/>.DAT/.EXT/.2EX"] --> OPEN["File::open()"]
    OPEN --> READ["ANLZ::read()"]
    READ --> SECTIONS["Parse sections:<br/>BeatGrid, CueList,<br/>Waveforms, etc."]
    SECTIONS --> DECRYPT{"Encrypted<br/>SongStructure?"}
    DECRYPT -->|Yes| XOR["XOR decryption<br/>for Rekordbox 6+"]
    DECRYPT -->|No| PRINT
    XOR --> PRINT["println!() debug output"]
    PRINT --> DISPLAY["Display all sections"]
```

**Sources:** [src/main.rs:131-137]()

The implementation is straightforward:
1. Opens the file for reading [src/main.rs:132]()
2. Calls `ANLZ::read()` which handles all section parsing [src/main.rs:133]()
3. Outputs the entire structure with debug formatting `{:#?}` [src/main.rs:134]()

Example output:
```rust
ANLZ {
    len_header: 24,
    len_file: 45678,
    sections: [
        Section {
            kind: BeatGrid(0x1),
            content: BeatGrid { beats: [...] }
        },
        Section {
            kind: CueList(0x2),
            content: CueList { cues: [...] }
        },
        ...
    ]
}
```

**Sources:** [src/main.rs:131-137]()

---

## Dumping Setting Files

The `dump-setting` command parses device and user configuration files.

### Basic Setting Dump

```bash
$ rekordcrate dump-setting PIONEER/MYSETTING.DAT
$ rekordcrate dump-setting PIONEER/DEVSETTING.DAT
$ rekordcrate dump-setting PIONEER/DJMMYSETTING.DAT
```

### Supported Setting Types

| File Name | Purpose | Structure |
|-----------|---------|-----------|
| `DEVSETTING.DAT` | Device-specific settings | `DevSetting` variant |
| `MYSETTING.DAT` | User settings (older format) | `MySetting` variant |
| `MYSETTING2.DAT` | User settings (newer format) | `MySetting2` variant |
| `DJMMYSETTING.DAT` | DJM mixer settings | `DJMMySetting` variant |

### Setting File Processing

```mermaid
graph LR
    SETTING_FILE["*SETTING.DAT"] --> OPEN["File::open()"]
    OPEN --> READ["Setting::read()"]
    READ --> VALIDATE["CRC validation"]
    VALIDATE -->|Valid| PARSE["Parse SettingData<br/>variant"]
    VALIDATE -->|Invalid| ERROR["CRC mismatch error"]
    PARSE --> OUTPUT["println! with<br/>hex formatting"]
    OUTPUT --> DISPLAY["Display settings"]
```

**Sources:** [src/main.rs:169-176]()

The command uses hexadecimal formatting `{:#04x?}` to display setting values [src/main.rs:173](). This is particularly useful for viewing binary flags and enumerated settings.

Example output:
```rust
Setting {
    crc: 0x1234,
    data: MySetting(
        MySetting {
            on_air_display: 0x01,
            lcd_brightness: 0x03,
            quantize: 0x01,
            ...
        }
    )
}
```

**Sources:** [src/main.rs:169-176]()

---

## Dumping XML Files

The `dump-xml` command parses Rekordbox XML playlist export files.

### Basic XML Dump

```bash
$ rekordcrate dump-xml playlist_export.xml
```

### XML Processing Flow

```mermaid
graph LR
    XML_FILE["*.xml"] --> OPEN["File::open()"]
    OPEN --> BUFFER["BufReader::new()"]
    BUFFER --> DESERIALIZE["quick_xml::de::<br/>from_reader()"]
    DESERIALIZE --> DOCUMENT["Document struct"]
    DOCUMENT --> PRINT["println! debug output"]
    PRINT --> DISPLAY["Display XML structure"]
```

**Sources:** [src/main.rs:178-185]()

The XML parsing uses the `quick-xml` crate with `serde` deserialization [src/main.rs:181](). The command creates a buffered reader for efficient parsing [src/main.rs:180]() and outputs the entire document structure [src/main.rs:182]().

Example output structure:
```rust
Document {
    version: "1.0.0",
    collection: Collection {
        entries: [
            Track { track_id: 1, name: "Example", ... },
            ...
        ]
    },
    playlists: Playlists {
        root: [...],
        ...
    }
}
```

**Sources:** [src/main.rs:178-185]()

---

## Common Usage Patterns

### Inspecting a Complete USB Export

To examine all components of a Rekordbox USB export:

```bash
# View playlist structure
rekordcrate list-playlists /Volumes/USB/PIONEER/rekordbox/export.pdb

# Examine full database contents
rekordcrate dump-pdb /Volumes/USB/PIONEER/rekordbox/export.pdb

# Check a track's analysis data
rekordcrate dump-anlz /Volumes/USB/PIONEER/USBANLZ/P016/0000875E/ANLZ0000.DAT

# View device settings
rekordcrate dump-setting /Volumes/USB/PIONEER/DEVSETTING.DAT
rekordcrate dump-setting /Volumes/USB/PIONEER/MYSETTING.DAT
```

### Comparing Database Types

Compare standard and extended database exports:

```bash
# Standard database
rekordcrate dump-pdb --db-type plain PIONEER/rekordbox/export.pdb

# Extended database (additional tables)
rekordcrate dump-pdb --db-type ext PIONEER/rekordbox/exportExt.pdb
```

### Working with Analysis File Types

Different analysis file extensions contain different data:

```bash
# Basic analysis (older format)
rekordcrate dump-anlz track.DAT

# Extended analysis (newer features)
rekordcrate dump-anlz track.EXT

# Rekordbox 6+ with song structure
rekordcrate dump-anlz track.2EX
```

**Sources:** [src/main.rs:25-60](), [README.md:13-31]()

---

## Command Invocation and Error Handling

### Main Entry Point Logic

```mermaid
graph TD
    MAIN["main()"] --> PARSE["Cli::parse()"]
    PARSE --> MATCH["match cli.command"]
    MATCH --> LP["ListPlaylists"]
    MATCH --> DP["DumpPDB"]
    MATCH --> DA["DumpANLZ"]
    MATCH --> DS["DumpSetting"]
    MATCH --> DX["DumpXML"]
    
    LP --> LP_FN["list_playlists(path)"]
    DP --> GUESS["guess_db_type(path, db_type)"]
    GUESS --> DP_FN["dump_pdb(path, db_type)"]
    DA --> DA_FN["dump_anlz(path)"]
    DS --> DS_FN["dump_setting(path)"]
    DX --> DX_FN["dump_xml(path)"]
    
    LP_FN --> RESULT["RekordcrateResult"]
    DP_FN --> RESULT
    DA_FN --> RESULT
    DS_FN --> RESULT
    DX_FN --> RESULT
    
    RESULT --> RETURN["main() returns<br/>Result propagation"]
```

**Sources:** [src/main.rs:222-238]()

All command functions return `rekordcrate::Result<()>`, which is a type alias for `Result<T, RekordcrateError>`. This enables the `?` operator for error propagation [src/main.rs:62](), [src/main.rs:131](), [src/main.rs:139](), [src/main.rs:169](), [src/main.rs:178]().

### Error Examples

Common errors and their causes:

| Error Type | Cause | Example |
|------------|-------|---------|
| File not found | Invalid path | `No such file or directory` |
| Parse failure | Corrupted file | `failed to parse header` |
| Type mismatch | Wrong database type | `Warning: passed Plain, but found Ext from file name` |
| Missing argument | No DB type specified | `no DB_TYPE supplied nor could it be guessed!` |

The CLI uses `eprintln!` for error messages [src/main.rs:195](), [src/main.rs:209](), [src/main.rs:215]() to ensure errors go to stderr rather than stdout.

**Sources:** [src/main.rs:187-220](), [src/main.rs:222-238]()

---

## Testing and Validation

The test suite includes examples of programmatic usage that mirror CLI behavior:

```mermaid
graph LR
    TEST["test_pdb_row_count_*"] --> OPEN["Cursor::new(data)"]
    OPEN --> HEADER["Header::read()"]
    HEADER --> FILTER["Find table by PageType"]
    FILTER --> READ_PAGES["header.read_pages()"]
    READ_PAGES --> COUNT["Count rows in pages"]
    COUNT --> ASSERT["assert_eq! expected count"]
```

The test at [tests/test_pdb_num_rows.rs:13-41]() demonstrates the same PDB reading pattern used by `dump-pdb` and `list-playlists`, validating that the CLI commands operate correctly on real export data.

Example test structure:
- Opens PDB file data [tests/test_pdb_num_rows.rs:14-16]()
- Reads header [tests/test_pdb_num_rows.rs:16]()
- Filters for specific page type [tests/test_pdb_num_rows.rs:18-22]()
- Reads and counts rows [tests/test_pdb_num_rows.rs:23-35]()
- Validates expected counts [tests/test_pdb_num_rows.rs:36-40]()

**Sources:** [tests/test_pdb_num_rows.rs:1-107]()

---

## Summary Table: Command Quick Reference

| Command | Primary Use Case | Input File Pattern | Key Function |
|---------|------------------|-------------------|--------------|
| `list-playlists` | View playlist hierarchy | `export.pdb` | `list_playlists()` |
| `dump-pdb` | Inspect full database | `export*.pdb` | `dump_pdb()` |
| `dump-anlz` | View track analysis | `ANLZ*.{DAT,EXT,2EX}` | `dump_anlz()` |
| `dump-setting` | Check configuration | `*SETTING*.DAT` | `dump_setting()` |
| `dump-xml` | Parse XML exports | `*.xml` | `dump_xml()` |

All commands support the standard `--help` flag for detailed usage information.

**Sources:** [src/main.rs:25-60](), [src/main.rs:62-238](), [README.md:13-31]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [src/lib.rs](src/lib.rs)
- [src/xor.rs](src/xor.rs)

</details>



This document provides reference documentation for using `rekordcrate` as a Rust library. It covers the public API surface, module organization, and usage patterns for parsing Pioneer Rekordbox device exports programmatically.

For command-line tool usage, see [CLI Commands Reference](#8.1). For details on error handling patterns, see [Error Handling](#9.1). For information about the underlying binary parsing framework, see [Binary Parsing with binrw](#9.2). For serialization capabilities, see [Serialization with serde](#9.3).

**Sources:** [src/lib.rs:1-35]()

## Library Structure

The `rekordcrate` crate exposes five public modules, each handling a different Pioneer file format. All modules share common error handling through the `util` module, which is re-exported at the crate root for convenience.

### Module Organization

```mermaid
graph TB
    subgraph "rekordcrate Crate Root (lib.rs)"
        ROOT["rekordcrate"]
        ROOT -->|"pub mod"| PDB["pdb"]
        ROOT -->|"pub mod"| ANLZ["anlz"]
        ROOT -->|"pub mod"| SETTING["setting"]
        ROOT -->|"pub mod"| XML["xml"]
        ROOT -->|"pub mod"| UTIL["util"]
        ROOT -->|"pub(crate) mod"| XOR["xor"]
        
        ROOT -->|"pub use util::RekordcrateError as"| ERROR["Error"]
        ROOT -->|"pub use util::RekordcrateResult as"| RESULT["Result"]
    end
    
    subgraph "File Format Handlers"
        PDB -->|"parses"| PDB_FILE["export.pdb<br/>exportExt.pdb"]
        ANLZ -->|"parses"| ANLZ_FILE["ANLZ*.DAT<br/>ANLZ*.EXT<br/>ANLZ*.2EX"]
        SETTING -->|"parses"| SETTING_FILE["DEVSETTING.DAT<br/>MYSETTING.DAT<br/>DJMMYSETTING.DAT"]
        XML -->|"parses"| XML_FILE["*.xml"]
    end
    
    subgraph "Internal Dependencies"
        ANLZ -.uses.-> XOR
        PDB -.uses.-> UTIL
        ANLZ -.uses.-> UTIL
        SETTING -.uses.-> UTIL
        XML -.uses.-> UTIL
    end
```

**Sources:** [src/lib.rs:26-34]()

### Module Responsibilities

| Module | Purpose | Primary Types | File Path |
|--------|---------|---------------|-----------|
| `pdb` | Parse PDB database files | `Header`, `Table`, `Page`, `Row` | [src/pdb/mod.rs]() |
| `anlz` | Parse ANLZ analysis files | `ANLZ`, `BeatGrid`, `Cue`, `Waveform` | [src/anlz/mod.rs]() |
| `setting` | Parse device settings | `Setting`, `MySetting`, `DevSetting` | [src/setting/mod.rs]() |
| `xml` | Parse XML exports | `Document`, `Collection`, `Playlists` | [src/xml/mod.rs]() |
| `util` | Common error types | `RekordcrateError`, `RekordcrateResult` | [src/util/mod.rs]() |
| `xor` (private) | XOR encryption support | `XorStream` | [src/xor.rs:1-89]() |

**Sources:** [src/lib.rs:26-31]()

## Adding rekordcrate to Your Project

Add `rekordcrate` as a dependency in your `Cargo.toml`:

```toml
[dependencies]
rekordcrate = "0.3.0"
```

By default, this includes the CLI feature. To use only the library without CLI dependencies, disable default features:

```toml
[dependencies]
rekordcrate = { version = "0.3.0", default-features = false }
```

**Sources:** [Cargo.toml:1-38](), [Cargo.toml:31-33]()

## Core Dependencies

The library relies on several key external crates that form its parsing foundation:

```mermaid
graph LR
    subgraph "rekordcrate Modules"
        PDB["pdb module"]
        ANLZ["anlz module"]
        SETTING["setting module"]
        XML["xml module"]
    end
    
    subgraph "External Crates"
        BINRW["binrw<br/>v0.15"]
        SERDE["serde<br/>v1.0"]
        QUICKXML["quick-xml<br/>v0.38.3"]
        CHRONO["chrono<br/>v0.4"]
        CRC16["crc16<br/>v0.4"]
        MODULAR["modular-bitfield<br/>v0.12"]
    end
    
    PDB --> BINRW
    PDB --> SERDE
    PDB --> CHRONO
    PDB --> MODULAR
    
    ANLZ --> BINRW
    ANLZ --> SERDE
    ANLZ --> CHRONO
    
    SETTING --> BINRW
    SETTING --> SERDE
    SETTING --> CRC16
    
    XML --> QUICKXML
    XML --> SERDE
    XML --> CHRONO
```

**Sources:** [Cargo.toml:14-23](), [Cargo.lock:86-94](), [Cargo.lock:388-395]()

| Dependency | Version | Purpose |
|------------|---------|---------|
| `binrw` | 0.15 | Declarative binary parsing and serialization |
| `serde` | 1.0 | Data structure serialization framework |
| `quick-xml` | 0.38.3 | XML parsing with serde support |
| `chrono` | 0.4 | Date and time handling |
| `crc16` | 0.4 | CRC checksum validation for settings |
| `modular-bitfield` | 0.12 | Bitfield structures |
| `thiserror` | 2.0 | Error type derivation |
| `parse-display` | 0.10 | Display and parsing trait derivation |

**Sources:** [Cargo.toml:14-23]()

## Basic Usage Patterns

### Parsing PDB Database Files

```rust
use rekordcrate::pdb::{Header, DatabaseType};
use std::fs::File;
use std::io::Read;

fn parse_pdb() -> rekordcrate::Result<()> {
    let mut file = File::open("export.pdb")?;
    let header = Header::read(&mut file, DatabaseType::Plain)?;
    
    // Access tables
    for table in header.tables.iter() {
        println!("Table: {:?}", table.table_type);
    }
    
    Ok(())
}
```

The `Header::read` method parses the database header and all tables. Each table contains a linked list of pages, which contain row groups of up to 16 rows each.

### Parsing ANLZ Analysis Files

```rust
use rekordcrate::anlz::ANLZ;
use std::fs::File;

fn parse_anlz() -> rekordcrate::Result<()> {
    let mut file = File::open("ANLZ0000.DAT")?;
    let anlz = ANLZ::read(&mut file)?;
    
    // Access sections
    for section in anlz.sections.iter() {
        println!("Section: {:?}", section.kind);
    }
    
    Ok(())
}
```

### Parsing Setting Files

```rust
use rekordcrate::setting::Setting;
use std::fs::File;

fn parse_setting() -> rekordcrate::Result<()> {
    let mut file = File::open("MYSETTING.DAT")?;
    let setting = Setting::read(&mut file)?;
    
    println!("Setting type: {:?}", setting.setting_type());
    
    Ok(())
}
```

### Parsing XML Files

```rust
use rekordcrate::xml::Document;
use std::fs::File;

fn parse_xml() -> rekordcrate::Result<()> {
    let mut file = File::open("playlist.xml")?;
    let document = Document::read(&mut file)?;
    
    // Access playlists
    if let Some(playlists) = document.playlists {
        println!("Playlist count: {}", playlists.nodes.len());
    }
    
    Ok(())
}
```

**Sources:** [src/lib.rs:9]()

## Type Mapping: File Formats to Rust Structs

This diagram shows how Pioneer file formats map to rekordcrate's Rust types:

```mermaid
graph TB
    subgraph "PDB Files"
        PDB_PLAIN["export.pdb"]
        PDB_EXT["exportExt.pdb"]
    end
    
    subgraph "ANLZ Files"
        ANLZ_DAT["ANLZ*.DAT"]
        ANLZ_EXT["ANLZ*.EXT"]
        ANLZ_2EX["ANLZ*.2EX"]
    end
    
    subgraph "Setting Files"
        DEV["DEVSETTING.DAT"]
        MY1["MYSETTING.DAT"]
        MY2["MYSETTING2.DAT"]
        DJM["DJMMYSETTING.DAT"]
    end
    
    subgraph "XML Files"
        XML["*.xml"]
    end
    
    subgraph "pdb Module Types"
        HEADER["Header"]
        TABLE["Table"]
        PAGE["Page"]
        ROW["Row enum:<br/>Track, Artist, Album,<br/>Genre, Playlist, etc."]
    end
    
    subgraph "anlz Module Types"
        ANLZ_STRUCT["ANLZ"]
        SECTION["Section"]
        BEATGRID["BeatGrid"]
        CUE["Cue"]
        WAVEFORM["Waveform"]
    end
    
    subgraph "setting Module Types"
        SETTING["Setting"]
        MYSETTING["MySetting"]
        DEVSETTING["DevSetting"]
        DJMMYSETTING["DJMMySetting"]
    end
    
    subgraph "xml Module Types"
        DOCUMENT["Document"]
        COLLECTION["Collection"]
        PLAYLISTS["Playlists"]
        TRACK["Track"]
    end
    
    PDB_PLAIN -->|"Header::read(DatabaseType::Plain)"| HEADER
    PDB_EXT -->|"Header::read(DatabaseType::Ext)"| HEADER
    HEADER --> TABLE
    TABLE --> PAGE
    PAGE --> ROW
    
    ANLZ_DAT -->|"ANLZ::read()"| ANLZ_STRUCT
    ANLZ_EXT -->|"ANLZ::read()"| ANLZ_STRUCT
    ANLZ_2EX -->|"ANLZ::read()"| ANLZ_STRUCT
    ANLZ_STRUCT --> SECTION
    SECTION --> BEATGRID
    SECTION --> CUE
    SECTION --> WAVEFORM
    
    DEV -->|"Setting::read()"| SETTING
    MY1 -->|"Setting::read()"| SETTING
    MY2 -->|"Setting::read()"| SETTING
    DJM -->|"Setting::read()"| SETTING
    SETTING --> MYSETTING
    SETTING --> DEVSETTING
    SETTING --> DJMMYSETTING
    
    XML -->|"Document::read()"| DOCUMENT
    DOCUMENT --> COLLECTION
    DOCUMENT --> PLAYLISTS
    COLLECTION --> TRACK
```

**Sources:** [src/pdb/mod.rs](), [src/anlz/mod.rs](), [src/setting/mod.rs](), [src/xml/mod.rs]()

## Common Traits and Patterns

### BinRead and BinWrite Traits

All binary format types implement `binrw::BinRead` for parsing and `binrw::BinWrite` for serialization. These traits provide:

- `read()` - Parse from a reader with default arguments
- `read_args()` - Parse with custom arguments (e.g., `DatabaseType`)
- `write()` - Serialize to a writer with default arguments
- `write_args()` - Serialize with custom arguments

For detailed information about binary parsing, see [Binary Parsing with binrw](#9.2).

### Serde Support

Most types implement `serde::Serialize` and `serde::Deserialize`, enabling:

- JSON serialization: `serde_json::to_string()`
- YAML serialization: `serde_yaml::to_string()`
- Custom format support through serde's ecosystem

For detailed information about serialization, see [Serialization with serde](#9.3).

**Sources:** [Cargo.toml:14-23]()

### Error Handling

All parsing operations return `rekordcrate::Result<T>`, which is an alias for `Result<T, rekordcrate::Error>`. The error type provides detailed information about parsing failures.

For comprehensive error handling documentation, see [Error Handling](#9.1).

**Sources:** [src/lib.rs:33-34]()

## Feature Flags

The library supports optional features through Cargo feature flags:

| Feature | Default | Description |
|---------|---------|-------------|
| `cli` | ✓ | Include command-line tool and `clap` dependency |

To use the library without CLI support:

```toml
[dependencies]
rekordcrate = { version = "0.3.0", default-features = false }
```

**Sources:** [Cargo.toml:31-37]()

## Internal Module: XOR Encryption

The `xor` module is marked `pub(crate)`, making it internal to the crate. It provides the `XorStream` wrapper type for handling XOR-encrypted sections in ANLZ files (particularly `SongStructure` sections in Rekordbox 6+).

```mermaid
graph LR
    ANLZ["anlz module"]
    XOR["xor::XorStream"]
    BINRW_READ["binrw Read trait"]
    BINRW_WRITE["binrw Write trait"]
    
    ANLZ -->|"uses internally"| XOR
    XOR -->|"implements"| BINRW_READ
    XOR -->|"implements"| BINRW_WRITE
```

External users cannot directly access this module, but it is used automatically when parsing encrypted ANLZ sections.

**Sources:** [src/lib.rs:31](), [src/xor.rs:1-89]()

## API Stability

The library follows semantic versioning. The current version is 0.3.0, indicating that the API is still evolving. Breaking changes may occur between minor versions until version 1.0.0.

Key stability considerations:

- Public struct fields may change
- Row types in the `pdb::Row` enum may be added or modified
- Section types in `anlz::Section` may be extended
- Error types may be refined

**Sources:** [Cargo.toml:3]()

---

# Page: Error Handling

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib.rs](src/lib.rs)
- [src/xor.rs](src/xor.rs)

</details>



## Purpose and Scope

This page documents the error handling system in rekordcrate, including the `RekordcrateError` type, the `RekordcrateResult` type alias, and error propagation patterns across all modules. For information about binary parsing errors from the underlying `binrw` crate, see [Binary Parsing with binrw](#9.2).

**Sources:** [src/lib.rs:1-35]()

## Error Handling Architecture

rekordcrate implements a unified error handling system using a custom error type that is re-exported from the root `lib` module for convenience. All public API functions that can fail return a `Result` type using this custom error.

### Core Error Types

The error handling system consists of two primary types defined in the `util` module and re-exported at the crate root:

- **`RekordcrateError`** (re-exported as `Error`) - The main error enum containing all error variants
- **`RekordcrateResult<T>`** (re-exported as `Result`) - Type alias for `std::result::Result<T, RekordcrateError>`

```mermaid
graph TB
    subgraph "Crate Root Re-exports"
        LIBRS["lib.rs"]
        LIBRS -->|"pub use crate::util::RekordcrateError as Error"| ERROR_REEXPORT["Error<br/>(public alias)"]
        LIBRS -->|"pub use crate::util::RekordcrateResult as Result"| RESULT_REEXPORT["Result&lt;T&gt;<br/>(public alias)"]
    end
    
    subgraph "util Module (Original Definitions)"
        UTIL["util module"]
        UTIL --> REKORDCRATE_ERROR["RekordcrateError<br/>(original type)"]
        UTIL --> REKORDCRATE_RESULT["RekordcrateResult&lt;T&gt;<br/>(original type alias)"]
    end
    
    subgraph "Module Usage"
        PDB_MOD["pdb module"]
        ANLZ_MOD["anlz module"]
        SETTING_MOD["setting module"]
        XML_MOD["xml module"]
        
        PDB_MOD -->|returns| REKORDCRATE_RESULT
        ANLZ_MOD -->|returns| REKORDCRATE_RESULT
        SETTING_MOD -->|returns| REKORDCRATE_RESULT
        XML_MOD -->|returns| REKORDCRATE_RESULT
    end
    
    subgraph "External User Code"
        USER["Application"]
        USER -->|imports| ERROR_REEXPORT
        USER -->|uses| RESULT_REEXPORT
    end
    
    REKORDCRATE_ERROR -.defines.-> ERROR_REEXPORT
    REKORDCRATE_RESULT -.defines.-> RESULT_REEXPORT
```

**Sources:** [src/lib.rs:29-34]()

### Re-export Strategy

The library uses a re-export strategy to provide ergonomic error handling:

| Original Type | Re-exported As | Location | Purpose |
|---------------|----------------|----------|---------|
| `util::RekordcrateError` | `rekordcrate::Error` | [src/lib.rs:33]() | Shorter name for external users |
| `util::RekordcrateResult<T>` | `rekordcrate::Result<T>` | [src/lib.rs:34]() | Shorter name for Result type |

This allows users to write:

```rust
use rekordcrate::{Error, Result};

fn my_function() -> Result<SomeType> {
    // Function body
}
```

Instead of the more verbose:

```rust
use rekordcrate::util::{RekordcrateError, RekordcrateResult};

fn my_function() -> RekordcrateResult<SomeType> {
    // Function body
}
```

**Sources:** [src/lib.rs:33-34]()

## Error Flow Through the System

All parsing operations in rekordcrate follow a consistent error handling pattern. Errors originate from various sources and are propagated up through the call stack using the `?` operator.

```mermaid
graph TD
    subgraph "Error Sources"
        BINRW["binrw parsing errors"]
        IO["I/O errors<br/>(file not found, permission denied)"]
        VALIDATION["Validation errors<br/>(invalid header, checksum mismatch)"]
        FORMAT["Format errors<br/>(unexpected structure, unknown version)"]
    end
    
    subgraph "Module Level"
        PDB_PARSE["pdb::Header::parse()"]
        ANLZ_PARSE["anlz::ANLZ::parse()"]
        SETTING_PARSE["setting::Setting::parse()"]
        XML_PARSE["xml::Document::parse()"]
        
        BINRW --> PDB_PARSE
        BINRW --> ANLZ_PARSE
        BINRW --> SETTING_PARSE
        
        IO --> PDB_PARSE
        IO --> ANLZ_PARSE
        IO --> SETTING_PARSE
        IO --> XML_PARSE
        
        VALIDATION --> PDB_PARSE
        VALIDATION --> SETTING_PARSE
        
        FORMAT --> PDB_PARSE
        FORMAT --> ANLZ_PARSE
        FORMAT --> XML_PARSE
    end
    
    subgraph "Error Conversion"
        PDB_PARSE -->|"Returns RekordcrateResult"| ERROR_ENUM["RekordcrateError enum"]
        ANLZ_PARSE -->|"Returns RekordcrateResult"| ERROR_ENUM
        SETTING_PARSE -->|"Returns RekordcrateResult"| ERROR_ENUM
        XML_PARSE -->|"Returns RekordcrateResult"| ERROR_ENUM
    end
    
    subgraph "User Code"
        ERROR_ENUM -->|"match or ?"| USER_HANDLER["Application error handling"]
    end
```

**Sources:** [src/lib.rs:26-31]()

## XOR Stream Error Handling

The internal `xor` module provides encryption/decryption capabilities for ANLZ files but uses a different error handling approach since it operates at the I/O stream level.

### XorStream Error Types

The `XorStream` type wraps standard I/O operations and uses `binrw::io::Result` directly rather than `RekordcrateResult`:

| Trait Implementation | Return Type | Purpose |
|---------------------|-------------|---------|
| `Read::read()` | `binrw::io::Result<usize>` | Reading from encrypted stream |
| `Write::write()` | `binrw::io::Result<usize>` | Writing to encrypted stream |
| `Write::flush()` | `binrw::io::Result<()>` | Flushing write buffer |
| `Seek::seek()` | `binrw::io::Result<u64>` | Seeking within encrypted stream |

The `XorStream` type is marked as `pub(crate)` and is not exposed in the public API. Any errors from XOR operations are converted to `RekordcrateError` by the `anlz` module when parsing encrypted sections.

```mermaid
graph LR
    subgraph "Internal xor Module"
        XORSTREAM["XorStream&lt;T&gt;"]
        XORSTREAM -->|implements| READ["Read trait"]
        XORSTREAM -->|implements| WRITE["Write trait"]
        XORSTREAM -->|implements| SEEK["Seek trait"]
        
        READ -->|returns| IO_RESULT1["binrw::io::Result&lt;usize&gt;"]
        WRITE -->|returns| IO_RESULT2["binrw::io::Result&lt;usize&gt;"]
        SEEK -->|returns| IO_RESULT3["binrw::io::Result&lt;u64&gt;"]
    end
    
    subgraph "anlz Module (Public)"
        ANLZ_PARSER["anlz::ANLZ::parse()"]
        ANLZ_PARSER -.uses internally.-> XORSTREAM
        ANLZ_PARSER -->|converts errors to| REKORDCRATE_ERROR["RekordcrateError"]
    end
    
    subgraph "User Code"
        USER["Application"]
        USER -->|calls| ANLZ_PARSER
        USER -->|receives| REKORDCRATE_RESULT["RekordcrateResult&lt;ANLZ&gt;"]
    end
```

The separation between internal I/O errors and public API errors ensures that:
1. Internal implementation details (XOR encryption) remain hidden
2. Users have a consistent error handling interface
3. Stream-level errors are properly converted to domain-specific errors

**Sources:** [src/xor.rs:1-89](), [src/lib.rs:31]()

## Error Handling Patterns

### Pattern 1: Direct Error Propagation

The most common pattern is using the `?` operator to propagate errors up the call stack:

```rust
use rekordcrate::Result;

pub fn parse_database(path: &Path) -> Result<Database> {
    let header = Header::parse(path)?;  // Propagates RekordcrateError
    let tables = header.read_tables()?; // Propagates RekordcrateError
    Ok(Database { header, tables })
}
```

### Pattern 2: Error Context Enhancement

Functions may add context to errors before propagating them:

```rust
use rekordcrate::{Result, Error};

pub fn parse_track(data: &[u8]) -> Result<Track> {
    let row = parse_row(data)
        .map_err(|e| Error::InvalidTrackData { 
            source: Box::new(e) 
        })?;
    Ok(Track::from_row(row))
}
```

### Pattern 3: Error Matching for Recovery

Applications can match on specific error variants to implement recovery logic:

```rust
use rekordcrate::{pdb, Error};

match pdb::Header::parse(path) {
    Ok(header) => process_database(header),
    Err(Error::FileNotFound { .. }) => {
        println!("Database not found, creating new one");
        create_new_database()
    },
    Err(e) => return Err(e),
}
```

**Sources:** [src/lib.rs:33-34]()

## Module-Specific Error Handling

Each module in rekordcrate may encounter different types of errors, but all are represented through the unified `RekordcrateError` type.

### PDB Module Errors

The PDB module deals with complex hierarchical database structures and may encounter:

- Header parsing errors (invalid magic bytes, version mismatches)
- Page structure errors (broken linked lists, invalid page references)
- Row deserialization errors (unknown row types, field parsing failures)
- String decoding errors (invalid UTF-16 sequences in `DeviceSQLString`)
- Offset array errors (invalid offsets in `OffsetArrayContainer`)

### ANLZ Module Errors

The ANLZ module handles binary analysis files with optional encryption:

- Section parsing errors (unknown section types, invalid section sizes)
- XOR decryption errors (key generation failures, stream errors)
- Waveform data errors (invalid sample counts, corrupt data)
- Beat grid errors (invalid beat positions, inconsistent tempo)

### Setting Module Errors

The Setting module validates configuration files with checksums:

- CRC validation errors (checksum mismatches)
- Unknown setting types (unsupported file variants)
- Serialization/deserialization errors (invalid field values)

### XML Module Errors

The XML module parses text-based playlist exports:

- XML parsing errors (malformed XML, invalid structure)
- Schema validation errors (missing required elements, unknown attributes)
- Encoding errors (invalid character sequences)

```mermaid
graph TD
    subgraph "Error Origin Points"
        PDB_HEADER["pdb::Header::parse()"]
        PDB_PAGE["pdb::Page::read()"]
        PDB_ROW["pdb::Row deserialization"]
        PDB_STRING["DeviceSQLString::parse()"]
        
        ANLZ_SECTION["anlz::Section::parse()"]
        ANLZ_XOR["XorStream operations"]
        
        SETTING_CRC["setting::validate_crc()"]
        SETTING_PARSE["setting::Setting::parse()"]
        
        XML_PARSE["xml::Document::from_str()"]
    end
    
    subgraph "Error Variants"
        PDB_HEADER --> HEADER_ERROR["InvalidHeader variant"]
        PDB_PAGE --> PAGE_ERROR["InvalidPage variant"]
        PDB_ROW --> ROW_ERROR["InvalidRow variant"]
        PDB_STRING --> STRING_ERROR["StringDecoding variant"]
        
        ANLZ_SECTION --> SECTION_ERROR["InvalidSection variant"]
        ANLZ_XOR --> XOR_ERROR["DecryptionError variant"]
        
        SETTING_CRC --> CRC_ERROR["ChecksumMismatch variant"]
        SETTING_PARSE --> SETTING_ERROR["InvalidSetting variant"]
        
        XML_PARSE --> XML_ERROR["XmlParseError variant"]
    end
    
    subgraph "RekordcrateError Enum"
        HEADER_ERROR --> ENUM["RekordcrateError"]
        PAGE_ERROR --> ENUM
        ROW_ERROR --> ENUM
        STRING_ERROR --> ENUM
        SECTION_ERROR --> ENUM
        XOR_ERROR --> ENUM
        CRC_ERROR --> ENUM
        SETTING_ERROR --> ENUM
        XML_ERROR --> ENUM
    end
```

**Sources:** [src/lib.rs:26-30]()

## Best Practices for Library Users

### Always Use the Result Type

All fallible operations return `RekordcrateResult<T>`. Always handle these results:

```rust
use rekordcrate::pdb;

// ❌ Bad: Unwrapping can panic
let header = pdb::Header::parse(path).unwrap();

// ✅ Good: Propagate the error
let header = pdb::Header::parse(path)?;

// ✅ Good: Handle the error explicitly
let header = match pdb::Header::parse(path) {
    Ok(h) => h,
    Err(e) => {
        eprintln!("Failed to parse header: {}", e);
        return;
    }
};
```

### Import Error Types at Crate Root

Use the re-exported types for cleaner code:

```rust
// ✅ Recommended
use rekordcrate::{Error, Result};

// ❌ More verbose
use rekordcrate::util::{RekordcrateError, RekordcrateResult};
```

### Provide Context in Applications

When integrating rekordcrate into larger applications, add context to errors:

```rust
use rekordcrate::Result;
use std::path::Path;

fn load_database(path: &Path) -> Result<()> {
    let header = pdb::Header::parse(path)
        .map_err(|e| {
            eprintln!("Failed to load database from {:?}", path);
            e
        })?;
    
    // Process database...
    Ok(())
}
```

### Log Errors for Debugging

In production code, log errors before propagating them:

```rust
use log::{error, warn};
use rekordcrate::Result;

fn parse_track_safely(data: &[u8]) -> Result<Track> {
    match Track::parse(data) {
        Ok(track) => Ok(track),
        Err(e) => {
            error!("Track parsing failed: {:?}", e);
            Err(e)
        }
    }
}
```

**Sources:** [src/lib.rs:33-34]()

## Integration with Standard Library

The `RekordcrateError` type implements standard error traits to integrate seamlessly with Rust's error handling ecosystem:

| Trait | Purpose | Benefit |
|-------|---------|---------|
| `std::error::Error` | Standard error interface | Works with `?` operator and error propagation |
| `std::fmt::Debug` | Debug formatting | Enables `{:?}` formatting for debugging |
| `std::fmt::Display` | User-friendly formatting | Enables `{}` formatting for user messages |
| `From<T>` conversions | Automatic error conversion | Allows `?` on underlying library errors |

This integration means rekordcrate errors work naturally with:
- The `?` operator for error propagation
- `Result::map_err()` for error transformation
- Error handling libraries like `anyhow` and `thiserror`
- Logging frameworks that expect `std::error::Error`

**Sources:** [src/lib.rs:29]()

---

# Page: Binary Parsing with binrw

# Binary Parsing with binrw

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [data/pdb/unit_tests/artworks_page.bin](data/pdb/unit_tests/artworks_page.bin)
- [data/pdb/unit_tests/playlist_tree_page.bin](data/pdb/unit_tests/playlist_tree_page.bin)
- [src/pdb/ext.rs](src/pdb/ext.rs)
- [src/pdb/mod.rs](src/pdb/mod.rs)
- [src/pdb/offset_array.rs](src/pdb/offset_array.rs)
- [src/pdb/test.rs](src/pdb/test.rs)

</details>



## Purpose and Scope

This page documents how rekordcrate uses the `binrw` crate for declarative binary parsing and serialization across all file formats. It covers the core patterns, attributes, and techniques used throughout the codebase to read and write binary data structures.

For information about specific file format structures (PDB, ANLZ, Setting), see their respective documentation sections: [PDB Database Format](#4), [ANLZ Analysis Format](#5), and [Setting Files](#6). For error handling patterns, see [Error Handling](#9.1).

## What is binrw?

`binrw` is a Rust library that provides declarative, attribute-based binary I/O. Rekordcrate uses version 0.15 as a core dependency for all binary format parsing. Unlike parser combinator libraries like `nom` (used in earlier versions), `binrw` supports both reading and writing through a single set of struct definitions, enabling bidirectional conversion between binary formats and Rust types.

**Sources:** [Cargo.toml:15](), [Cargo.lock:86-94]()

```mermaid
graph TB
    subgraph "Binary Files"
        PDB_FILE["export.pdb<br/>exportExt.pdb"]
        ANLZ_FILE["ANLZ*.DAT"]
        SETTING_FILE["*SETTING.DAT"]
    end
    
    subgraph "binrw Layer"
        BINRW["binrw crate 0.15<br/>BinRead + BinWrite traits"]
    end
    
    subgraph "Rust Structures"
        HEADER["Header struct"]
        PAGE["Page struct"]
        ROW["Row enum"]
        ANLZ_STRUCT["ANLZ struct"]
        SETTING_STRUCT["Setting struct"]
    end
    
    PDB_FILE -->|"BinRead::read_options()"| BINRW
    BINRW -->|"Deserializes to"| HEADER
    BINRW -->|"Deserializes to"| PAGE
    BINRW -->|"Deserializes to"| ROW
    
    ANLZ_FILE -->|"BinRead::read_options()"| BINRW
    BINRW -->|"Deserializes to"| ANLZ_STRUCT
    
    SETTING_FILE -->|"BinRead::read_options()"| BINRW
    BINRW -->|"Deserializes to"| SETTING_STRUCT
    
    HEADER -.->|"BinWrite::write_options()"| BINRW
    PAGE -.->|"BinWrite::write_options()"| BINRW
    ROW -.->|"BinWrite::write_options()"| BINRW
    ANLZ_STRUCT -.->|"BinWrite::write_options()"| BINRW
    SETTING_STRUCT -.->|"BinWrite::write_options()"| BINRW
    
    BINRW -.->|"Serializes to"| PDB_FILE
    BINRW -.->|"Serializes to"| ANLZ_FILE
    BINRW -.->|"Serializes to"| SETTING_FILE
```

**Sources:** [src/pdb/mod.rs:36-40](), [Cargo.toml:14-15]()

## Core Parsing Patterns

### Declarative Binary I/O

The fundamental pattern in rekordcrate is annotating structs and enums with `#[binrw]` or `#[binread]`/`#[binwrite]` attributes. This generates implementations of `BinRead` and `BinWrite` traits automatically.

```rust
// Example from PDB module
#[binrw]
#[derive(Debug, PartialEq, Eq, Clone, Copy)]
#[brw(little)]
pub struct PageIndex(u32);
```

The `#[brw(little)]` attribute specifies little-endian byte order, which is used consistently across all Pioneer file formats.

**Sources:** [src/pdb/mod.rs:127-130](), [src/pdb/mod.rs:59-72]()

### Key Attributes Reference

| Attribute | Scope | Purpose | Example Usage |
|-----------|-------|---------|---------------|
| `#[binrw]` | Struct/Enum | Generates both `BinRead` and `BinWrite` | [src/pdb/mod.rs:127]() |
| `#[binread]` | Struct/Enum | Generates only `BinRead` | [src/pdb/mod.rs:411]() |
| `#[brw(little)]` | Container | Sets endianness to little-endian | [src/pdb/mod.rs:61]() |
| `#[br(temp)]` | Field | Field is read but not stored | [src/pdb/mod.rs:170]() |
| `#[bw(calc)]` | Field | Field is calculated during write | [src/pdb/mod.rs:171]() |
| `#[brw(import())]` | Container | Receives context arguments | [src/pdb/mod.rs:145]() |
| `#[brw(args())]` | Field | Passes arguments to child | [src/pdb/mod.rs:148-149]() |
| `#[br(parse_with)]` | Field | Custom parsing function | [src/pdb/mod.rs:274]() |
| `#[bw(write_with)]` | Field | Custom writing function | [src/pdb/mod.rs:370]() |

**Sources:** [src/pdb/mod.rs:59-130](), [src/pdb/mod.rs:164-197]()

### Import Arguments Pattern

Complex structures often require context during parsing (e.g., page size, database type, base offsets). The `import` mechanism passes this context through the parsing tree.

```mermaid
graph LR
    HEADER["Header<br/>#[brw(import(db_type: DatabaseType))]"]
    TABLE["Table<br/>#[brw(import(db_type: DatabaseType))]"]
    PAGETYPE["PageType<br/>#[brw(import(db_type: DatabaseType))]"]
    
    HEADER -->|"Passes db_type via<br/>#[brw(args(db_type))]"| TABLE
    TABLE -->|"Passes db_type via<br/>#[brw(args(db_type))]"| PAGETYPE
```

**Example: Header Structure**
```rust
#[binrw]
#[brw(little)]
#[brw(import(db_type: DatabaseType))]
pub struct Header {
    pub page_size: u32,
    #[br(count = num_tables, args {inner: (db_type,)})]
    #[bw(args(db_type))]
    pub tables: Vec<Table>,
}
```

**Sources:** [src/pdb/mod.rs:164-197](), [src/pdb/mod.rs:142-161]()

### Temporary and Calculated Fields

Fields can be read during parsing but not stored (`temp`), or calculated during writing (`calc`). This is used for validation, length prefixes, and derived values.

**Pattern: Magic Value Assertion**
```rust
#[binrw]
pub struct Page {
    #[br(temp, assert(magic == 0u32))]
    #[bw(calc = 0u32)]
    magic: u32,
    
    pub page_index: PageIndex,
    // ... other fields
}
```

**Pattern: Calculated Length**
```rust
#[binrw]
pub struct Header {
    #[br(temp)]
    #[bw(calc = tables.len().try_into().expect("too many tables"))]
    num_tables: u32,
    
    #[br(count = num_tables)]
    pub tables: Vec<Table>,
}
```

**Sources:** [src/pdb/mod.rs:278-280](), [src/pdb/mod.rs:178-180]()

## Advanced Patterns

### Custom Parsing Functions

For complex parsing logic, custom functions can be specified with `parse_with` and `write_with`. These functions receive reader/writer, endianness, and custom arguments.

**Example: Current Offset Capture**
```rust
fn current_offset<R: Read + Seek>(reader: &mut R, _: Endian, _: ()) -> BinResult<u64> {
    reader.stream_position().map_err(binrw::Error::Io)
}

#[binrw]
pub struct Page {
    #[br(temp, parse_with = current_offset)]
    #[bw(ignore)]
    page_start_pos: u64,
    // ... other fields
}
```

**Sources:** [src/pdb/mod.rs:42-45](), [src/pdb/mod.rs:274-276]()

### Offset-Based Parsing with OffsetArray

The `OffsetArray` system implements a sophisticated pattern for variable-length data stored at offsets. This is used extensively in Track, Artist, and Album rows.

```mermaid
graph TD
    subgraph "Binary Layout"
        START["Row Start"]
        FIXED["Fixed Fields<br/>(90 bytes)"]
        OFFSETS["Offset Array<br/>[u16; 23]"]
        DATA1["String 1"]
        DATA2["String 2"]
        DATA23["String 23"]
        PADDING["Padding"]
    end
    
    START --> FIXED
    FIXED --> OFFSETS
    OFFSETS -.->|"offset[0]"| DATA1
    OFFSETS -.->|"offset[1]"| DATA2
    OFFSETS -.->|"offset[22]"| DATA23
    DATA23 --> PADDING
    
    subgraph "Rust Structure"
        CONTAINER["OffsetArrayContainer<TrackStrings, 23>"]
        OFFSETARRAY["offsets: OffsetArray<23>"]
        INNER["inner: TrackStrings"]
    end
    
    CONTAINER --> OFFSETARRAY
    CONTAINER --> INNER
    
    OFFSETS -.->|"Deserializes to"| OFFSETARRAY
    DATA1 -.->|"Parsed using offsets"| INNER
    DATA2 -.->|"Parsed using offsets"| INNER
```

**Structure Definition:**
```rust
#[binrw]
#[brw(little)]
#[brw(import(base: i64, offsets: &OffsetArray<23>, args: ()))]
pub struct TrackStrings {
    #[brw(args(base, args))]
    #[br(parse_with = offsets.read_offset(2))]
    #[bw(write_with = offsets.write_offset(2))]
    isrc: DeviceSQLString,
    // ... 22 more fields
}

pub struct Track {
    // ... fixed fields
    #[brw(args(0x5A, subtype.get_offset_size(), ()))]
    offsets: OffsetArrayContainer<TrackStrings, 23>,
}
```

**Sources:** [src/pdb/mod.rs:851-962](), [src/pdb/mod.rs:965-1044](), [src/pdb/offset_array.rs:1-288]()

### File Pointer Parsing for Linked Lists

Pages in PDB files form linked lists. The `read_pages` method uses `BinRead` to traverse these chains:

```rust
impl Header {
    pub fn read_pages<R: Read + Seek>(
        &self,
        reader: &mut R,
        _: Endian,
        args: (&PageIndex, &PageIndex, DatabaseType),
    ) -> BinResult<Vec<Page>> {
        let endian = Endian::Little;
        let (first_page, last_page, db_type) = args;
        
        let mut pages = vec![];
        let mut page_index = first_page.clone();
        loop {
            let page_offset = SeekFrom::Start(page_index.offset(self.page_size));
            reader.seek(page_offset).map_err(binrw::Error::Io)?;
            let page = Page::read_options(reader, endian, (self.page_size, db_type))?;
            let is_last_page = &page.page_index == last_page;
            page_index = page.next_page.clone();
            pages.push(page);
            
            if is_last_page {
                break;
            }
        }
        Ok(pages)
    }
}
```

**Sources:** [src/pdb/mod.rs:199-226]()

### Enum Variant Selection with Pre-Assertions

Enums use `pre_assert` to select variants based on discriminants or context:

```rust
#[binrw]
#[brw(little)]
#[brw(import(db_type: DatabaseType))]
pub enum PageType {
    #[br(pre_assert(db_type == DatabaseType::Plain))]
    Plain(PlainPageType),
    #[br(pre_assert(db_type == DatabaseType::Ext))]
    Ext(ExtPageType),
    Unknown(u32),
}
```

This pattern allows compile-time validation of context and runtime variant selection.

**Sources:** [src/pdb/mod.rs:59-72](), [src/pdb/mod.rs:1047-1122]()

## Conditional and Complex Field Parsing

### Conditional Fields

Fields can be conditionally parsed using `#[br(if())]`:

```rust
#[binrw]
pub struct Page {
    // ... header fields
    
    #[br(if(num_row_groups > 0 && page_flags.page_has_data()))]
    pub row_groups: Vec<RowGroup>,
}
```

**Sources:** [src/pdb/mod.rs:369]()

### Seek Operations

Complex layouts require seeking before or after field parsing:

```rust
#[binrw]
pub struct Page {
    #[br(seek_before(SeekFrom::Current(Self::heap_padding_size(page_size, num_row_groups).into())))]
    #[br(args {count: num_row_groups.into(), inner: (page_type, page_heap_offset)})]
    pub row_groups: Vec<RowGroup>,
}
```

**Sources:** [src/pdb/mod.rs:366-367]()

### Custom Write Logic

Writing can use custom functions for complex layouts:

```rust
fn write_page_contents<W: Write + Seek>(
    row_groups: &Vec<RowGroup>,
    writer: &mut W,
    endian: Endian,
    args: (u32,),
) -> BinResult<()> {
    let (page_size,) = args;
    // Seek to page end
    writer.seek(SeekFrom::Current((page_size - Page::HEADER_SIZE).into()))?;
    
    // Write rows backwards from end
    for row_group in row_groups {
        row_group.write_options_and_get_row_offset(writer, endian, ...)?;
    }
    Ok(())
}

#[binrw]
pub struct Page {
    #[bw(write_with = write_page_contents, args(page_size))]
    pub row_groups: Vec<RowGroup>,
}
```

**Sources:** [src/pdb/mod.rs:239-262](), [src/pdb/mod.rs:370]()

## Integration with rekordcrate Modules

### PDB Module Integration

The PDB module uses binrw most extensively, with complex nested structures and custom parsing:

```mermaid
graph TD
    HEADER["Header<br/>#[binrw]<br/>#[brw(import(db_type))]"]
    TABLE["Table<br/>#[binrw]<br/>#[brw(import(db_type))]"]
    PAGE["Page<br/>#[binrw]<br/>#[brw(import(page_size, db_type))]"]
    ROWGROUP["RowGroup<br/>#[binread]<br/>#[br(import(page_type, page_heap_position))]"]
    ROW["Row<br/>#[binrw]<br/>#[br(import(page_type))]"]
    TRACK["Track<br/>#[binrw]"]
    OFFSETCONTAINER["OffsetArrayContainer<TrackStrings, 23>"]
    TRACKSTRINGS["TrackStrings<br/>#[binrw]<br/>#[brw(import(base, offsets, args))]"]
    
    HEADER -->|"args(db_type)"| TABLE
    TABLE -->|"args(db_type)"| PAGE
    PAGE -->|"args(page_type, page_heap_offset)"| ROWGROUP
    ROWGROUP -->|"args(page_type)"| ROW
    ROW -->|"Contains"| TRACK
    TRACK -->|"Contains"| OFFSETCONTAINER
    OFFSETCONTAINER -->|"Parses with"| TRACKSTRINGS
```

**Key Structures:**
- `Header` - Top-level structure with table list
- `Table` - Metadata for page chain
- `Page` - Single page with row groups
- `RowGroup` - Up to 16 rows with presence flags
- `Row` - Enum of all row types (Track, Artist, Album, etc.)
- `OffsetArrayContainer` - Variable-length field container

**Sources:** [src/pdb/mod.rs:164-197](), [src/pdb/mod.rs:142-161](), [src/pdb/mod.rs:269-372](), [src/pdb/mod.rs:411-433](), [src/pdb/mod.rs:1047-1122](), [src/pdb/mod.rs:965-1044]()

### ANLZ Module Integration

ANLZ structures use simpler patterns with magic value validation:

```mermaid
graph LR
    ANLZ_FILE["ANLZ File"]
    ANLZ["ANLZ struct<br/>#[binrw]"]
    SECTION["Section enum<br/>#[binrw]<br/>#[brw(magic = tag_value)]"]
    BEATGRID["BeatGrid<br/>#[binrw]"]
    CUELIST["CueList<br/>#[binrw]"]
    WAVEFORM["Waveform<br/>#[binrw]"]
    
    ANLZ_FILE -->|"BinRead"| ANLZ
    ANLZ -->|"Contains Vec<Section>"| SECTION
    SECTION -->|"Variant"| BEATGRID
    SECTION -->|"Variant"| CUELIST
    SECTION -->|"Variant"| WAVEFORM
```

**Sources:** ANLZ module (not provided in detail, but follows same patterns)

### Setting Module Integration

Setting files use CRC validation with temporary fields:

```rust
#[binrw]
pub struct Setting {
    #[br(temp)]
    #[bw(calc = data.calculate_size())]
    data_size: u32,
    
    #[brw(args(data_size))]
    pub data: SettingData,
    
    #[br(temp)]
    #[bw(calc = data.calculate_crc())]
    crc: u16,
}
```

**Sources:** Setting module patterns (not provided in full detail)

## Testing and Roundtrip Validation

Rekordcrate uses extensive roundtrip testing to validate binrw implementations:

```rust
fn test_roundtrip<T>(binary: &[u8], expected: T)
where
    T: BinRead + BinWrite + PartialEq + Debug,
{
    // Read from binary
    let mut reader = Cursor::new(binary);
    let parsed = T::read_options(&mut reader, Endian::Little, ()).unwrap();
    assert_eq!(parsed, expected);
    
    // Write back to binary
    let mut writer = Cursor::new(Vec::new());
    parsed.write_options(&mut writer, Endian::Little, ()).unwrap();
    let result = writer.into_inner();
    
    // Verify binary match
    assert_eq!(result, binary);
}
```

**Example Usage:**
```rust
#[test]
fn track_row() {
    let row = Track {
        subtype: Subtype(0x24),
        id: TrackId(1),
        // ... other fields
    };
    test_roundtrip(&[/* binary data */], row);
}
```

**Sources:** [src/pdb/test.rs:183-271](), [src/pdb/test.rs:273-294]()

## Common Patterns Summary

| Pattern | Use Case | Example |
|---------|----------|---------|
| **Magic Value Validation** | File format verification | `#[br(temp, assert(magic == 0))]` |
| **Length Prefix** | Variable-length collections | `#[br(count = num_items)]` |
| **Context Threading** | Passing parse state | `#[brw(import(db_type: DatabaseType))]` |
| **Offset-Based Fields** | Variable-length structures | `OffsetArrayContainer` + `OffsetArray` |
| **Conditional Parsing** | Optional fields | `#[br(if(condition))]` |
| **Custom Functions** | Complex logic | `#[br(parse_with = function)]` |
| **Enum Discrimination** | Type selection | `#[br(pre_assert(variant_check))]` |
| **Temporary Fields** | Validation/length | `#[br(temp)]` |
| **Calculated Fields** | Derived values | `#[bw(calc = expression)]` |

**Sources:** [src/pdb/mod.rs:1-1156](), [src/pdb/offset_array.rs:1-474]()

---

# Page: Serialization with serde

# Serialization with serde

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codespellignore](.codespellignore)
- [.gitlint](.gitlint)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.sourceheaders.toml](.sourceheaders.toml)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [data/xml/database.xml](data/xml/database.xml)
- [src/xml.rs](src/xml.rs)
- [tests/tests_xml.rs.in](tests/tests_xml.rs.in)

</details>



## Purpose and Scope

This page documents how rekordcrate integrates with the `serde` framework for data serialization and deserialization. The `serde` crate provides a generic framework for converting Rust data structures to and from various data formats. In rekordcrate, serde is primarily used for the XML module to parse and generate Rekordbox XML playlist exports.

For information about binary parsing of PDB, ANLZ, and Setting files, see [Binary Parsing with binrw](#9.2). This page focuses specifically on serde-based serialization, which is distinct from the binrw-based binary parsing used for most of rekordcrate's formats.

Sources: [Cargo.toml:1-38](), [src/xml.rs:1-455]()

## Serde Integration Overview

Rekordcrate uses serde version 1.0 with the `derive` feature enabled, allowing automatic derivation of `Serialize` and `Deserialize` traits. The library integrates serde in two primary ways:

1. **XML Module (Primary)**: Full serde integration via `quick-xml` for parsing and generating Rekordbox XML files
2. **Binary Modules (Secondary)**: Selective serialization support for PDB, ANLZ, and Setting structures to enable data interchange

```mermaid
graph TD
    subgraph "Serde Dependencies"
        SERDE["serde 1.0<br/>#[derive(Serialize, Deserialize)]"]
        QUICKXML["quick-xml 0.38.3<br/>features: serialize, serde-types"]
    end
    
    subgraph "rekordcrate Modules"
        XML["xml module<br/>★★★ Primary serde usage"]
        PDB["pdb module<br/>★ Mark rows as serializable"]
        ANLZ["anlz module<br/>★ Serialization support"]
        SETTING["setting module<br/>★ Serialization support"]
    end
    
    SERDE --> XML
    SERDE --> PDB
    SERDE --> ANLZ
    SERDE --> SETTING
    
    QUICKXML --> XML
    
    XML --> |"quick_xml::de::from_str"| PARSE[XML Parsing]
    XML --> |"quick_xml::se::to_string"| GENERATE[XML Generation]
    
    PDB --> |"Optional"| JSON[JSON Export]
    ANLZ --> |"Optional"| JSON
    SETTING --> |"Optional"| JSON
```

Sources: [Cargo.toml:14-23](), [src/xml.rs:9-19]()

## XML Module: Primary Serde Usage

The XML module at [src/xml.rs:1-455]() provides comprehensive serde integration for parsing and generating Rekordbox XML playlist exports. This module demonstrates both automatic derive-based serialization and custom implementations for complex structures.

### Derive Macros and Automatic Serialization

Most XML structures use `#[derive(Serialize, Deserialize)]` with serde attributes to configure the serialization behavior:

```mermaid
graph LR
    subgraph "XML Root Structure"
        DOCUMENT["Document<br/>#[derive(Serialize, Deserialize)]"]
        PRODUCT["Product"]
        COLLECTION["Collection"]
        PLAYLISTS["Playlists"]
    end
    
    subgraph "Collection Contents"
        TRACK["Track<br/>Complex structure<br/>with many fields"]
        TEMPO["Tempo<br/>BeatGrid data"]
        POSMARK["PositionMark<br/>Cue points"]
    end
    
    subgraph "Playlist Tree"
        FOLDER["PlaylistFolderNode<br/>Custom Serialize impl"]
        PLAYLIST["PlaylistPlaylistNode<br/>Custom Serialize impl"]
        GENERIC["PlaylistGenericNode<br/>Custom Deserialize impl"]
    end
    
    DOCUMENT --> PRODUCT
    DOCUMENT --> COLLECTION
    DOCUMENT --> PLAYLISTS
    
    COLLECTION --> TRACK
    TRACK --> TEMPO
    TRACK --> POSMARK
    
    PLAYLISTS --> FOLDER
    PLAYLISTS --> PLAYLIST
    FOLDER --> GENERIC
    PLAYLIST --> GENERIC
```

Sources: [src/xml.rs:22-37](), [src/xml.rs:55-174]()

### Serde Attribute Configuration

The XML module uses extensive serde field attributes to control XML mapping:

| Attribute | Purpose | Example Usage |
|-----------|---------|---------------|
| `#[serde(rename = "...")]` | Map XML element/attribute names | `#[serde(rename = "@TrackID")]` |
| `#[serde(skip_serializing_if = "...")]` | Conditionally omit fields | `#[serde(skip_serializing_if = "Option::is_none")]` |
| `#[serde(default)]` | Use default value if missing | `#[serde(default)]` for `Vec<Tempo>` |
| `#[serde(tag = "...")]` | Tagged enum representation | `#[serde(tag = "@Type")]` |

The `rename` attribute is particularly important for XML, as it maps Rust field names to XML attributes (prefixed with `@`) and elements:

- **XML Attributes**: `#[serde(rename = "@Name")]` maps to `<NODE Name="..."/>`
- **XML Elements**: `#[serde(rename = "TRACK")]` maps to `<TRACK>...</TRACK>`

Sources: [src/xml.rs:68-174](), [src/xml.rs:189-232]()

### Custom Deserialize Implementation

The `PlaylistGenericNode` enum requires a custom `Deserialize` implementation to handle the discriminated union based on the `@Type` attribute:

```mermaid
graph TD
    INPUT["XML: &lt;NODE Type='0' or '1' .../&gt;"]
    DESER["PlaylistGenericNode::deserialize"]
    
    VISITOR["PlaylistGenericNodeVisitor<br/>visit_map method"]
    
    TYPE0{{"@Type == '0'?"}}
    TYPE1{{"@Type == '1'?"}}
    
    FOLDER["PlaylistGenericNode::Folder<br/>Contains child nodes"]
    PLAYLIST["PlaylistGenericNode::Playlist<br/>Contains track references"]
    
    INPUT --> DESER
    DESER --> VISITOR
    VISITOR --> TYPE0
    TYPE0 --> |Yes| FOLDER
    TYPE0 --> |No| TYPE1
    TYPE1 --> |Yes| PLAYLIST
    TYPE1 --> |No| ERROR["Error: unknown variant"]
```

The custom implementation at [src/xml.rs:249-359]() manually parses the XML map, reads the `@Type` attribute, and then deserializes the remaining fields based on the node type:

- **Type "0"**: Folder node with `@Name`, `@Count`, and child `NODE` elements
- **Type "1"**: Playlist node with `@Name`, `@Entries`, `@KeyType`, and `TRACK` elements

Sources: [src/xml.rs:240-359]()

### Custom Serialize Implementations

Two structures provide custom `Serialize` implementations to compute derived fields during serialization:

#### PlaylistFolderNode

The custom serialization at [src/xml.rs:373-399]() computes the `@Count` attribute from the length of the `nodes` vector:

```mermaid
graph LR
    FOLDER["PlaylistFolderNode<br/>name: String<br/>nodes: Vec&lt;PlaylistGenericNode&gt;"]
    
    SERIALIZE["Custom Serialize impl"]
    
    VALUE["Temporary Value struct<br/>name: &String<br/>count: usize = nodes.len()<br/>nodes: &Vec"]
    
    OUTPUT["XML Output:<br/>&lt;NODE Type='0'<br/>Name='...'<br/>Count='N'&gt;"]
    
    FOLDER --> SERIALIZE
    SERIALIZE --> VALUE
    VALUE --> OUTPUT
```

Sources: [src/xml.rs:361-399]()

#### PlaylistPlaylistNode

Similarly, `PlaylistPlaylistNode` at [src/xml.rs:416-446]() computes the `@Entries` attribute from the `tracks` vector length:

```mermaid
graph LR
    PLAYLIST["PlaylistPlaylistNode<br/>name: String<br/>keytype: String<br/>tracks: Vec&lt;PlaylistTrack&gt;"]
    
    SERIALIZE["Custom Serialize impl"]
    
    VALUE["Temporary Value struct<br/>name: &String<br/>entries: usize = tracks.len()<br/>keytype: &String<br/>tracks: &Vec"]
    
    OUTPUT["XML Output:<br/>&lt;NODE Type='1'<br/>Name='...'<br/>Entries='N'<br/>KeyType='...'&gt;"]
    
    PLAYLIST --> SERIALIZE
    SERIALIZE --> VALUE
    VALUE --> OUTPUT
```

These custom implementations ensure that count/entries fields are always consistent with the actual data, avoiding the need to manually maintain these derived values.

Sources: [src/xml.rs:401-446]()

## Binary Format Modules and Serialization

While rekordcrate's binary format modules (PDB, ANLZ, Setting) primarily use `binrw` for binary parsing (see [Binary Parsing with binrw](#9.2)), they also derive `Serialize` and `Deserialize` traits to enable data interchange with other formats like JSON.

### PDB Module Serialization

According to the CHANGELOG at [CHANGELOG.md:119](), the PDB module marks table rows as serializable. This allows applications to:

- Export PDB data to JSON for inspection
- Convert between different data formats
- Integrate with web APIs or other systems

The serialization support is provided through derive macros on row structures, enabling automatic conversion without custom implementations.

Sources: [CHANGELOG.md:119](), [Cargo.toml:22]()

### ANLZ and Setting Modules

Similarly, ANLZ and Setting module structures derive `Serialize` and `Deserialize` to support optional data interchange. This is particularly useful for:

- Debugging and inspecting binary data in human-readable formats
- Converting analysis data for use in other DJ software
- Exporting device settings for comparison or backup

Sources: [Cargo.toml:22]()

## Integration with quick-xml

The XML module uses `quick-xml` version 0.38.3 with serde integration for XML parsing and generation:

```mermaid
graph TB
    subgraph "XML Input"
        XMLFILE["XML File<br/>database.xml"]
        XMLSTR["&str with XML content"]
    end
    
    subgraph "quick-xml Deserialization"
        FROMSTR["quick_xml::de::from_str"]
        DESERIALIZE["Serde Deserialize trait"]
    end
    
    subgraph "Rust Structures"
        DOCUMENT["Document struct"]
        COLLECTION["Collection with Tracks"]
        PLAYLISTS["Playlist tree"]
    end
    
    subgraph "quick-xml Serialization"
        TOSTRING["quick_xml::se::to_string"]
        SERIALIZE["Serde Serialize trait"]
    end
    
    subgraph "XML Output"
        OUTSTR["String with XML content"]
    end
    
    XMLFILE --> XMLSTR
    XMLSTR --> FROMSTR
    FROMSTR --> DESERIALIZE
    DESERIALIZE --> DOCUMENT
    DOCUMENT --> COLLECTION
    DOCUMENT --> PLAYLISTS
    
    DOCUMENT --> SERIALIZE
    SERIALIZE --> TOSTRING
    TOSTRING --> OUTSTR
```

The `quick-xml` crate is configured with two important features:

- **`serialize`**: Enables serde serialization support
- **`serde-types`**: Provides additional serde-compatible types

Sources: [Cargo.toml:21](), [tests/tests_xml.rs.in:1-11]()

## Testing Serialization

### XML Roundtrip Tests

The test template at [tests/tests_xml.rs.in:1-11]() demonstrates the standard pattern for testing serde serialization:

```mermaid
graph LR
    ORIGINAL["Original XML file<br/>include_str!"]
    
    PARSE1["quick_xml::de::from_str<br/>→ Document"]
    
    SERIALIZE["quick_xml::se::to_string<br/>← Document"]
    
    PARSE2["quick_xml::de::from_str<br/>→ Document"]
    
    COMPARE["assert_eq!<br/>original == roundtrip"]
    
    ORIGINAL --> PARSE1
    PARSE1 --> SERIALIZE
    SERIALIZE --> PARSE2
    PARSE2 --> COMPARE
```

The roundtrip test verifies that:

1. Original XML can be parsed into Rust structures
2. Structures can be serialized back to XML
3. Re-parsing the serialized XML produces identical structures

This ensures that no data is lost during serialization/deserialization and that custom implementations work correctly.

Sources: [tests/tests_xml.rs.in:1-11](), [data/xml/database.xml:1-78]()

### Test Data

The test data at [data/xml/database.xml:1-78]() provides a complete example XML file covering:

- **Product information**: Rekordbox version metadata
- **Collection**: 6 tracks with various metadata fields
- **Tempo data**: BeatGrid information with multiple tempo markers
- **Position marks**: Cue points and memory cues
- **Playlist tree**: Nested folders and playlists with track references

This comprehensive test data ensures that all serde attributes and custom implementations handle real-world Rekordbox XML files correctly.

Sources: [data/xml/database.xml:1-78]()

## Summary

Rekordcrate's serde integration provides flexible serialization support across multiple formats:

| Module | Serde Usage | Primary Format | Purpose |
|--------|-------------|----------------|---------|
| `xml` | Full integration | XML via quick-xml | Parse/generate Rekordbox XML playlists |
| `pdb` | Optional serialization | JSON/other formats | Data interchange and inspection |
| `anlz` | Optional serialization | JSON/other formats | Export analysis data |
| `setting` | Optional serialization | JSON/other formats | Export device settings |

The XML module demonstrates advanced serde features including custom `Serialize`/`Deserialize` implementations, extensive attribute configuration, and integration with `quick-xml` for XML-specific serialization. The binary format modules use simpler derive-based serialization to enable optional data interchange without requiring custom implementations.

Sources: [Cargo.toml:14-23](), [src/xml.rs:1-455](), [tests/tests_xml.rs.in:1-11]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/changelog.yml](.github/workflows/changelog.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [build.rs](build.rs)
- [tests/tests_pdb.rs.in](tests/tests_pdb.rs.in)
- [tests/tests_setting.rs.in](tests/tests_setting.rs.in)

</details>



This document provides guidance for contributors who want to build, test, and contribute to the rekordcrate project. It covers the development environment setup, build system architecture, testing infrastructure, CI/CD pipeline, and contribution workflow.

For information about using rekordcrate as a library or CLI tool, see [Getting Started](#2). For API reference documentation, see [API Reference](#9).

## Development Environment Setup

### Prerequisites

The project requires:
- **Rust toolchain**: Latest stable Rust compiler
- **Python 3**: Required by pre-commit hooks
- **Git**: Version control and hooks

### Repository Setup

Clone the repository and install development dependencies:

```bash
git clone https://github.com/Holzhaus/rekordcrate
cd rekordcrate
cargo build
```

The project uses a build script that automatically generates tests from data files in the `data/` directory. The build script runs automatically during `cargo build` and `cargo test`.

### Cargo Features

The project uses several Cargo features:

| Feature | Purpose | Default |
|---------|---------|---------|
| `serde` | Enable serialization/deserialization support | Yes |
| `cli` | Build command-line interface | Yes |

Build without default features:
```bash
cargo build --no-default-features
```

Build with specific features:
```bash
cargo build --no-default-features --features serde
```

**Sources:** [build.rs:1-89](), [.github/workflows/build.yml:28-47]()

## Development Workflow

The following diagram shows the typical development workflow for contributing to rekordcrate:

```mermaid
graph TB
    subgraph "Developer Actions"
        DEV_CLONE["git clone"]
        DEV_BRANCH["git checkout -b feature-branch"]
        DEV_CODE["Edit source code"]
        DEV_TEST["cargo test"]
        DEV_COMMIT["git commit"]
        DEV_PUSH["git push"]
        DEV_PR["Create Pull Request"]
    end
    
    subgraph "Pre-commit Hooks"
        PRECOMMIT["pre-commit run"]
        PRECOMMIT_FMT["cargo fmt --check"]
        PRECOMMIT_CLIPPY["cargo clippy"]
        PRECOMMIT_REUSE["reuse lint"]
    end
    
    subgraph "Build Process"
        BUILD_RS["build.rs execution"]
        GLOB_DATA["Scan data/ directory"]
        GEN_TESTS["Generate tests from templates"]
        COMPILE["Compile Rust code"]
    end
    
    subgraph "CI Pipeline"
        CI_PRECOMMIT["Pre-commit Workflow"]
        CI_BUILD["Build Matrix Workflow"]
        CI_DOCS["Documentation Workflow"]
        CI_CHANGELOG["Changelog Workflow"]
    end
    
    DEV_CLONE --> DEV_BRANCH
    DEV_BRANCH --> DEV_CODE
    DEV_CODE --> DEV_TEST
    DEV_TEST --> BUILD_RS
    BUILD_RS --> GLOB_DATA
    GLOB_DATA --> GEN_TESTS
    GEN_TESTS --> COMPILE
    COMPILE --> DEV_COMMIT
    
    DEV_COMMIT --> PRECOMMIT
    PRECOMMIT --> PRECOMMIT_FMT
    PRECOMMIT --> PRECOMMIT_CLIPPY
    PRECOMMIT --> PRECOMMIT_REUSE
    
    PRECOMMIT --> DEV_PUSH
    DEV_PUSH --> DEV_PR
    
    DEV_PR --> CI_PRECOMMIT
    DEV_PR --> CI_BUILD
    DEV_PR --> CI_DOCS
    DEV_PR --> CI_CHANGELOG
```

**Sources:** [.github/workflows/pre-commit.yml:1-48](), [.github/workflows/build.yml:1-62]()

## Build System Architecture

### Overview

The build system uses a build script (`build.rs`) to automatically generate integration tests from real Rekordbox data files stored in the `data/` directory. This approach ensures that the parser is tested against actual file formats produced by Pioneer hardware and software.

### Build Script Structure

```mermaid
graph TB
    subgraph "build.rs Components"
        MAIN["main() function"]
        MACRO["write_test! macro"]
        RERUN["cargo:rerun-if-changed directive"]
    end
    
    subgraph "Input Files"
        DATA_DIR["data/ directory"]
        TEMPLATES["tests/*.rs.in templates"]
        
        DATA_DIR --> PDB_FILES["data/complete_export/*/PIONEER/rekordbox/export.pdb"]
        DATA_DIR --> ANLZ_FILES["data/complete_export/*/PIONEER/USBANLZ/*/*/ANLZ*.*"]
        DATA_DIR --> SETTING_FILES["data/complete_export/*/PIONEER/*.DAT"]
        DATA_DIR --> XML_FILES["data/xml/*.xml"]
        
        TEMPLATES --> PDB_TEMPLATE["tests/tests_pdb.rs.in"]
        TEMPLATES --> ANLZ_TEMPLATE["tests/tests_anlz.rs.in"]
        TEMPLATES --> SETTING_TEMPLATE["tests/tests_setting.rs.in"]
        TEMPLATES --> XML_TEMPLATE["tests/tests_xml.rs.in"]
    end
    
    subgraph "Output Files"
        OUT_DIR["OUT_DIR environment variable"]
        OUT_DIR --> GEN_PDB["tests_pdb.rs"]
        OUT_DIR --> GEN_ANLZ["tests_anlz.rs"]
        OUT_DIR --> GEN_SETTING["tests_setting.rs"]
        OUT_DIR --> GEN_XML["tests_xml.rs"]
    end
    
    MAIN --> RERUN
    RERUN --> DATA_DIR
    
    MAIN --> MACRO
    MACRO --> PDB_FILES
    MACRO --> PDB_TEMPLATE
    PDB_FILES --> GEN_PDB
    PDB_TEMPLATE --> GEN_PDB
    
    MACRO --> ANLZ_FILES
    MACRO --> ANLZ_TEMPLATE
    ANLZ_FILES --> GEN_ANLZ
    ANLZ_TEMPLATE --> GEN_ANLZ
    
    MACRO --> SETTING_FILES
    MACRO --> SETTING_TEMPLATE
    SETTING_FILES --> GEN_SETTING
    SETTING_TEMPLATE --> GEN_SETTING
    
    MACRO --> XML_FILES
    MACRO --> XML_TEMPLATE
    XML_FILES --> GEN_XML
    XML_TEMPLATE --> GEN_XML
```

**Sources:** [build.rs:1-89]()

### Build Script Components

The build script consists of:

1. **Rerun Directive** [build.rs:45-46](): Tells Cargo to rerun the build script when the `data/` directory changes
2. **write_test! Macro** [build.rs:15-42](): Generic macro that:
   - Creates an output file in `OUT_DIR`
   - Uses `glob` to find matching data files
   - Generates a test function for each data file using a template
   - Replaces `{name}` and `{filepath}` placeholders in templates
3. **Test Generation** [build.rs:52-88](): Four invocations of `write_test!` for each file type

### Test Template Format

Test templates use string interpolation with two placeholders:

| Placeholder | Purpose | Example |
|-------------|---------|---------|
| `{name}` | Test function name | `pdb_complete_export_usb1_PIONEER_rekordbox_export_pdb` |
| `{filepath}` | Absolute path to data file | `/path/to/data/complete_export/usb1/PIONEER/rekordbox/export.pdb` |

The name is generated by joining path components with underscores and replacing dots with underscores [build.rs:24-30]().

**Sources:** [build.rs:15-42](), [build.rs:24-30]()

## Test Generation Process

### PDB Test Generation

PDB tests verify that the parser can read headers and pages from real Rekordbox database files.

**Template:** [tests/tests_pdb.rs.in:1-24]()

**Generated test structure:**
1. Include file bytes using `include_bytes!` macro
2. Parse `Header` structure using `BinRead::read()`
3. Iterate through all tables in the header
4. Read pages for each table using `Header::read_pages()`
5. Print page contents for debugging

**Glob pattern:** `data/complete_export/*/PIONEER/rekordbox/export.pdb` [build.rs:54]()

### ANLZ Test Generation

ANLZ tests verify parsing of track analysis files including waveforms and beatgrids.

**Template:** Referenced in [build.rs:63-69]()

**Glob pattern:** `data/complete_export/*/PIONEER/USBANLZ/*/*/ANLZ*.*` [build.rs:64]()

### Setting Test Generation

Setting tests verify both parsing and serialization (roundtrip testing) of device configuration files.

**Template:** [tests/tests_setting.rs.in:1-14]()

**Generated test structure:**
1. Parse `Setting` structure from file bytes
2. Serialize the parsed structure back to bytes using `BinWrite::write()`
3. Assert that original and serialized bytes are identical

This roundtrip testing ensures that the parser and serializer are perfectly symmetric.

**Glob pattern:** `data/complete_export/*/PIONEER/*.DAT` [build.rs:73]()

**Sources:** [tests/tests_setting.rs.in:1-14](), [build.rs:71-79]()

### XML Test Generation

XML tests verify parsing of Rekordbox playlist export files.

**Glob pattern:** `data/xml/*.xml` [build.rs:83]()

**Sources:** [build.rs:81-88]()

## Testing Infrastructure

The project has three types of tests:

### Test Types

| Test Type | Location | Purpose |
|-----------|----------|---------|
| **Generated Tests** | `OUT_DIR/tests_*.rs` | Automated tests from real data files |
| **Unit Tests** | `src/*/test.rs` | Module-specific unit tests |
| **Integration Tests** | `tests/test_*.rs` | Manual integration tests |

### Running Tests

```bash
# Run all tests (triggers build script)
cargo test

# Run tests for specific module
cargo test pdb

# Run with specific features
cargo test --no-default-features --features serde

# Run tests with output
cargo test -- --nocapture
```

### Test Data Organization

The `data/` directory structure:

```
data/
├── complete_export/          # Full USB export directories
│   ├── usb1/
│   │   └── PIONEER/
│   │       ├── rekordbox/
│   │       │   └── export.pdb
│   │       ├── USBANLZ/
│   │       │   └── ANLZ*.DAT
│   │       └── *.DAT
│   └── usb2/
├── pdb/
│   └── unit_tests/          # Minimal PDB files for unit testing
└── xml/                     # XML playlist exports
```

Changes to any file in `data/` trigger a rebuild [build.rs:46]().

**Sources:** [build.rs:46]()

## CI/CD Pipeline

The project uses GitHub Actions with four main workflows:

### Workflow Architecture

```mermaid
graph TB
    subgraph "Triggering Events"
        PUSH["git push"]
        PR["Pull Request"]
        MAIN_PUSH["push to main branch"]
        TAG_PUSH["push tag (v*.*.*)"]
    end
    
    subgraph "Pre-commit Workflow"
        PC_CHECKOUT["actions/checkout@v5"]
        PC_CARGO["Generate Cargo.lock"]
        PC_PYTHON["Setup Python"]
        PC_RUN["pre-commit/action@v3.0.1"]
        PC_PATCH["Upload patch artifact"]
        
        PC_CHECKOUT --> PC_CARGO
        PC_CARGO --> PC_PYTHON
        PC_PYTHON --> PC_RUN
        PC_RUN -->|on failure| PC_PATCH
    end
    
    subgraph "Build Workflow"
        BUILD_FEATURES["Holzhaus/cargo-toml-features-action"]
        BUILD_MATRIX["Matrix: all feature combinations"]
        BUILD_PUBLISH["cargo publish --dry-run"]
        BUILD_TEST["cargo test"]
        BUILD_BENCH["cargo bench"]
        BUILD_DOC["cargo doc"]
        
        BUILD_FEATURES --> BUILD_MATRIX
        BUILD_MATRIX --> BUILD_PUBLISH
        BUILD_MATRIX --> BUILD_TEST
        BUILD_MATRIX --> BUILD_BENCH
        BUILD_MATRIX --> BUILD_DOC
    end
    
    subgraph "Docs Workflow"
        DOCS_CHECKOUT["actions/checkout@v5"]
        DOCS_BUILD["cargo doc --all-features"]
        DOCS_INDEX["Generate index.html redirect"]
        DOCS_DEPLOY["peaceiris/actions-gh-pages@v4"]
        
        DOCS_CHECKOUT --> DOCS_BUILD
        DOCS_BUILD --> DOCS_INDEX
        DOCS_INDEX --> DOCS_DEPLOY
    end
    
    subgraph "Changelog Workflow"
        CL_CHECKOUT["actions/checkout@v5 (fetch-depth: 0)"]
        CL_CACHE["Swatinem/rust-cache@v2"]
        CL_INSTALL["Install git-cliff"]
        CL_GENERATE["git-cliff --output CHANGELOG.md"]
        CL_COMMIT["EndBug/add-and-commit@v9"]
        
        CL_CHECKOUT --> CL_CACHE
        CL_CACHE --> CL_INSTALL
        CL_INSTALL --> CL_GENERATE
        CL_GENERATE --> CL_COMMIT
    end
    
    subgraph "Publish Job"
        PUB_CHECKOUT["actions/checkout@v5"]
        PUB_PUBLISH["cargo publish"]
        
        PUB_CHECKOUT --> PUB_PUBLISH
    end
    
    PUSH --> PC_CHECKOUT
    PR --> PC_CHECKOUT
    
    PUSH --> BUILD_FEATURES
    PR --> BUILD_FEATURES
    
    MAIN_PUSH --> DOCS_CHECKOUT
    MAIN_PUSH --> CL_CHECKOUT
    
    TAG_PUSH --> BUILD_FEATURES
    BUILD_MATRIX -->|on tag| PUB_CHECKOUT
```

**Sources:** [.github/workflows/pre-commit.yml:1-48](), [.github/workflows/build.yml:1-62](), [.github/workflows/docs.yml:1-68](), [.github/workflows/changelog.yml:1-45]()

### Pre-commit Workflow

**File:** [.github/workflows/pre-commit.yml:1-48]()

**Triggers:** Every push and pull request [.github/workflows/pre-commit.yml:4-6]()

**Purpose:** Enforces code quality standards before code review

**Steps:**
1. **Checkout:** Uses `actions/checkout@v5` [.github/workflows/pre-commit.yml:17-19]()
2. **Cargo Lock:** Generates `Cargo.lock` for consistent builds [.github/workflows/pre-commit.yml:21-24]()
3. **Python Setup:** Installs Python for pre-commit hooks [.github/workflows/pre-commit.yml:26-27]()
4. **Pre-commit Run:** Executes `pre-commit/action@v3.0.1` [.github/workflows/pre-commit.yml:29-32]()
5. **Patch Upload:** On failure, generates and uploads a patch file [.github/workflows/pre-commit.yml:34-47]()

The `SKIP: no-commit-to-branch` environment variable [.github/workflows/pre-commit.yml:32]() disables the check that prevents commits to main, since CI can commit to main.

### Build Workflow

**File:** [.github/workflows/build.yml:1-62]()

**Triggers:** Every push and pull request [.github/workflows/build.yml:3]()

**Purpose:** Tests all feature combinations and publishes on tags

**Jobs:**

1. **cargo-toml-features** [.github/workflows/build.yml:7-21]()
   - Generates all valid feature combinations using custom action
   - Outputs feature matrix for build job

2. **build** [.github/workflows/build.yml:23-47]()
   - Runs for each feature combination in parallel
   - Steps:
     - `cargo publish --dry-run`: Validates package for crates.io [.github/workflows/build.yml:41]()
     - `cargo test`: Runs all tests including generated tests [.github/workflows/build.yml:43]()
     - `cargo bench`: Runs benchmarks [.github/workflows/build.yml:45]()
     - `cargo doc`: Generates documentation [.github/workflows/build.yml:47]()

3. **publish** [.github/workflows/build.yml:49-61]()
   - Runs only on tag pushes: `startsWith(github.ref, 'refs/tags/')` [.github/workflows/build.yml:52]()
   - Publishes to crates.io using `CRATES_IO_TOKEN` secret [.github/workflows/build.yml:59-61]()

**Sources:** [.github/workflows/build.yml:1-62]()

### Documentation Workflow

**File:** [.github/workflows/docs.yml:1-68]()

**Triggers:** Pushes to main branch [.github/workflows/docs.yml:5-7]()

**Purpose:** Auto-generates and deploys rustdoc to GitHub Pages

**Steps:**
1. **Generate Docs:** `cargo doc --all-features --no-deps` [.github/workflows/docs.yml:28]()
2. **Index Generation:** Python script creates redirect to package docs [.github/workflows/docs.yml:30-61]()
3. **Deploy:** Uses `peaceiris/actions-gh-pages@v4` to publish to `gh-pages` branch [.github/workflows/docs.yml:63-67]()

The index file redirects from root to `/rekordcrate/` package documentation [.github/workflows/docs.yml:42-50]().

**Sources:** [.github/workflows/docs.yml:1-68]()

### Changelog Workflow

**File:** [.github/workflows/changelog.yml:1-45]()

**Triggers:** Pushes to main branch [.github/workflows/changelog.yml:5-7]()

**Purpose:** Automatically updates CHANGELOG.md using commit history

**Steps:**
1. **Checkout:** Uses `fetch-depth: 0` to get full git history [.github/workflows/changelog.yml:18-22]()
2. **Cache:** Uses `Swatinem/rust-cache@v2` [.github/workflows/changelog.yml:24-25]()
3. **Install:** Installs `git-cliff` version 0.9.2 [.github/workflows/changelog.yml:30-31]()
4. **Generate:** Runs `git-cliff --output CHANGELOG.md` [.github/workflows/changelog.yml:33-34]()
5. **Commit:** Uses `EndBug/add-and-commit@v9` if changes detected [.github/workflows/changelog.yml:39-44]()

The workflow checks for changes before committing [.github/workflows/changelog.yml:36-37]().

**Sources:** [.github/workflows/changelog.yml:1-45]()

## Contributing Guidelines

### Code Quality Tools

The project uses several tools to maintain code quality:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| **rustfmt** | Code formatting | `.rustfmt.toml` |
| **clippy** | Linting and best practices | `Cargo.toml` |
| **reuse** | License header validation | `.reuse/` |
| **pre-commit** | Git hook automation | `.pre-commit-config.yaml` |

### Pre-commit Hooks

Install pre-commit hooks locally:

```bash
pip install pre-commit
pre-commit install
```

This runs the following checks on every commit:
- `cargo fmt --check`: Code formatting
- `cargo clippy`: Linting
- `reuse lint`: License compliance
- Trailing whitespace and EOF checks

### Contribution Workflow

1. **Fork and Clone**
   ```bash
   git clone https://github.com/YOUR_USERNAME/rekordcrate
   cd rekordcrate
   ```

2. **Create Feature Branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make Changes**
   - Write code following Rust conventions
   - Add test data if adding new format support
   - Run `cargo test` to verify changes

4. **Commit**
   ```bash
   git add .
   git commit -m "feat: Add new feature"
   ```
   Pre-commit hooks run automatically

5. **Push and Create PR**
   ```bash
   git push origin feature/your-feature-name
   ```
   Create pull request on GitHub

### Commit Message Format

The project uses conventional commits for changelog generation:

- `feat:` - New features
- `fix:` - Bug fixes
- `docs:` - Documentation changes
- `test:` - Test additions or changes
- `refactor:` - Code refactoring
- `chore:` - Maintenance tasks

### Adding Test Data

To add new test data:

1. Place files in appropriate `data/` subdirectory:
   - `data/complete_export/*/` for full USB exports
   - `data/pdb/unit_tests/` for minimal PDB test cases
   - `data/xml/` for XML playlists

2. Run `cargo test` - build script automatically generates tests

3. Commit both the data files and updated test expectations

The build script will automatically discover new files matching the glob patterns and generate test cases [build.rs:20-40]().

**Sources:** [build.rs:20-40](), [build.rs:46]()

## Debugging Build Issues

### Common Issues

**Build script not regenerating tests:**
- Solution: Remove `target/` directory and rebuild
- Cause: Build script only reruns when `data/` changes [build.rs:46]()

**Test failures after adding data:**
- Check file format matches expected structure
- Run test with `--nocapture` to see parser output
- Verify file is in correct directory for glob pattern

**Feature combination failures:**
- Build locally with specific features: `cargo build --no-default-features --features FEATURES`
- Check `Cargo.toml` for feature dependencies

### Build Script Debugging

Enable build script output:
```bash
cargo clean
cargo build -vv 2>&1 | grep "Writing"
```

This shows which tests are being generated [build.rs:31]().

### CI Debugging

If CI fails but local tests pass:
- Check feature combinations: workflow tests all combinations
- Review uploaded patch artifact from pre-commit workflow
- Ensure `Cargo.lock` is committed and up-to-date

**Sources:** [build.rs:31](), [build.rs:46](), [.github/workflows/pre-commit.yml:34-47]()

---

For detailed information about specific subsystems:
- Build system implementation: See [Build System](#10.1)
- Testing strategies: See [Testing](#10.2)
- CI/CD configuration: See [CI/CD Pipeline](#10.3)
- Contribution process: See [Contributing Guidelines](#10.4)

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.rs](build.rs)
- [tests/tests_pdb.rs.in](tests/tests_pdb.rs.in)
- [tests/tests_setting.rs.in](tests/tests_setting.rs.in)

</details>



## Purpose and Scope

This document explains the rekordcrate build system, specifically the `build.rs` script that generates integration tests from real Rekordbox data files. The build system automatically creates parameterized tests by scanning the `data/` directory and expanding test templates during compilation.

For information about running tests and test organization, see [Testing](#10.2). For information about the CI/CD pipeline that executes these tests, see [CI/CD Pipeline](#10.3).

## Build System Architecture

The rekordcrate build system uses Cargo's build script mechanism to generate integration tests at compile time. This approach enables test-driven development using real Rekordbox export files as test data without manually writing repetitive test code.

```mermaid
graph TB
    subgraph "Build-Time Code Generation"
        BUILD["build.rs"]
        TEMPLATES["tests/*.rs.in<br/>Test Templates"]
        DATA["data/<br/>Test Data Files"]
        
        BUILD -->|"scans with glob()"| DATA
        BUILD -->|"reads template"| TEMPLATES
        BUILD -->|"generates tests"| OUT["OUT_DIR/tests_*.rs<br/>Generated Test Files"]
    end
    
    subgraph "Compile-Time Inclusion"
        OUT -->|"include!() macro"| TEST_RUNNER["tests/test_*.rs<br/>Test Runners"]
        TEST_RUNNER -->|"cargo test"| EXECUTION["Test Execution"]
    end
    
    subgraph "Data Directory Structure"
        DATA --> COMPLETE["data/complete_export/<br/>Full USB exports"]
        DATA --> UNIT["data/pdb/unit_tests/<br/>PDB unit tests"]
        DATA --> XML["data/xml/<br/>XML playlists"]
        
        COMPLETE --> PDB_FILES["export.pdb"]
        COMPLETE --> ANLZ_FILES["ANLZ*.DAT"]
        COMPLETE --> SETTING_FILES["*.DAT settings"]
    end
    
    BUILD -.->|"println!(cargo:rerun-if-changed=data)"| CARGO_REBUILD["Cargo Rebuild Trigger"]
```

**Sources:** [build.rs:1-89](), [tests/tests_pdb.rs.in:1-25]()

## The build.rs Script

The `build.rs` script is executed by Cargo before compiling the main crate. It performs the following operations:

1. **Data Directory Watching**: Registers the `data/` directory with Cargo's rebuild system at [build.rs:46]()
2. **Test Generation**: Uses the `write_test!` macro to generate test files for each format
3. **Output Location**: Writes generated tests to `$OUT_DIR`, which is provided by Cargo

### Test Generation Macro

The `write_test!` macro at [build.rs:15-42]() handles the core test generation logic:

```mermaid
graph LR
    subgraph "write_test! Macro Parameters"
        P1["output_filepath<br/>OUT_DIR/tests_*.rs"]
        P2["glob_pattern<br/>data/.../*.pdb"]
        P3["header<br/>use statements"]
        P4["body_path<br/>tests/*.rs.in"]
    end
    
    subgraph "Processing Steps"
        GLOB["glob() function"]
        P2 --> GLOB
        GLOB --> ENTRIES["File Entries"]
        ENTRIES --> TRANSFORM["Transform path to test name"]
        TRANSFORM --> NAME["Test function name"]
        
        P4 --> TEMPLATE["Load template file"]
        TEMPLATE --> FORMAT["format!() with name, filepath"]
        NAME --> FORMAT
        ENTRIES --> FORMAT
    end
    
    subgraph "Output Generation"
        P3 --> WRITE_HEADER["Write header with use statements"]
        FORMAT --> WRITE_BODY["Write formatted test body"]
        WRITE_HEADER --> OUTPUT["Generated test file"]
        WRITE_BODY --> OUTPUT
    end
```

**Path to Test Name Transformation** (at [build.rs:24-30]()):
- Skips first 2 path components (e.g., `data/complete_export/`)
- Joins remaining components with underscores
- Replaces dots with underscores
- Example: `data/complete_export/device1/PIONEER/rekordbox/export.pdb` → `device1_PIONEER_rekordbox_export_pdb`

**Sources:** [build.rs:15-42]()

## Generated Test Files

The build script generates four test files, one for each file format that rekordcrate supports:

| Generated File | Glob Pattern | Template | Purpose |
|----------------|--------------|----------|---------|
| `tests_pdb.rs` | `data/complete_export/*/PIONEER/rekordbox/export.pdb` | `tests/tests_pdb.rs.in` | Parse PDB database files and iterate through all tables/pages |
| `tests_anlz.rs` | `data/complete_export/*/PIONEER/USBANLZ/*/*/ANLZ*.*` | `tests/tests_anlz.rs.in` | Parse ANLZ analysis files |
| `tests_setting.rs` | `data/complete_export/*/PIONEER/*.DAT` | `tests/tests_setting.rs.in` | Roundtrip test: parse and re-serialize Setting files |
| `tests_xml.rs` | `data/xml/*.xml` | `tests/tests_xml.rs.in` | Parse XML playlist files |

**Sources:** [build.rs:52-88]()

## Test Template System

Test templates use Rust format string syntax with named placeholders that are filled by the build script. Each template defines a single test function that gets replicated for every matching file.

### PDB Test Template

The PDB template at [tests/tests_pdb.rs.in:1-25]() performs comprehensive parsing:

```mermaid
graph TD
    subgraph "PDB Test Template Structure"
        START["#[test] fn pdb_{name}()"]
        INCLUDE["include_bytes!({filepath})"]
        PARSE_HEADER["Header::read()"]
        ITERATE_TABLES["for table in header.tables"]
        READ_PAGES["header.read_pages()"]
        ITERATE_PAGES["for page in pages"]
        PRINT["println! debug output"]
    end
    
    START --> INCLUDE
    INCLUDE --> PARSE_HEADER
    PARSE_HEADER --> ITERATE_TABLES
    ITERATE_TABLES --> READ_PAGES
    READ_PAGES --> ITERATE_PAGES
    ITERATE_PAGES --> PRINT
```

The template includes:
- **Test Function Definition** (line 2-3): Uses `#[allow(non_snake_case)]` because generated names may not follow Rust naming conventions
- **File Inclusion** (line 5): Uses `include_bytes!()` to embed test data at compile time
- **Header Parsing** (line 7): Parses the PDB header using `binrw`
- **Table Iteration** (line 10-22): Iterates through all tables and reads their page chains
- **Debug Output** (line 8, 11, 20): Prints parsed structures for debugging

**Sources:** [tests/tests_pdb.rs.in:1-25]()

### Setting Test Template

The Setting template at [tests/tests_setting.rs.in:1-15]() performs roundtrip validation:

```mermaid
graph LR
    READ["Read Setting file<br/>Setting::read()"]
    WRITE["Write to new buffer<br/>Setting::write()"]
    COMPARE["assert_eq!()<br/>Original vs Re-serialized"]
    
    READ --> WRITE
    WRITE --> COMPARE
```

This template verifies that:
1. Settings can be deserialized from binary format
2. Settings can be re-serialized to binary format
3. The re-serialized output matches the original byte-for-byte (line 13)

This roundtrip testing ensures perfect serialization fidelity, which is critical for preserving device settings.

**Sources:** [tests/tests_setting.rs.in:1-15]()

## Integration with Test Runners

The generated test files are included by test runner files using Rust's `include!()` macro:

```
tests/test_pdb.rs         -> includes OUT_DIR/tests_pdb.rs
tests/test_anlz.rs        -> includes OUT_DIR/tests_anlz.rs
tests/test_setting.rs     -> includes OUT_DIR/tests_setting.rs
tests/test_xml.rs         -> includes OUT_DIR/tests_xml.rs
```

The `include!()` macro causes the compiler to insert the generated code directly into the test runner at compile time. This means each test appears as a separate test case to `cargo test`.

## Build Script Execution Flow

```mermaid
sequenceDiagram
    participant Cargo
    participant BuildScript as "build.rs"
    participant FileSystem as "File System"
    participant Compiler
    
    Cargo->>BuildScript: Execute build script
    BuildScript->>Cargo: println!("cargo:rerun-if-changed=data")
    BuildScript->>FileSystem: Read $OUT_DIR environment variable
    
    loop For each format (PDB, ANLZ, Setting, XML)
        BuildScript->>FileSystem: glob("data/.../*.ext")
        FileSystem-->>BuildScript: List of matching files
        BuildScript->>FileSystem: Read template file (tests/*.rs.in)
        FileSystem-->>BuildScript: Template contents
        
        loop For each matched file
            BuildScript->>BuildScript: Transform path to test name
            BuildScript->>BuildScript: Format template with name and filepath
            BuildScript->>FileSystem: Append to OUT_DIR/tests_*.rs
        end
    end
    
    BuildScript->>Cargo: Exit successfully
    Cargo->>Compiler: Compile main crate
    Compiler->>FileSystem: Read generated tests via include!()
    Compiler->>Compiler: Compile test functions
```

**Sources:** [build.rs:44-89]()

## Adding New Test Data

To add new test data and automatically generate tests for it:

1. **Place Files in Correct Directory Structure**:
   - Complete exports: `data/complete_export/<device_name>/PIONEER/...`
   - PDB unit tests: `data/pdb/unit_tests/<test_name>.pdb`
   - XML files: `data/xml/<filename>.xml`

2. **Verify Glob Patterns Match**:
   - PDB: Must be named `export.pdb` in `PIONEER/rekordbox/` directory
   - ANLZ: Must match `ANLZ*.*` in `PIONEER/USBANLZ/*/*/` structure
   - Setting: Must be `*.DAT` in `PIONEER/` directory
   - XML: Any `.xml` file in `data/xml/`

3. **Rebuild**: The build script automatically detects changes due to [build.rs:46]()

4. **Run Tests**: Execute `cargo test` to run the newly generated tests

The generated test names follow the pattern `<format>_<transformed_path>`, where the path transformation replaces directory separators with underscores and dots with underscores.

**Example**: Adding `data/complete_export/cdj3000/PIONEER/rekordbox/export.pdb` generates a test named `pdb_cdj3000_PIONEER_rekordbox_export_pdb`.

**Sources:** [build.rs:24-30](), [build.rs:46]()

## Limitations and Considerations

| Aspect | Implementation | Implication |
|--------|----------------|-------------|
| **File Embedding** | Uses `include_bytes!()` macro | Test data is embedded in the compiled test binary, increasing its size |
| **Rebuild Triggers** | Watches entire `data/` directory | Any change in `data/` triggers a rebuild, even for irrelevant files |
| **Test Names** | Generated from file paths | Non-standard Rust naming requires `#[allow(non_snake_case)]` |
| **Template Syntax** | Uses `format!()` with named placeholders | Templates cannot use `{` or `}` characters except for placeholders |
| **Error Handling** | Uses `expect()` and `unwrap()` | Build script panics on any error; no graceful degradation |

**Sources:** [build.rs:22](), [build.rs:37](), [tests/tests_pdb.rs.in:2]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.rs](build.rs)
- [data/pdb/unit_tests/albums_page.bin](data/pdb/unit_tests/albums_page.bin)
- [data/pdb/unit_tests/artists_page.bin](data/pdb/unit_tests/artists_page.bin)
- [data/pdb/unit_tests/genres_page.bin](data/pdb/unit_tests/genres_page.bin)
- [data/pdb/unit_tests/track_page.bin](data/pdb/unit_tests/track_page.bin)
- [tests/test_djmmysetting.rs](tests/test_djmmysetting.rs)
- [tests/test_loader.rs](tests/test_loader.rs)
- [tests/test_mysetting.rs](tests/test_mysetting.rs)
- [tests/test_mysetting2.rs](tests/test_mysetting2.rs)
- [tests/tests_pdb.rs.in](tests/tests_pdb.rs.in)
- [tests/tests_setting.rs.in](tests/tests_setting.rs.in)

</details>



This page documents the test infrastructure in rekordcrate, including test generation, test data organization, unit tests, integration tests, and how to add new tests. For information about the build system that generates tests, see [Build System](#10.1). For information about the CI/CD pipeline that executes tests, see [CI/CD Pipeline](#10.3).

## Overview of Test Infrastructure

rekordcrate uses a hybrid testing approach combining automatically generated tests with manual unit tests. The test generation system creates parameterized tests from real rekordbox export files, ensuring that the library can parse actual production data. Manual tests verify specific functionality and edge cases.

**Test Generation Pipeline:**

```mermaid
graph TD
    subgraph "Build Time"
        BUILD["build.rs:44-89"]
        TEMPLATES["tests/*.rs.in<br/>Test Templates"]
        DATA["data/ directory<br/>Real Rekordbox Files"]
        
        BUILD -->|"scans"| DATA
        BUILD -->|"reads"| TEMPLATES
        BUILD -->|"generates"| GEN["OUT_DIR/tests_*.rs<br/>Generated Test Files"]
    end
    
    subgraph "Test Execution"
        GEN --> LOADER["tests/test_loader.rs:9-13"]
        LOADER -->|"include!()"| PDB_TESTS["PDB Tests<br/>tests_pdb.rs"]
        LOADER -->|"include!()"| ANLZ_TESTS["ANLZ Tests<br/>tests_anlz.rs"]
        LOADER -->|"include!()"| SETTING_TESTS["Setting Tests<br/>tests_setting.rs"]
        LOADER -->|"include!()"| XML_TESTS["XML Tests<br/>tests_xml.rs"]
    end
    
    subgraph "Manual Tests"
        MANUAL1["tests/test_mysetting.rs"]
        MANUAL2["tests/test_mysetting2.rs"]
        MANUAL3["tests/test_djmmysetting.rs"]
    end
    
    CARGO["cargo test"] --> LOADER
    CARGO --> MANUAL1
    CARGO --> MANUAL2
    CARGO --> MANUAL3
```

Sources: [build.rs:1-90](), [tests/test_loader.rs:1-14]()

## Test Generation System

The test generation system is implemented in `build.rs` and uses the `write_test!` macro to create parameterized tests from file system data.

### Build Script Architecture

```mermaid
graph TB
    subgraph "write_test! Macro"
        MACRO["write_test! macro<br/>build.rs:15-42"]
        MACRO -->|"1. glob pattern"| GLOB["glob(pattern)"]
        MACRO -->|"2. template"| TEMPLATE["Template String"]
        MACRO -->|"3. output file"| OUTPUT["Output File Path"]
        
        GLOB -->|"for each file"| TRANSFORM["Transform Path<br/>to Test Name"]
        TRANSFORM -->|"sanitize"| SANITIZED["Replace / with _<br/>Replace . with _"]
        SANITIZED -->|"write"| TEST_FUNC["#[test] fn name()"]
    end
    
    subgraph "Invocations"
        PDB_GEN["write_test!<br/>tests_pdb.rs<br/>build.rs:52-60"]
        ANLZ_GEN["write_test!<br/>tests_anlz.rs<br/>build.rs:62-69"]
        SETTING_GEN["write_test!<br/>tests_setting.rs<br/>build.rs:71-79"]
        XML_GEN["write_test!<br/>tests_xml.rs<br/>build.rs:81-88"]
    end
    
    MACRO -.used by.- PDB_GEN
    MACRO -.used by.- ANLZ_GEN
    MACRO -.used by.- SETTING_GEN
    MACRO -.used by.- XML_GEN
```

Sources: [build.rs:15-42](), [build.rs:44-89]()

The `write_test!` macro performs these steps:
1. **Glob Matching**: Scans the file system for files matching the pattern (line 20)
2. **Path Transformation**: Converts file paths to valid Rust identifiers (lines 24-30)
3. **Template Expansion**: Inserts the file path and test name into the template (lines 33-39)
4. **File Writing**: Writes the generated test to `OUT_DIR` (line 17)

### Test Templates

Each file format has a corresponding template that defines the test structure:

| Template | Purpose | Key Operations |
|----------|---------|----------------|
| `tests/tests_pdb.rs.in` | PDB parsing tests | Parse header, iterate tables, read pages |
| `tests/tests_anlz.rs.in` | ANLZ parsing tests | Parse ANLZ structure |
| `tests/tests_setting.rs.in` | Setting roundtrip tests | Parse and serialize, verify byte equality |
| `tests/tests_xml.rs.in` | XML parsing tests | Parse XML document |

**PDB Test Template Structure:**

```mermaid
graph LR
    TEMPLATE["tests_pdb.rs.in:1-24"] --> TEST_FN["#[test]<br/>fn pdb_{name}()"]
    TEST_FN --> READ["include_bytes!<br/>Create Cursor"]
    READ --> PARSE_HDR["Header::read<br/>line 7"]
    PARSE_HDR --> ITER["Iterate tables<br/>line 10"]
    ITER --> READ_PAGES["header.read_pages<br/>lines 12-16"]
    READ_PAGES --> PRINT["Print pages<br/>line 19-21"]
```

Sources: [tests/tests_pdb.rs.in:1-24]()

**Setting Test Template Structure:**

The Setting test template performs roundtrip verification to ensure serialization correctness:

```mermaid
graph LR
    TEMPLATE["tests_setting.rs.in:1-14"] --> TEST_FN["#[test]<br/>fn setting_{name}()"]
    TEST_FN --> READ["Setting::read<br/>line 7"]
    READ --> WRITE["Setting::write<br/>line 12"]
    WRITE --> ASSERT["assert_eq!<br/>Verify bytes match<br/>line 13"]
```

Sources: [tests/tests_setting.rs.in:1-14]()

## Test Data Organization

Test data is organized in the `data/` directory by file type and test purpose:

```mermaid
graph TB
    DATA["data/"]
    
    DATA --> COMPLETE["complete_export/<br/>Full USB exports"]
    DATA --> PDB_UNIT["pdb/unit_tests/<br/>Binary page fixtures"]
    DATA --> MYSETTING["mysetting/<br/>MySetting variants"]
    DATA --> MYSETTING2["mysetting2/<br/>MySetting2 variants"]
    DATA --> DJMMYSETTING["djmmysetting/<br/>DJMMySetting variants"]
    DATA --> XML["xml/<br/>XML exports"]
    
    COMPLETE --> EMPTY["empty/<br/>Default export"]
    COMPLETE --> OTHER["other directories/<br/>Real exports"]
    
    EMPTY --> PIONEER["PIONEER/<br/>rekordbox/<br/>USBANLZ/"]
    
    PDB_UNIT --> ALBUMS["albums_page.bin"]
    PDB_UNIT --> ARTISTS["artists_page.bin"]
    PDB_UNIT --> GENRES["genres_page.bin"]
    PDB_UNIT --> TRACKS["track_page.bin"]
    
    MYSETTING --> VARIANTS1["autocuelevel_36/<br/>autocuelevel_42/<br/>..."]
    MYSETTING2 --> VARIANTS2["beatjumpbeatvalue_64/<br/>jogdisplaymode_artwork/<br/>..."]
    DJMMYSETTING --> VARIANTS3["beatfxquantize_off/<br/>chfadercurvelong_exp2/<br/>..."]
```

Sources: [build.rs:46](), [build.rs:52-88]()

### Data Directory Structure

| Directory | Purpose | Generated Tests |
|-----------|---------|-----------------|
| `data/complete_export/*/PIONEER/rekordbox/export.pdb` | Full PDB files | `tests_pdb.rs` |
| `data/complete_export/*/PIONEER/USBANLZ/*/*/ANLZ*.*` | ANLZ files | `tests_anlz.rs` |
| `data/complete_export/*/PIONEER/*.DAT` | Setting files | `tests_setting.rs` |
| `data/xml/*.xml` | XML exports | `tests_xml.rs` |
| `data/pdb/unit_tests/*.bin` | PDB page fixtures | Manual tests |
| `data/mysetting/*/*.DAT` | MySetting test cases | Manual tests |
| `data/mysetting2/*/*.DAT` | MySetting2 test cases | Manual tests |
| `data/djmmysetting/*/*.DAT` | DJMMySetting test cases | Manual tests |

### Test Data Requirements

The build script triggers regeneration when test data changes:

```rust
// build.rs:46
println!("cargo:rerun-if-changed=data");
```

This ensures that:
- Adding new files to `data/` creates new tests automatically
- Modifying existing files triggers test regeneration
- No manual test registration is required

Sources: [build.rs:46]()

## Generated Tests

Generated tests are created for each file matching the glob patterns defined in `build.rs`.

### PDB Generated Tests

PDB tests verify that the library can parse complete export files and traverse the table/page/row hierarchy:

```mermaid
graph TD
    PDB_TEST["Generated PDB Test"]
    PDB_TEST --> STEP1["1. include_bytes!<br/>Load file at compile time"]
    PDB_TEST --> STEP2["2. Header::read<br/>Parse header"]
    PDB_TEST --> STEP3["3. Iterate tables<br/>header.tables.iter()"]
    PDB_TEST --> STEP4["4. header.read_pages<br/>For each table"]
    PDB_TEST --> STEP5["5. Print pages<br/>Debug output"]
    
    STEP2 -->|"on error"| PANIC1["panic!<br/>Failed to parse header"]
    STEP4 -->|"on error"| PANIC2["panic!<br/>Failed to read pages"]
```

Sources: [tests/tests_pdb.rs.in:1-24]()

The PDB test template includes these key features:
- **Compile-time file inclusion**: Uses `include_bytes!` for fast test execution (line 5)
- **Table iteration**: Verifies all tables can be accessed (line 10)
- **Page reading**: Tests the linked-list page traversal (lines 12-17)
- **Debug output**: Prints parsed structures for manual inspection (lines 8, 11, 20)

### Setting Generated Tests

Setting tests perform roundtrip validation to ensure serialization correctness:

```mermaid
graph LR
    SETTING_TEST["Generated Setting Test"]
    SETTING_TEST --> PARSE["Parse<br/>Setting::read"]
    PARSE --> SERIALIZE["Serialize<br/>Setting::write"]
    SERIALIZE --> COMPARE["Compare<br/>assert_eq!"]
    
    COMPARE -->|"bytes differ"| FAIL["Test Failure<br/>Serialization bug"]
    COMPARE -->|"bytes match"| PASS["Test Pass<br/>Roundtrip OK"]
```

Sources: [tests/tests_setting.rs.in:1-14]()

The roundtrip test verifies:
1. **Parsing**: File can be read into Rust structs (line 7)
2. **Serialization**: Structs can be written back to bytes (line 12)
3. **Byte Equality**: Output matches input exactly (line 13)

This catches:
- Missing fields in serialization
- Incorrect field ordering
- Padding or alignment issues
- Endianness problems

## Manual Tests

Manual tests complement generated tests by verifying specific functionality and edge cases that require targeted assertions.

### Setting Manual Test Structure

The manual setting tests use a macro pattern for consistency:

```mermaid
graph TB
    MACRO["read_mysetting! macro<br/>test_mysetting.rs:12-24"]
    MACRO --> LOAD["include_bytes!"]
    MACRO --> READ["Setting::read"]
    MACRO --> MATCH["Match SettingData<br/>Extract MySetting"]
    
    TEST1["read_mysetting_default<br/>line 27"]
    TEST2["read_mysetting_autocuelevel_36<br/>line 33"]
    TEST3["read_mysetting_jogmode_cdj<br/>line 93"]
    
    TEST1 -.uses.- MACRO
    TEST2 -.uses.- MACRO
    TEST3 -.uses.- MACRO
    
    TEST1 --> ASSERT1["assert_eq!<br/>MySetting::default()"]
    TEST2 --> ASSERT2["assert_eq!<br/>AutoCueLevel::Minus36dB"]
    TEST3 --> ASSERT3["assert_eq!<br/>JogMode::CDJ"]
```

Sources: [tests/test_mysetting.rs:12-24](), [tests/test_mysetting.rs:26-222]()

### Manual Test Organization

Manual tests are organized by setting type:

| Test File | Setting Type | Test Pattern |
|-----------|--------------|--------------|
| `tests/test_mysetting.rs` | `MySetting` | Field-specific assertions |
| `tests/test_mysetting2.rs` | `MySetting2` | Field-specific assertions |
| `tests/test_djmmysetting.rs` | `DJMMySetting` | Field-specific assertions |

Each test file follows this pattern:
1. **Macro Definition**: `read_{type}!` macro for loading and extracting (lines 12-24)
2. **Default Test**: Verifies default values (line 27)
3. **Field Tests**: One test per field/variant (lines 33+)

**Example Field Test Pattern:**

```rust
#[test]
fn read_mysetting_autocuelevel_36() {
    let data = read_mysetting!("../data/mysetting/autocuelevel_36/MYSETTING.DAT");
    assert_eq!(data.auto_cue_level, AutoCueLevel::Minus36dB);
}
```

Sources: [tests/test_mysetting.rs:33-36]()

### MySetting Test Coverage

The `test_mysetting.rs` file contains 53 tests covering these fields:

| Field | Variants Tested | Example Test |
|-------|-----------------|--------------|
| `auto_cue_level` | 4 | `read_mysetting_autocuelevel_36` |
| `auto_cue` | 1 | `read_mysetting_autocue_off` |
| `disc_slot_illumination` | 2 | `read_mysetting_discslotillumination_dark` |
| `hotcue_autoload` | 2 | `read_mysetting_hotcueautoload_off` |
| `hotcue_color` | 1 | `read_mysetting_hotcuecolor_on` |
| `jog_mode` | 1 | `read_mysetting_jogmode_cdj` |
| `jog_ring_brightness` | 2 | `read_mysetting_jogringbrightness_dark` |
| `jog_ring_indicator` | 1 | `read_mysetting_jogringindicator_off` |
| `language` | 3 | `read_mysetting_language_french` |
| `lcd_brightness` | 2 | `read_mysetting_lcdbrightness_1` |
| `master_tempo` | 1 | `read_mysetting_mastertempo_on` |
| `on_air_display` | 1 | `read_mysetting_onairdisplay_off` |
| `phase_meter` | 1 | `read_mysetting_phasemeter_type2` |
| `quantize` | 1 | `read_mysetting_quantize_off` |
| `quantize_beat_value` | 3 | `read_mysetting_quantize_eighth` |
| `slip_flashing` | 1 | `read_mysetting_slipflashing_off` |
| `sync` | 1 | `read_mysetting_sync_on` |
| `tempo_range` | 3 | `read_mysetting_temporange_16` |
| `time_mode` | 1 | `read_mysetting_timemode_elapsed` |

Sources: [tests/test_mysetting.rs:1-222]()

### MySetting2 Test Coverage

The `test_mysetting2.rs` file tests newer CDJ settings:

| Field | Variants Tested |
|-------|-----------------|
| `beat_jump_beat_value` | 3 |
| `jog_display_mode` | 3 |
| `jog_lcd_brightness` | 2 |
| `pad_button_brightness` | 2 |
| `vinyl_speed_adjust` | 2 |
| `waveform_divisions` | 1 |
| `waveform` | 1 |

Sources: [tests/test_mysetting2.rs:1-115]()

### DJMMySetting Test Coverage

The `test_djmmysetting.rs` file tests mixer-specific settings:

| Field | Variants Tested |
|-------|-----------------|
| `beat_fx_quantize` | 1 |
| `channel_fader_curve_long_fader` | 2 |
| `channel_fader_curve` | 2 |
| `crossfader_curve` | 2 |
| `headphones_mono_split` | 1 |
| `headphones_pre_eq` | 1 |
| `mic_low_cut` | 1 |
| `midi_button_type` | 1 |
| `midi_channel` | 3 |
| `display_brightness` | 3 |
| `indicator_brightness` | 2 |
| `talk_over_level` | 3 |
| `talk_over_mode` | 1 |

Sources: [tests/test_djmmysetting.rs:1-182]()

## Unit Test Binary Fixtures

The `data/pdb/unit_tests/` directory contains small binary fixtures for testing individual PDB page types:

```mermaid
graph LR
    FIXTURES["data/pdb/unit_tests/"]
    FIXTURES --> ALBUMS["albums_page.bin<br/>80 albums"]
    FIXTURES --> ARTISTS["artists_page.bin<br/>87 artists"]
    FIXTURES --> GENRES["genres_page.bin<br/>16 genres"]
    FIXTURES --> TRACKS["track_page.bin<br/>5 tracks"]
    
    ALBUMS -.used by.- PDB_TESTS["PDB Page Parsing Tests"]
    ARTISTS -.used by.- PDB_TESTS
    GENRES -.used by.- PDB_TESTS
    TRACKS -.used by.- PDB_TESTS
```

Sources: [data/pdb/unit_tests/albums_page.bin:1-1](), [data/pdb/unit_tests/artists_page.bin:1-1](), [data/pdb/unit_tests/genres_page.bin:1-1](), [data/pdb/unit_tests/track_page.bin:1-1]()

These fixtures allow testing of:
- **Page structure parsing**: Header, row groups, rows
- **String encoding**: DeviceSQLString in various contexts
- **Field layouts**: OffsetArrayContainer structures
- **Row relationships**: Foreign key references

The fixtures are minimal pages containing only the essential data to test each row type without requiring full database exports.

## Running Tests

### Running All Tests

```bash
cargo test
```

This executes:
1. Generated tests from `OUT_DIR/tests_*.rs`
2. Manual tests from `tests/test_*.rs`
3. Inline doc tests from library code

### Running Specific Test Suites

```bash
# Run only PDB tests
cargo test pdb

# Run only setting tests
cargo test setting

# Run only manual MySetting tests
cargo test test_mysetting

# Run a specific test
cargo test read_mysetting_default
```

### Test Filtering by File Path

Since generated tests use sanitized file paths as names, you can filter by path:

```bash
# Test only the empty export
cargo test complete_export_empty

# Test specific ANLZ files
cargo test USBANLZ
```

### Running Tests with Output

```bash
# Show println! output from tests
cargo test -- --nocapture

# Show test names as they run
cargo test -- --nocapture --test-threads=1
```

## Adding New Tests

### Adding Test Data for Generated Tests

To add new generated tests:

1. **Place file in appropriate directory**:
   ```
   data/complete_export/my_export/PIONEER/rekordbox/export.pdb
   ```

2. **Run build** (tests are generated automatically):
   ```bash
   cargo test
   ```

3. **Generated test name follows pattern**:
   ```
   pdb_data_complete_export_my_export_PIONEER_rekordbox_export_pdb
   ```

The build script automatically:
- Detects the new file via glob pattern
- Generates a test function with sanitized name
- Includes the test in the next build

Sources: [build.rs:20-40]()

### Adding Manual Tests for Settings

To add a new setting field test:

1. **Create test data directory**:
   ```
   data/mysetting/new_field_value/MYSETTING.DAT
   ```

2. **Add test function**:
   ```rust
   #[test]
   fn read_mysetting_new_field_value() {
       let data = read_mysetting!("../data/mysetting/new_field_value/MYSETTING.DAT");
       assert_eq!(data.new_field, NewFieldEnum::Value);
   }
   ```

3. **Run test**:
   ```bash
   cargo test read_mysetting_new_field_value
   ```

The macro handles file loading and type extraction, so tests only need to assert the expected field value.

Sources: [tests/test_mysetting.rs:12-24]()

### Adding Unit Tests for New Features

For new library features that don't fit the generated test pattern:

1. **Create test file**:
   ```
   tests/test_new_feature.rs
   ```

2. **Add test functions**:
   ```rust
   use rekordcrate::module::Type;
   
   #[test]
   fn test_new_feature() {
       let data = Type::new();
       assert_eq!(data.field, expected_value);
   }
   ```

3. **Run tests**:
   ```bash
   cargo test test_new_feature
   ```

No registration required; Cargo automatically discovers test files in `tests/`.

## Test Maintenance

### Updating Test Templates

When the test pattern needs to change:

1. **Edit template file**:
   ```
   tests/tests_pdb.rs.in
   ```

2. **Trigger rebuild**:
   ```bash
   cargo clean
   cargo test
   ```

The build script regenerates all tests using the new template.

Sources: [tests/tests_pdb.rs.in:1-24]()

### Regenerating Tests

Tests are automatically regenerated when:
- `build.rs` changes
- Template files (`.rs.in`) change
- Data directory contents change (via `cargo:rerun-if-changed=data`)

To force regeneration:
```bash
cargo clean
cargo build
```

Sources: [build.rs:46]()

### Test Data Best Practices

When adding test data:

1. **Use minimal examples**: Small files are faster to test
2. **Test edge cases**: Include boundary values, empty data, maximum values
3. **Use descriptive names**: Directory names become test names
4. **Document data source**: Add README in data directory if needed
5. **Verify roundtrip**: Setting tests should verify serialization

### Debugging Test Failures

When a generated test fails:

1. **Find the generated test file**:
   ```bash
   find target -name "tests_*.rs"
   ```

2. **Review the generated code**: Check the test implementation

3. **Locate the test data**: Path is in the test name

4. **Run with output**:
   ```bash
   cargo test failing_test_name -- --nocapture
   ```

5. **Add debug output**: Edit template to add more `println!` statements

For manual tests:

1. **Check the data file**: Verify it matches expected structure
2. **Verify enum variants**: Ensure assertion uses correct variant name
3. **Print parsed data**: Add `println!("{:#?}", data)` before assertion

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/changelog.yml](.github/workflows/changelog.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)

</details>



## Purpose and Scope

This page documents the Continuous Integration and Continuous Deployment (CI/CD) infrastructure for rekordcrate, implemented using GitHub Actions workflows. The pipeline automates code quality checks, testing across feature combinations, documentation generation, and package publishing to crates.io.

For information about the test generation system used by these workflows, see [Build System](#10.1). For pre-commit hooks used in local development, see [Contributing Guidelines](#10.4).

## Workflow Overview

The rekordcrate CI/CD pipeline consists of four GitHub Actions workflows that run at different stages of the development lifecycle:

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH["git push"]
        PR["Pull Request"]
        MAIN_PUSH["Push to main"]
        TAG["Tag (v*)"]
    end
    
    subgraph "Workflows"
        PRECOMMIT["pre-commit.yml<br/>Code Quality"]
        BUILD["build.yml<br/>Build & Test"]
        DOCS["docs.yml<br/>Documentation"]
        CHANGELOG["changelog.yml<br/>Changelog"]
    end
    
    subgraph "Jobs"
        PRECOMMIT_JOB["pre-commit job<br/>Format & Lint"]
        FEATURES["cargo-toml-features job<br/>Generate Combinations"]
        BUILD_JOB["build job<br/>Matrix Build"]
        PUBLISH["publish job<br/>crates.io"]
        DOCS_JOB["docs job<br/>cargo doc"]
        CHANGELOG_JOB["docs job<br/>git-cliff"]
    end
    
    subgraph "Outputs"
        PATCH["Patch Artifact"]
        CRATES_IO["crates.io Package"]
        GH_PAGES["GitHub Pages"]
        CHANGELOG_FILE["CHANGELOG.md"]
    end
    
    PUSH --> PRECOMMIT
    PR --> PRECOMMIT
    PUSH --> BUILD
    PR --> BUILD
    MAIN_PUSH --> DOCS
    MAIN_PUSH --> CHANGELOG
    TAG --> BUILD
    
    PRECOMMIT --> PRECOMMIT_JOB
    BUILD --> FEATURES
    FEATURES --> BUILD_JOB
    BUILD_JOB --> PUBLISH
    DOCS --> DOCS_JOB
    CHANGELOG --> CHANGELOG_JOB
    
    PRECOMMIT_JOB -.on failure.-> PATCH
    PUBLISH -.on tag.-> CRATES_IO
    DOCS_JOB --> GH_PAGES
    CHANGELOG_JOB --> CHANGELOG_FILE
```

**Sources:** [.github/workflows/pre-commit.yml:1-48](), [.github/workflows/build.yml:1-62](), [.github/workflows/docs.yml:1-68](), [.github/workflows/changelog.yml:1-45]()

## Pre-commit Workflow

The `pre-commit.yml` workflow enforces code quality standards using the pre-commit framework.

### Trigger Conditions

The workflow runs on all pushes and pull requests:

```yaml
on:
    push:
    pull_request:
```

**Sources:** [.github/workflows/pre-commit.yml:4-6]()

### Workflow Steps

| Step | Action | Purpose |
|------|--------|---------|
| Check out repository | `actions/checkout@v5` | Clone the repository with `persist-credentials: false` for security |
| Generate Cargo.lock | `actions-rs/cargo@v1` | Create lock file if missing, ensuring reproducible builds |
| Set up Python | `actions/setup-python@v6` | Install Python for pre-commit hooks |
| Detect code style issues | `pre-commit/action@v3.0.1` | Run configured pre-commit hooks (skips `no-commit-to-branch`) |
| Generate patch file | Shell script | Create patch file from git diff if checks fail |
| Upload patch artifact | `actions/upload-artifact@v4` | Upload patch file for developers to apply locally |

**Sources:** [.github/workflows/pre-commit.yml:16-47]()

### Patch Artifact Generation

When pre-commit checks fail and make auto-fixable changes, the workflow generates a patch file that developers can download and apply:

```mermaid
graph LR
    FAILURE["Pre-commit Failure"]
    DIFF["git diff-index -p HEAD"]
    CHECK["Check if patch non-empty"]
    ENV["Set UPLOAD_PATCH_FILE"]
    UPLOAD["Upload Artifact"]
    
    FAILURE --> DIFF
    DIFF --> CHECK
    CHECK -.if non-empty.-> ENV
    ENV --> UPLOAD
```

The patch file is named `pre-commit.patch` and stored as a GitHub Actions artifact.

**Sources:** [.github/workflows/pre-commit.yml:34-47]()

## Build Workflow

The `build.yml` workflow is the primary CI pipeline, testing all feature combinations and publishing releases.

### Workflow Structure

```mermaid
graph TB
    subgraph "Job 1: cargo-toml-features"
        CHECKOUT1["Check out repository"]
        ANALYZE["Holzhaus/cargo-toml-features-action"]
        OUTPUT["Output: feature-combinations JSON"]
    end
    
    subgraph "Job 2: build (matrix)"
        CHECKOUT2["Check out repository"]
        RUST["Print Rust version"]
        DRY_RUN["cargo publish --dry-run"]
        TEST["cargo test"]
        BENCH["cargo bench"]
        DOC["cargo doc"]
    end
    
    subgraph "Job 3: publish"
        CHECKOUT3["Check out repository"]
        PUBLISH["cargo publish"]
    end
    
    CHECKOUT1 --> ANALYZE
    ANALYZE --> OUTPUT
    OUTPUT -.needs.-> CHECKOUT2
    CHECKOUT2 --> RUST
    RUST --> DRY_RUN
    DRY_RUN --> TEST
    TEST --> BENCH
    BENCH --> DOC
    DOC -.if tag.-> CHECKOUT3
    CHECKOUT3 --> PUBLISH
```

**Sources:** [.github/workflows/build.yml:1-62]()

### Feature Matrix Generation

The `cargo-toml-features` job dynamically generates all valid feature combinations using a custom GitHub Action:

```yaml
- name: Determine Cargo Features
  id: cargo-toml-features
  uses: Holzhaus/cargo-toml-features-action@3afa751aae4071b2d1ca1c5fa42528a351c995f4
```

This action parses `Cargo.toml` and outputs a JSON array of feature combinations that respect mutual exclusions and dependencies. The build job consumes this output via the matrix strategy:

```yaml
strategy:
    matrix:
        features: ${{ fromJson(needs.cargo-toml-features.outputs.feature-combinations) }}
```

**Sources:** [.github/workflows/build.yml:7-21](), [.github/workflows/build.yml:28-30]()

### Build Job Execution

Each matrix job builds and tests a specific feature combination:

| Command | Purpose | Flags |
|---------|---------|-------|
| `cargo publish --dry-run` | Verify package can be published | `--locked --no-default-features --features "${CRATE_FEATURES}"` |
| `cargo test` | Run all tests with feature set | `--locked --no-default-features --features "${CRATE_FEATURES}"` |
| `cargo bench` | Run benchmarks | `--locked --no-default-features --features "${CRATE_FEATURES}"` |
| `cargo doc` | Generate documentation | `--no-deps --locked --no-default-features --features "${CRATE_FEATURES}"` |

The `CRATE_FEATURES` environment variable is constructed from the matrix features array:

```yaml
env:
    CRATE_FEATURES: ${{ join(matrix.features, ',') }}
```

**Sources:** [.github/workflows/build.yml:31-47]()

### Publishing to crates.io

The `publish` job only runs when a tag is pushed:

```yaml
if: startsWith(github.ref, 'refs/tags/')
```

It publishes the package to crates.io using the `CRATES_IO_TOKEN` secret:

```yaml
- name: Publish Package
  run: cargo publish --locked
  env:
      CARGO_REGISTRY_TOKEN: ${{ secrets.CRATES_IO_TOKEN }}
```

**Sources:** [.github/workflows/build.yml:49-61]()

## Documentation Workflow

The `docs.yml` workflow generates API documentation and deploys it to GitHub Pages on every push to the `main` branch.

### Documentation Generation Process

```mermaid
graph LR
    CHECKOUT["Check out repository"]
    RUSTC["Print Rust version"]
    CARGO_DOC["cargo doc --all-features --no-deps"]
    INDEX["Generate index.html<br/>Python script"]
    DEPLOY["peaceiris/actions-gh-pages@v4"]
    PAGES["GitHub Pages<br/>gh-pages branch"]
    
    CHECKOUT --> RUSTC
    RUSTC --> CARGO_DOC
    CARGO_DOC --> INDEX
    INDEX --> DEPLOY
    DEPLOY --> PAGES
```

**Sources:** [.github/workflows/docs.yml:1-68]()

### Index File Generation

The workflow generates a redirect index file using a Python script embedded in the workflow:

```python
doc = f"""<!DOCTYPE html>
<html>
  <head>
    <title>Redirecting to https://{owner}.github.io/{repository}/{package}/</title>
    <meta charset="utf-8">
    <meta http-equiv="refresh" content="0; URL=https://{owner}.github.io/{repository}/{package}/">
    <link rel="canonical" href="https://{owner}.github.io/{repository}/{package}/">
  </head>
</html>"""
```

This creates a redirect from the root documentation URL to the package-specific documentation.

**Sources:** [.github/workflows/docs.yml:30-61]()

### GitHub Pages Deployment

The workflow uses `peaceiris/actions-gh-pages@v4` to deploy documentation:

```yaml
- name: Deploy to GitHub Pages
  uses: peaceiris/actions-gh-pages@v4
  with:
      github_token: ${{ secrets.GITHUB_TOKEN }}
      publish_dir: target/doc
```

This action commits the `target/doc` directory to the `gh-pages` branch, which GitHub Pages serves automatically.

**Sources:** [.github/workflows/docs.yml:63-67]()

## Changelog Workflow

The `changelog.yml` workflow automatically updates the changelog using `git-cliff` whenever changes are merged to `main`.

### Workflow Steps

```mermaid
graph TB
    TRIGGER["Push to main"]
    CHECKOUT["Check out repository<br/>fetch-depth: 0"]
    CACHE["Swatinem/rust-cache@v2"]
    INSTALL["cargo install git-cliff 0.9.2"]
    GENERATE["git-cliff --output CHANGELOG.md"]
    CHECK["Check for changes<br/>git diff --quiet"]
    COMMIT["EndBug/add-and-commit@v9"]
    
    TRIGGER --> CHECKOUT
    CHECKOUT --> CACHE
    CACHE --> INSTALL
    INSTALL --> GENERATE
    GENERATE --> CHECK
    CHECK -.if dirty.-> COMMIT
```

**Sources:** [.github/workflows/changelog.yml:1-45]()

### Change Detection and Commit

The workflow checks if `git-cliff` made any changes:

```yaml
- name: Check if changes any changes were made
  run: echo "GIT_DIRTY=$(git diff --quiet ; printf "%d" "$?")" >> "${GITHUB_ENV}"

- name: Commit new changelog
  uses: EndBug/add-and-commit@v9
  if: env.GIT_DIRTY != null && env.GIT_DIRTY != '0'
  with:
      add: CHANGELOG.md
      message: 'chore(changelog): Update changelog after merge'
```

This ensures the workflow only commits when there are actual changes to the changelog, avoiding empty commits.

**Sources:** [.github/workflows/changelog.yml:36-44]()

### Repository Permissions

The changelog workflow requires write access to the repository:

```yaml
permissions:
    contents: write
```

The checkout action uses `persist-credentials: true` to allow `EndBug/add-and-commit` to push changes:

```yaml
- name: Check out repository
  uses: actions/checkout@v5
  with:
      fetch-depth: 0
      persist-credentials: true  # Required by EndBug/add-and-commit
```

**Sources:** [.github/workflows/changelog.yml:15-22]()

## Permissions Model

All workflows follow the principle of least privilege, explicitly declaring required permissions:

| Workflow | Default Permissions | Job-Specific Permissions |
|----------|-------------------|-------------------------|
| pre-commit | `{}` (none) | `contents: read` |
| build | `{}` (none) | `contents: read` |
| docs | `{}` (none) | `contents: write`, `pages: write` |
| changelog | `{}` (none) | `contents: write` |

**Sources:** [.github/workflows/pre-commit.yml:8-14](), [.github/workflows/build.yml:4-11](), [.github/workflows/docs.yml:9-17](), [.github/workflows/changelog.yml:9-16]()

## Workflow Dependencies

The workflows are designed to be independent except for the build workflow's internal job dependencies:

```mermaid
graph TB
    subgraph "Independent Workflows"
        PC["pre-commit.yml"]
        DOCS["docs.yml"]
        CL["changelog.yml"]
    end
    
    subgraph "build.yml Internal Dependencies"
        FEATURES["cargo-toml-features"]
        BUILD["build<br/>(matrix)"]
        PUBLISH["publish"]
        
        FEATURES -->|needs| BUILD
        BUILD -->|needs| PUBLISH
    end
    
    PC -.parallel.-> BUILD
    PC -.parallel.-> DOCS
    PC -.parallel.-> CL
```

The `needs` keyword creates explicit dependencies within the build workflow:

```yaml
build:
    needs: cargo-toml-features
    
publish:
    needs: build
```

**Sources:** [.github/workflows/build.yml:24](), [.github/workflows/build.yml:50]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codespellignore](.codespellignore)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/changelog.yml](.github/workflows/changelog.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.gitlint](.gitlint)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.sourceheaders.toml](.sourceheaders.toml)
- [data/xml/database.xml](data/xml/database.xml)
- [src/xml.rs](src/xml.rs)
- [tests/tests_xml.rs.in](tests/tests_xml.rs.in)

</details>



This document provides guidelines for contributing code to rekordcrate, including code quality tools, pre-commit hooks, commit message standards, and the contribution workflow. This page focuses on the practical setup and enforcement of code standards; for information about the automated testing infrastructure, see [Testing](#10.2), and for CI/CD pipeline details, see [CI/CD Pipeline](#10.3).

## Code Quality Infrastructure

rekordcrate enforces code quality through a multi-layered approach combining local pre-commit hooks and CI validation. The system ensures that code meets quality standards before it enters the main branch.

### Code Quality Tools Overview

```mermaid
graph TB
    subgraph "Developer Workstation"
        DEV["Developer"]
        DEV -->|git commit| PRECOMMIT["pre-commit framework"]
    end
    
    subgraph "Pre-commit Hooks"
        PRECOMMIT --> RUST_FMT["rustfmt<br/>Code Formatting"]
        PRECOMMIT --> CLIPPY["clippy<br/>Linting"]
        PRECOMMIT --> CODESPELL["codespell<br/>Spell Checking"]
        PRECOMMIT --> YAMLFMT["yamlfmt<br/>YAML Formatting"]
        PRECOMMIT --> GITLINT["gitlint<br/>Commit Message Validation"]
        PRECOMMIT --> GITLEAKS["gitleaks<br/>Secret Scanning"]
        PRECOMMIT --> ZIZMOR["zizmor<br/>GitHub Actions Security"]
        PRECOMMIT --> SOURCEHEADERS["sourceheaders<br/>License Headers"]
        PRECOMMIT --> GENERIC["Generic Hooks<br/>check-json, check-toml, etc."]
    end
    
    subgraph "CI Pipeline"
        PUSH["git push"] --> GH_PRECOMMIT["pre-commit workflow"]
        GH_PRECOMMIT --> SAME_CHECKS["Same checks as local"]
        SAME_CHECKS --> PATCH["Generate patch artifact<br/>if failures"]
    end
    
    RUST_FMT -->|blocks commit| FAIL["Commit Failed"]
    CLIPPY -->|blocks commit| FAIL
    CODESPELL -->|blocks commit| FAIL
    RUST_FMT -->|passes| SUCCESS["Commit Succeeds"]
    CLIPPY -->|passes| SUCCESS
    
    SUCCESS --> PUSH
    
    style PRECOMMIT fill:#f9f9f9,stroke:#333,stroke-width:2px
    style GH_PRECOMMIT fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [.pre-commit-config.yaml:1-64](), [.github/workflows/pre-commit.yml:1-48]()

## Pre-commit Hook Configuration

The project uses the [pre-commit](https://pre-commit.com/) framework to manage and execute code quality checks. The configuration file [.pre-commit-config.yaml]() defines all hooks that run before each commit.

### Hook Categories

| Category | Hooks | Purpose |
|----------|-------|---------|
| **File Integrity** | `check-case-conflict`, `check-symlinks`, `destroyed-symlinks`, `check-merge-conflict` | Detect filesystem and merge issues |
| **Format Validation** | `check-json`, `check-toml`, `check-xml`, `check-yaml` | Validate structured file formats |
| **Text Formatting** | `end-of-file-fixer`, `fix-byte-order-marker`, `trailing-whitespace`, `mixed-line-ending` | Normalize text file formatting |
| **Security** | `gitleaks`, `zizmor`, `forbid-new-submodules` | Detect secrets and security issues |
| **Rust Code Quality** | `fmt`, `clippy` | Format and lint Rust code |
| **Spell Checking** | `codespell` | Catch spelling errors |
| **License Compliance** | `sourceheaders` | Ensure source file headers |
| **Commit Standards** | `gitlint` | Validate commit messages |
| **YAML Formatting** | `yamlfmt` | Format YAML files |
| **Python Formatting** | `black` | Format Python code (build scripts) |

**Sources:** [.pre-commit-config.yaml:4-61]()

### Rust-Specific Hooks

The most critical hooks for Rust development are:

#### rustfmt (Code Formatting)

```yaml
- id: fmt
  args: [--all, --]
```

Formats all Rust code using `rustfmt` with default settings. This ensures consistent code style across the codebase.

**Sources:** [.pre-commit-config.yaml:48-49]()

#### clippy (Linting)

```yaml
- id: clippy
  args: [--locked, --workspace, --all-features, --all-targets, --, -D, warnings]
```

Runs `clippy` with strict settings:
- `--locked`: Uses `Cargo.lock` to ensure reproducible builds
- `--workspace`: Checks all workspace members
- `--all-features`: Tests all feature combinations
- `--all-targets`: Includes tests, benches, examples
- `-D warnings`: Treats all warnings as errors

**Sources:** [.pre-commit-config.yaml:50-51]()

### Security Hooks

#### gitleaks

Scans for accidentally committed secrets (API keys, passwords, tokens). This hook prevents sensitive data from entering the repository.

**Sources:** [.pre-commit-config.yaml:37-40]()

#### zizmor

Audits GitHub Actions workflows for security vulnerabilities and misconfigurations. This ensures the CI/CD pipeline follows security best practices.

**Sources:** [.pre-commit-config.yaml:41-44]()

### Source Header Enforcement

The `sourceheaders` hook ensures all source files have proper license headers:

```yaml
- id: sourceheaders
  exclude: ^data/.*$
```

Configuration is in [.sourceheaders.toml:1-6]():

```toml
[general]
license = "MPL-2.0"
copyright_holder = "Jan Holthuis <jan.holthuis@rub.de>"
prefer_inline = true
width = 99
```

Files in the `data/` directory are excluded as they contain test data, not source code.

**Sources:** [.pre-commit-config.yaml:52-56](), [.sourceheaders.toml:1-6]()

### Spell Checking

The `codespell` hook catches spelling errors in code and documentation:

```yaml
- id: codespell
  args: [--ignore-words=.codespellignore]
  exclude: ^(CHANGELOG\.md|data/.*)$
```

The [.codespellignore:1-3]() file contains deliberate exceptions:
```
crate
ser
```

These are technical terms that codespell would incorrectly flag as misspellings.

**Sources:** [.pre-commit-config.yaml:22-28](), [.codespellignore:1-3]()

## Commit Message Standards

Commit messages must follow the [Conventional Commits](https://www.conventionalcommits.org/) specification, enforced by `gitlint`.

### Allowed Commit Types

The [.gitlint:1-15]() configuration specifies valid commit types:

```
types=fix,feat,chore,docs,style,refactor,perf,test,revert,ci,build
```

| Type | Description | Example |
|------|-------------|---------|
| `fix` | Bug fixes | `fix(pdb): Handle empty page groups correctly` |
| `feat` | New features | `feat(anlz): Add SongStructure section parsing` |
| `chore` | Maintenance tasks | `chore: Update dependencies` |
| `docs` | Documentation changes | `docs: Update PDB format documentation` |
| `style` | Code style changes (non-functional) | `style: Run rustfmt on all files` |
| `refactor` | Code refactoring | `refactor(pdb): Simplify row parsing logic` |
| `perf` | Performance improvements | `perf(anlz): Optimize waveform rendering` |
| `test` | Test additions/changes | `test: Add unit tests for DeviceSQLString` |
| `revert` | Revert previous commits | `revert: Revert "feat: Add experimental feature"` |
| `ci` | CI/CD changes | `ci: Update GitHub Actions workflows` |
| `build` | Build system changes | `build: Update Cargo.toml dependencies` |

### Commit Message Format

```
<type>(<optional scope>): <description>

[optional body]

[optional footer(s)]
```

The configuration allows commits without a body ([.gitlint:3]()):
```
ignore=body-is-missing
```

**Sources:** [.gitlint:1-15]()

## GitHub Actions Integration

The pre-commit checks run automatically in CI via the `pre-commit` workflow.

### Pre-commit Workflow

```mermaid
graph LR
    subgraph "Trigger Events"
        PUSH["push event"]
        PR["pull_request event"]
    end
    
    subgraph "Workflow Steps"
        CHECKOUT["actions/checkout@v5"]
        LOCKFILE["Generate Cargo.lock"]
        PYTHON["Setup Python"]
        PRECOMMIT["Run pre-commit/action"]
        CHECK_FAIL{"Failure?"}
        DIFF["Generate patch file"]
        UPLOAD["Upload patch artifact"]
    end
    
    PUSH --> CHECKOUT
    PR --> CHECKOUT
    CHECKOUT --> LOCKFILE
    LOCKFILE --> PYTHON
    PYTHON --> PRECOMMIT
    PRECOMMIT --> CHECK_FAIL
    CHECK_FAIL -->|Yes| DIFF
    DIFF --> UPLOAD
    CHECK_FAIL -->|No| SUCCESS["Success"]
    
    style PRECOMMIT fill:#f9f9f9,stroke:#333,stroke-width:2px
    style DIFF fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Key Features:**

1. **Automatic Lockfile Generation**: The workflow generates `Cargo.lock` if it doesn't exist ([.github/workflows/pre-commit.yml:21-24]())
2. **Patch Artifact**: If checks fail, the workflow generates a patch file showing required changes ([.github/workflows/pre-commit.yml:34-47]())
3. **Skip Protection**: The `no-commit-to-branch` hook is skipped in CI to allow GitHub's branch protection to handle this ([.github/workflows/pre-commit.yml:32]())

**Sources:** [.github/workflows/pre-commit.yml:1-48]()

## Setting Up Your Development Environment

### Initial Setup

1. **Install pre-commit framework**:
   ```bash
   pip install pre-commit
   ```

2. **Install git hooks**:
   ```bash
   pre-commit install
   pre-commit install --hook-type commit-msg
   ```

3. **Verify installation**:
   ```bash
   pre-commit run --all-files
   ```

### Running Checks Manually

Run all hooks on all files:
```bash
pre-commit run --all-files
```

Run specific hook:
```bash
pre-commit run fmt --all-files
pre-commit run clippy --all-files
```

Run only on staged files (what git commit would check):
```bash
pre-commit run
```

### Updating Hook Versions

Update all hooks to latest versions:
```bash
pre-commit autoupdate
```

## Contribution Workflow

```mermaid
graph TB
    subgraph "Local Development"
        FORK["Fork repository"]
        CLONE["Clone fork"]
        BRANCH["Create feature branch"]
        CODE["Write code"]
        PRECOMMIT_INSTALL["Install pre-commit hooks"]
        COMMIT["git commit"]
        PRECOMMIT_RUN["Pre-commit hooks run"]
        FIX_LOCAL["Fix issues locally"]
        PUSH["git push"]
    end
    
    subgraph "GitHub"
        PR["Open Pull Request"]
        CI_PRECOMMIT["Pre-commit workflow"]
        CI_BUILD["Build workflow"]
        REVIEW["Code Review"]
        MERGE["Merge to main"]
    end
    
    subgraph "Post-Merge"
        CHANGELOG_GEN["Generate Changelog"]
        DOCS_GEN["Generate Docs"]
        DOCS_DEPLOY["Deploy to GitHub Pages"]
    end
    
    FORK --> CLONE
    CLONE --> PRECOMMIT_INSTALL
    PRECOMMIT_INSTALL --> BRANCH
    BRANCH --> CODE
    CODE --> COMMIT
    COMMIT --> PRECOMMIT_RUN
    PRECOMMIT_RUN -->|Fails| FIX_LOCAL
    FIX_LOCAL --> COMMIT
    PRECOMMIT_RUN -->|Passes| PUSH
    PUSH --> PR
    PR --> CI_PRECOMMIT
    PR --> CI_BUILD
    CI_PRECOMMIT -->|Passes| REVIEW
    CI_BUILD -->|Passes| REVIEW
    REVIEW -->|Approved| MERGE
    MERGE --> CHANGELOG_GEN
    MERGE --> DOCS_GEN
    DOCS_GEN --> DOCS_DEPLOY
    
    style PRECOMMIT_RUN fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CI_PRECOMMIT fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [.pre-commit-config.yaml:1-64](), [.github/workflows/pre-commit.yml:1-48](), [.github/workflows/build.yml:1-62](), [.github/workflows/docs.yml:1-68](), [.github/workflows/changelog.yml:1-45]()

### Step-by-Step Process

1. **Fork and Clone**
   ```bash
   git clone https://github.com/YOUR_USERNAME/rekordcrate.git
   cd rekordcrate
   ```

2. **Install Pre-commit**
   ```bash
   pre-commit install
   pre-commit install --hook-type commit-msg
   ```

3. **Create Feature Branch**
   ```bash
   git checkout -b feat/your-feature-name
   ```

4. **Make Changes**
   - Write your code following existing patterns
   - Add tests for new functionality (see [Testing](#10.2))
   - Update documentation as needed

5. **Test Locally**
   ```bash
   cargo test --all-features
   cargo clippy --all-features --all-targets -- -D warnings
   ```

6. **Commit Changes**
   ```bash
   git add .
   git commit -m "feat(module): Add new feature"
   ```
   Pre-commit hooks will run automatically. If they fail, fix the issues and commit again.

7. **Push to Your Fork**
   ```bash
   git push origin feat/your-feature-name
   ```

8. **Open Pull Request**
   - Navigate to the original repository on GitHub
   - Click "New Pull Request"
   - Select your feature branch
   - Fill out the PR template

9. **CI Validation**
   - The `pre-commit` workflow validates code quality
   - The `build` workflow tests all feature combinations (see [CI/CD Pipeline](#10.3))
   - If CI fails, the pre-commit workflow provides a patch artifact

10. **Address Review Comments**
    - Make requested changes
    - Push additional commits to the same branch
    - CI will re-run automatically

## Handling Pre-commit Failures

### Local Failures

When pre-commit hooks fail locally, the commit is blocked. Fix the issues and try again:

1. **View what failed**: The hook output shows which check failed
2. **Run specific hook**: `pre-commit run <hook-id> --all-files`
3. **Fix automatically**: Many hooks (fmt, yamlfmt, etc.) auto-fix issues
4. **Stage fixes**: `git add .`
5. **Retry commit**: `git commit`

### CI Failures

When the GitHub Actions pre-commit workflow fails:

1. **Download patch artifact**: Available in the workflow run's "Artifacts" section
2. **Apply patch locally**:
   ```bash
   git apply pre-commit.patch
   git add .
   git commit --amend --no-edit
   git push --force
   ```

Alternatively, run pre-commit locally to see and fix issues:
```bash
pre-commit run --all-files
```

**Sources:** [.github/workflows/pre-commit.yml:34-47]()

## CI Configuration Details

### Pre-commit CI Optimization

The [.pre-commit-config.yaml:62-64]() includes a CI-specific configuration:

```yaml
ci:
    skip: [fmt, clippy]
```

This skips `fmt` and `clippy` on pre-commit.ci (the pre-commit.com CI service) because:
1. These tools require Rust toolchain installation
2. The GitHub Actions workflow handles these checks more efficiently
3. pre-commit.ci is used for other language checks (Python, YAML, etc.)

**Sources:** [.pre-commit-config.yaml:62-64]()

## Best Practices

### Code Style

1. **Always run rustfmt**: `cargo fmt --all` before committing
2. **Fix clippy warnings**: `cargo clippy --all-features --all-targets -- -D warnings`
3. **Use meaningful variable names**: Follow Rust naming conventions
4. **Add documentation**: All public items should have doc comments

### Commit Practices

1. **Atomic commits**: Each commit should represent a single logical change
2. **Descriptive messages**: Explain *why* the change was made, not just *what* changed
3. **Reference issues**: Include issue numbers in commit messages when applicable
4. **Test before committing**: Run tests to ensure changes don't break functionality

### Testing

1. **Add tests for new features**: See [Testing](#10.2) for test infrastructure
2. **Update existing tests**: If behavior changes, update affected tests
3. **Run full test suite**: `cargo test --all-features` before pushing

### Documentation

1. **Update rustdoc**: Keep inline documentation current
2. **Update wiki pages**: If changing significant behavior, update relevant wiki pages
3. **Add examples**: Complex features should include usage examples

## Troubleshooting

### Pre-commit Hook Failures

**Problem**: Hooks fail with "command not found"
- **Solution**: Ensure required tools are installed (rustfmt, clippy, etc.)
- **Check**: `cargo fmt --version` and `cargo clippy --version`

**Problem**: `clippy` fails with many warnings
- **Solution**: Fix warnings one at a time, starting with the most critical
- **Tip**: Use `cargo clippy --fix` to auto-fix some issues

**Problem**: `gitlint` rejects commit message
- **Solution**: Ensure message follows conventional commit format
- **Format**: `type(scope): description`
- **Example**: `fix(pdb): Handle null values in rows`

### CI/CD Issues

**Problem**: CI passes locally but fails in GitHub Actions
- **Solution**: Ensure `Cargo.lock` is committed and up-to-date
- **Check**: The workflow generates lockfile if missing ([.github/workflows/pre-commit.yml:21-24]())

**Problem**: Feature combination tests fail
- **Solution**: Test with `--no-default-features` and `--all-features` locally
- **See**: [Build System](#10.1) for feature testing details

**Sources:** [.github/workflows/pre-commit.yml:21-24](), [.github/workflows/build.yml:40-47]()