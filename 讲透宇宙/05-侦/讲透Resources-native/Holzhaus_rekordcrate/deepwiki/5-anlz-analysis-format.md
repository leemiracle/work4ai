<!-- source: DeepWiki mcp.deepwiki.com · repo Holzhaus/rekordcrate · page 5 ANLZ Analysis Format · fetched 2026-11-16 -->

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

