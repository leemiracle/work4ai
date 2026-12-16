<!-- source: DeepWiki mcp.deepwiki.com · repo Holzhaus/rekordcrate · page 9 API Reference · fetched 2026-11-16 -->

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

