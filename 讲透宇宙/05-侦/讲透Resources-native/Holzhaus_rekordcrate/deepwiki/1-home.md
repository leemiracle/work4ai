<!-- source: DeepWiki mcp.deepwiki.com · repo Holzhaus/rekordcrate · page 1 Home · fetched 2026-11-16 -->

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

