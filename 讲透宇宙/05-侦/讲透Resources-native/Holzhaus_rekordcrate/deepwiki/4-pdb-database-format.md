<!-- source: DeepWiki mcp.deepwiki.com · repo Holzhaus/rekordcrate · page 4 PDB Database Format · fetched 2026-11-16 -->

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

