<!-- source: DeepWiki mcp.deepwiki.com · repo Holzhaus/rekordcrate · page 2 Getting Started · fetched 2026-11-16 -->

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

