<!-- source: DeepWiki mcp.deepwiki.com · repo Holzhaus/rekordcrate · page 7 XML Format · fetched 2026-11-16 -->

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

