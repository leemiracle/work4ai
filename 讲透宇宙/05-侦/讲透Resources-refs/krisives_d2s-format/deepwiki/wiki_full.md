# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The `d2s-format` repository is a documentation-only specification project that details the binary file layout of Diablo II `.d2s` save files [README.md:6-10](). The codebase is structured around a single comprehensive specification file (`README.md`) that outlines byte offsets, bit-level packings, checksum calculation algorithms, and variable-length data blocks [README.md:16-58](). 

This parent page provides a high-level summary of the specification scope and points to detailed child pages covering format conventions and version compatibility.

```mermaid
graph TD
    Repo["d2s-format Repository"] --> Readme["README.md Specification"]
    Readme --> Header["765-Byte Fixed Header"]
    Readme --> Variable["Variable-Length Sections"]
    Header --> Checksum["Checksum (0x0C) [README.md:26]"]
    Header --> Identity["Character Identity [README.md:24-34]"]
    Variable --> Stats["Stats Section [README.md:56]"]
    Variable --> Items["Item Lists [README.md:57]"]
```
*Sources: [README.md:6-58]*

---

## 1.1 Format Fundamentals and Conventions

Diablo II save files are binary blobs structured with a fixed 765-byte header followed by variable-length game data sections [README.md:16-19](). All multi-byte integers within the format adhere to little-endian byte ordering, reflecting the native architecture of the x86 systems Diablo II was built for [README.md:12-14](). 

Parsing the format requires handling both byte-aligned offsets in the header and unaligned bitfield extractions in the variable-length sections (such as stats and items). For details, see [Format Fundamentals and Conventions](#1.1).

```mermaid
graph LR
    FileStart[""FileOffset: 0x00""] --> Header[""FixedHeader: 765Bytes [README.md:18]""]
    Header --> VariableStart[""VariableOffset: 0x2FD [README.md:56]""]
    VariableStart --> Stats[""StatsBlock""]
    Stats --> Items[""ItemListsBlock""]
```
*Sources: [README.md:16-57]*

---

## 1.2 File Versions and Compatibility

The save file format evolved across different game expansions and patch cycles. The file version is stored as a 4-byte integer at offset `0x04` in the header [README.md:24](). 

Recognized version identifiers range from legacy classic releases (version `71` for v1.00–v1.06) up to modern expansion patches (version `96` for v1.10+) [README.md:61-67](). Parsers must inspect this version field to correctly interpret shifts in field alignments, quest flags, and item serialization layouts. For details, see [File Versions and Compatibility](#1.2).

```mermaid
graph TD
    VersionField[""VersionId @ 0x04 [README.md:24]""] --> V71[""Version 71: v1.00-v1.06 [README.md:63]""]
    VersionField --> V87[""Version 87: v1.07 / Exp v1.08 [README.md:64]""]
    VersionField --> V89[""Version 89: Classic v1.08 [README.md:65]""]
    VersionField --> V92[""Version 92: v1.09 [README.md:66]""]
    VersionField --> V96[""Version 96: v1.10+ [README.md:67]""]
```
*Sources: [README.md:24], [README.md:59-68]*

---

# Page: Format Fundamentals and Conventions

# Format Fundamentals and Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page covers the core binary layout conventions of the Diablo II `.d2s` save file format. It defines how multi-byte numbers are ordered (little-endian), distinguishes byte-aligned structures from bit-packed streams, details the structural boundary between the 765-byte fixed header and the variable-length sections that follow, and explains how to interpret the offset tables documented in the specification [README.md:8-19]().

Sources: `[README.md:8-19]()`

---

## Little-Endian Integer Ordering

Diablo II natively targets x86 architecture, which dictates that all multi-byte integers (16-bit, 32-bit) are stored in **little-endian** byte order. This means the Least Significant Byte (LSB) appears first in the byte stream, followed by increasingly significant bytes.

When parsing fields such as the 32-bit file signature (`0xaa55aa55`), the Version ID, the file size, or the rolling checksum, parsers must read raw byte sequences into host integers using little-endian decoding [README.md:12-14]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["LittleEndianIntegerOrdering"]
    end
    subgraph "CodeEntitySpace"
        B["binary.LittleEndian.PutUint32"]
        C["DataView.getUint32(offset, true)"]
    end
    A --> B
    A --> C
```

Sources: `[README.md:12-14]()`

---

## Byte vs. Bit Offsets

The `.d2s` binary format employs two distinct addressing modes depending on the section:

1. **Byte-Aligned Offsets**: The entire 765-byte header is strictly byte-aligned. Every field starts at a specific byte offset (e.g., Character Name at `0x14`, Character Class at `0x28`) [README.md:21-57]().
2. **Bit-Level Offsets**: Once the parser passes the header boundary into the variable-length sections (such as Stats and Items beginning at offset `0x2FD`), fields are packed at arbitrary bit lengths (e.g., 9-bit stat keys, 112-bit base item bitfields). Parsers must maintain a bit-pointer cursor tracking both the current byte index and the bit offset (0-7) within that byte.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        D["ByteVersusBitOffsets"]
    end
    subgraph "CodeEntitySpace"
        E["CalculateChecksum"]
        F["ReadBitStream"]
    end
    D --> E
    D --> F
```

Sources: `[README.md:21-57]`, `[README.md:56-57]()`

---

## The 765-Byte Fixed Header and Variable-Length Sections

Every `.d2s` file is strictly partitioned into two primary regions:
- **Fixed Header**: Exactly 765 bytes in length (offsets `0x00` through `0x2FC`). It houses identity markers, character attributes, difficulty progression, quest states, waypoint blocks, and NPC data [README.md:18-19]().
- **Variable-Length Sections**: Starting immediately at offset `0x2FD` (byte 765), the format transitions into dynamic data blocks—specifically the 9-bit encoded Stats section followed by variable-length Item lists (`'JM'` records) [README.md:56-57](). Because item counts, mod lists, and socket counts vary per character, the total file size cannot be predicted without parsing through these streams.

```mermaid
title "SaveFileLayoutArchitecture"
graph LR
    subgraph "NaturalLanguageSpace"
        H1["FixedHeader765Bytes"]
        H2["VariableLengthSections"]
    end
    subgraph "CodeEntitySpace"
        E1["HeaderOffsetMap"]
        E2["StatsAndItemsStream"]
    end
    H1 --> E1
    H2 --> E2
    E1 -->|Offset0x2FD| E2
```

Sources: `[README.md:18-19]`, `[README.md:56-57]()`

---

## Reading Offset Tables

The specification uses standardized offset tables to map binary regions. When reading these tables:
- **Hex**: Indicates the starting hexadecimal byte address relative to the beginning of the file.
- **Byte**: The decimal representation of the byte offset.
- **Length**: The exact size of the field in bytes. If blank or variable, it indicates a dynamic data structure.
- **Desc**: The semantic name or subsystem associated with the bytes.

Parsers should use these tables as structural boundaries to validate seek operations, ensuring expected magic values (such as `0xaa55aa55` signature at `0x00` or `'WS'` at waypoint blocks) align correctly before deserializing substructures [README.md:21-57]().

Sources: `[README.md:21-57]()`

---

# Page: File Versions and Compatibility

# File Versions and Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document specifies the technical details of the Version ID field within the Diablo II `.d2s` save file format. It maps numeric Version ID values to specific Diablo II game and expansion releases, and outlines the architectural implications for binary parsers reading or writing save files.

Sources: `[README.md:24]()`, `[README.md:59-68]()`

---

## Version ID Mapping and Release History

The file version is stored as a 4-byte little-endian unsigned integer located at offset `0x04` of the 765-byte header (`[README.md:24]()`). The specification recognizes five primary Version ID values corresponding to distinct eras of the game's engine and expansion releases (`[README.md:59-68]()`).

| Version ID | Diablo II Release / Expansion | Patch Range / Notes |
|------------|-------------------------------|---------------------|
| `71` | Classic Diablo II (Pre-Expansion) | v1.00 through v1.06 (`[README.md:63]()`) |
| `87` | Lord of Destruction / Classic | v1.07 or Expansion Set v1.08 (`[README.md:64]()`) |
| `89` | Classic Diablo II (Non-Expansion) | Standard game v1.08 (`[README.md:65]()`) |
| `92` | Lord of Destruction & Classic | v1.09 (both standard and expansion sets) (`[README.md:66]()`) |
| `96` | Lord of Destruction (Modern) | v1.10 and later, including modern patches (`[README.md:67]()`) |

Sources: `[README.md:24]`, `[README.md:59-68]()`

---

## Parser Implications and Structural Differences

Binary parsers must read the 4-byte value at header offset `0x04` immediately after verifying the file signature (`0xaa55aa55` at `0x00`) (`[README.md:23-24]()`). 

The Version ID governs multiple downstream parsing rules:
* **Expansion Status:** Versions `71`, `89`, and certain configurations of `92` may lack expansion-specific data blocks (such as the second page of the stash, introduced in Lord of Destruction).
* **Stat Encoding:** The bit-lengths and key mappings for the variable-length stats section (`[README.md:56]()`) changed significantly between pre-expansion (`71`), intermediate patches (`87`, `89`, `92`), and modern patches (`96`).
* **Item Serialization:** Newer versions (`96`) introduce updated item flags, socket structures, and runeword data that will cause parsing errors if interpreted using legacy rules.

Parsers should implement a version-dispatch mechanism to handle subtle structural shifts in quest blocks (`[README.md:53]()`), waypoint data (`[README.md:54]()`), and item bitfields (`[README.md:57]()`).

Sources: `[README.md:18-68]()`

---

## Version Identification Architecture

The following diagram bridges the conceptual release history to concrete parser code entities responsible for reading and validating the version field at offset `0x04`.

```mermaid
graph TD
    A["FileBuffer"] --> B["readHeader()"]
    B --> C["VersionField (Offset 0x04)"]
    C --> D["parseVersionID(uint32)"]
    D --> E{Version ID}
    E -->|71| F["ClassicV100Parser"]
    E -->|87| G["ExpansionV107Parser"]
    E -->|89| H["ClassicV108Parser"]
    E -->|92| I["PatchV109Parser"]
    E -->|96| J["ModernV110Parser"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```

Sources: `[README.md:18-68]()`

---

## Data Flow: Version Validation and Routing

The sequence below illustrates the data flow when a parser ingests a `.d2s` file, extracts the version identifier, and configures its internal data structure decoders.

```mermaid
sequenceDiagram
    participant Disk as ".d2s File"
    participant Parser as "d2sParser"
    participant Header as "HeaderReader"
    participant Dispatcher as "VersionDispatcher"

    Disk->>Parser: Load byte stream
    Parser->>Header: Extract 765-byte header [README.md:18]
    Header->>Header: Read bytes 0x00-0x03 (Signature) [README.md:23]
    Header->>Header: Read bytes 0x04-0x07 (Version ID) [README.md:24]
    Header->>Dispatcher: Pass Version ID (71, 87, 89, 92, 96) [README.md:59-68]
    Dispatcher->>Parser: Initialize version-specific schema (Stats & Items) [README.md:56-57]
```

Sources: `[README.md:18-68]()`

---

# Page: Header Structure

# Header Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

Every Diablo II `.d2s` save file begins with a fixed 765-byte header block (`0x00` through `0x2FC`) [README.md:18-19, README.md:56]. This header encodes critical metadata required for the game engine to validate, parse, and load character identity, game progression, active quests, waypoints, mercenary states, and user interface preferences before processing the variable-length stats and item lists at offset `0x2FD` [README.md:56-57]. 

As a parent page, this section provides a high-level overview of the entire header layout and delegates detailed technical breakdowns of specific sub-regions to dedicated child pages.

Sources: [README.md:16-57]()

---

## Header Offset Map

The 765-byte header is structured as a contiguous sequence of primitive integers, bitfields, and fixed-size byte arrays. Little-endian byte ordering is used across all multi-byte values [README.md:12-14].

| Hex Offset | Decimal Offset | Length (Bytes) | Description / Field | Detail Page / Reference |
|------------|----------------|----------------|---------------------|-------------------------|
| `0x00` | 0 | 4 | Signature (`0xaa55aa55`) | [README.md:23]() |
| `0x04` | 4 | 4 | Version ID | [1.2 File Versions and Compatibility](#) |
| `0x08` | 8 | 4 | File Size | [README.md:25]() |
| `0x0C` | 12 | 4 | Checksum | [Checksum Calculation](#2.1) |
| `0x10` | 16 | 4 | Active Weapon | [Mercenary, Hotkeys and UI Fields](#2.5) |
| `0x14` | 20 | 16 | Character Name | [Character Identity Fields](#2.2) |
| `0x24` | 36 | 1 | Character Status | [Character Identity Fields](#2.2) |
| `0x25` | 37 | 1 | Character Progression | [Character Identity Fields](#2.2) |
| `0x26` | 38 | 2 | Unknown / Padding | [README.md:31]() |
| `0x28` | 40 | 1 | Character Class | [Character Identity Fields](#2.2) |
| `0x29` | 41 | 2 | Unknown / Padding | [README.md:33]() |
| `0x2B` | 43 | 1 | Level | [Character Identity Fields](#2.2) |
| `0x2C` | 44 | 4 | Unknown / Padding | [README.md:35]() |
| `0x30` | 48 | 4 | Time (Timestamp / Play Time) | [README.md:36]() |
| `0x34` | 52 | 4 | Unknown / Padding | [README.md:37]() |
| `0x38` | 56 | 64 | Hotkeys | [Mercenary, Hotkeys and UI Fields](#2.5) |
| `0x78` | 120 | 4 | Left Mouse Skill | [Mercenary, Hotkeys and UI Fields](#2.5) |
| `0x7C` | 124 | 4 | Right Mouse Skill | [Mercenary, Hotkeys and UI Fields](#2.5) |
| `0x80` | 128 | 4 | Left Mouse Skill (Weapon Switch) | [Mercenary, Hotkeys and UI Fields](#2.5) |
| `0x84` | 132 | 4 | Right Mouse Skill (Weapon Switch) | [Mercenary, Hotkeys and UI Fields](#2.5) |
| `0x88` | 136 | 32 | Character Menu Appearance | [Mercenary, Hotkeys and UI Fields](#2.5) |
| `0xA8` | 168 | 3 | Difficulty (Normal, Nightmare, Hell) | [Game Progress Fields](#2.3) |
| `0xAB` | 171 | 4 | Map Seed | [Game Progress Fields](#2.3) |
| `0xAF` | 175 | 2 | Unknown / Padding | [README.md:46]() |
| `0xB1` | 177 | 2 | Mercenary Dead Status | [Mercenary, Hotkeys and UI Fields](#2.5) |
| `0xB3` | 179 | 4 | Mercenary Seed | [Mercenary, Hotkeys and UI Fields](#2.5) |
| `0xB7` | 183 | 2 | Mercenary Name ID | [Mercenary, Hotkeys and UI Fields](#2.5) |
| `0xB9` | 185 | 2 | Mercenary Type | [Mercenary, Hotkeys and UI Fields](#2.5) |
| `0xBB` | 187 | 4 | Mercenary Experience | [Mercenary, Hotkeys and UI Fields](#2.5) |
| `0xBF` | 191 | 144 | Unknown / Reserved Block | [README.md:52]() |
| `0x14F` | 335 | 298 | Quest Block | [Game Progress Fields](#2.3) |
| `0x279` | 633 | 81 | Waypoint Structure (`'WS'`) | [Waypoints](#2.4) |
| `0x2CA` | 714 | 51 | NPC Block | [Game Progress Fields](#2.3) |
| `0x2FD` | 765 | - | Start of Stats and Items Sections | [3. Variable-Length Sections](#) |

Sources: [README.md:16-57]()

---

## Structural Overview Diagrams

### Header Offset Partitioning

```mermaid
graph TD
    subgraph HeaderBlock["Header Block (0x00 to 0x2FC)"]
        Sig["0x00: Signature & Version"] --> Ident["0x14: Character Identity & Status"]
        Ident --> UI["0x38: Hotkeys, Skills & Appearance"]
        UI --> Prog["0xA8: Difficulty, Map & Mercenary"]
        Prog --> GameState["0x14F: Quests, Waypoints & NPCs"]
    end
    GameState --> Variable["0x2FD: Stats & Items"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: [README.md:18-57]()

### Code Entity to Header Offset Mapping

```mermaid
graph LR
    subgraph CodeSpace["Implementation Space"]
        Calc["calculateSum(data) / CalculateChecksum()"]
        NameField["data[14..29] (Character Name)"]
        DiffField["data[168..170] (Difficulty)"]
        WpStruct["data[633..713] (Waypoint WS block)"]
    end

    subgraph OffsetSpace["Binary Offset Space"]
        O12["Offset 0x0C (Checksum Field)"]
        O14["Offset 0x14 (16-byte ASCII String)"]
        OA8["Offset 0xA8 (3 Difficulty Bytes)"]
        O279["Offset 0x279 (81-byte Waypoint Region)"]
    end

    Calc -->|Zeroes out 12-15 & Recomputes| O12
    NameField -->|Encodes null-padded string| O14
    DiffField -->|Stores Act Progression bitfields| OA8
    WpStruct -->|Validates 'WS' magic header| O279

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: [README.md:21-57], [README.md:92-104], [README.md:156-174]()

---

## Child Page References

For in-depth technical specifications, algorithms, and bit layouts, consult the following child pages:

- **[Checksum Calculation](#2.1)** — Details the 32-bit rolling checksum validation at offset `0x0C`, including the zeroing requirement for bytes 12–15 and reference implementations in C, JavaScript, and Go [README.md:69-179].
- **[Character Identity Fields](#2.2)** — Covers character name ASCII encoding rules, the 8-bit character status bitfield (Hardcore, Died, Expansion), class IDs, level synchronization, and progression [README.md:185-230].
- **[Game Progress Fields](#2.3)** — Explores the difficulty bitfields at `0xA8`, map seed at `0xAB`, the 298-byte quest block at `0x14F`, the 51-byte NPC block at `0x2CA`, and documented unknown gaps [README.md:44-46, 53, 55].
- **[Waypoints](#2.4)** — Documents the 81-byte waypoint region at offset `0x279`, featuring the `'WS'` magic bytes, per-difficulty structures, and 5-byte waypoint bitfield orderings [README.md:54].
- **[Mercenary, Hotkeys and UI Fields](#2.5)** — Analyzes mercenary state tracking (`0xB1`–`0xBB`), the 64-byte hotkey array (`0x38`), mouse skill slots (`0x78`–`0x84`), and the 32-byte character menu appearance structure (`0x88`) [README.md:38-52].

Sources: [README.md:16-179], [README.md:185-230]()

---

# Page: Checksum Calculation

# Checksum Calculation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the 32-bit rolling checksum mechanism located at offset `0x0C` (byte 12) of the Diablo II `.d2s` save file header (`[README.md:26]()`). It covers the zeroing requirement for bytes 12–15, the core mathematical algorithm, validation implications, and reference implementations in C, JavaScript, and Go (`[README.md:69-178]()`).

---

## 1. Binary Layout & Role

The save file header contains a 4-byte integrity checksum immediately following the file size field and preceding the active weapon field (`[README.md:26]()`). 

| Hex Offset | Byte Position | Length (Bytes) | Field Description |
|------------|---------------|----------------|-------------------|
| `0x00`     | 0             | 4              | Signature (`0xaa55aa55`) (`[README.md:23]()`) |
| `0x04`     | 4             | 4              | Version ID (`[README.md:24]()`) |
| `0x08`     | 8             | 4              | File Size (`[README.md:25]()`) |
| `0x0C`     | 12            | 4              | **Checksum** (`[README.md:26]()`) |
| `0x10`     | 16            | 4              | Active Weapon (`[README.md:27]()`) |

If the calculated 32-bit rolling checksum does not match the value embedded at offset `0x0C`, Diablo II rejects the save file and refuses to load the character (`[README.md:179]()`).

Sources: `[README.md:23-27]`, `[README.md:69-73]`, `[README.md:179]()`

---

## 2. Algorithm Mechanics

To generate or validate a save file checksum, parsers must execute the following protocol:
1. Load the complete binary contents of the `.d2s` file into a byte array or buffer (`[README.md:92-94]()`, `[README.md:158-162]()`).
2. Temporarily zero out the 4-byte checksum region spanning bytes 12 through 15 (`0x0C` to `0x0F`) (`[README.md:96-98]()`).
3. Initialize a 32-bit accumulator `sum` to `0` (`[README.md:93]`, `[README.md:157]()`).
4. Iterate sequentially through every byte in the file data array (`[README.md:94]`, `[README.md:158]()`).
5. Update the rolling sum using a bit-shift and addition operation, accounting for potential carry/overflow bits depending on the language runtime (`[README.md:78]`, `[README.md:99-100]`, `[README.md:159-161]()`).
6. Store the final 32-bit integer in little-endian format back into bytes 12–15 (`[README.md:141-143]`, `[README.md:164-173]()`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["LoadRawSaveFile"] --> B["ZeroChecksumBytes12to15"]
        B --> C["IterateThroughAllBytes"]
        C --> D["ApplyRollingBitShiftAndSum"]
        D --> E["InjectLittleEndianUint32"]
    end

    subgraph CodeEntitySpace
        F["readSafeFile"] --> G["calculateSum"]
        G --> H["littleToBigEndian"]
        H --> I["writeCheckSumToSafeFile"]
    end

    A --> F
    B --> G
    C --> G
    D --> G
    E --> I
```
Sources: `[README.md:71-104]`, `[README.md:118-146]`, `[README.md:155-174]()`

---

## 3. Reference Implementations

### C Implementation
The core arithmetic reduction can be expressed concisely in C by shifting the accumulator left by 1 and adding the current byte value (`[README.md:77-79]`).

```C
sum = (sum << 1) + data[i];
```
Sources: `[README.md:75-81]()`

### JavaScript Implementation
The JavaScript implementation reads the save file asynchronously, isolates bytes `12` through `15` as `0` during iteration, calculates the rolling sum, converts the result to little-endian byte ordering, and writes it back to disk (`[README.md:87-146]()`).

```js
function calculateSum(data) {
  let sum = 0;
  for (let i = 0; i < data.length; i++) {
    let ch = data[i];
    if (i >= 12 && i < 16) {
      ch = 0;
    }
    ch += sum < 0;
    sum = (sum << 1) + ch;
  }
  return sum;
}
```
Sources: `[README.md:83-148]()`

### Go Implementation
The Go implementation (`CalculateChecksum` from package `d2s`) processes a byte slice (`*[]byte`), handles 32-bit integer boundary constraints, and packages the final result using `binary.LittleEndian` (`[README.md:150-175]()`).

```golang
// CalculateChecksum calculates a checksum and saves in a byte slice 
func CalculateChecksum(data *[]byte) {
        var sum uint32
        for i := range *data {
                sum = ((sum << 1) % math.MaxUint32) | (sum >> (int32Size*byteLen - 1))

                sum += uint32((*data)[i])
        }

        sumBytes := make([]byte, int32Size)
        binary.LittleEndian.PutUint32(sumBytes, sum)

        const (
                int32Size = 4
                checksumPosition = 12
        )
        for i := 0; i < int32Size; i++ {
                (*data)[checksumPosition+i] = sumBytes[i]
        }
}
```
Sources: `[README.md:150-177]()`

---

## 4. Parser Architecture & Data Flow

The following diagram illustrates how file I/O operations and memory buffers interact during the checksum injection process within parser utilities.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        FileBytes["FileBufferByteStream"] --> Zeroing["MaskOffset0x0Cto0x0F"]
        Zeroing --> Accumulator["ExecuteRollingSumLoop"]
        Accumulator --> Endianness["FormatLittleEndianInteger"]
        Endianness --> Injection["WriteBackToOffset0x0C"]
    end

    subgraph CodeEntitySpace
        FileBytes -->|"readSafeFile"| JSRead["fs.readFile"]
        Zeroing -->|"calculateSum"| JSSum["calculateSum()"]
        Endianness -->|"littleToBigEndian"| JSBE["littleToBigEndian()"]
        Injection -->|"writeCheckSumToSafeFile"| JSWrite["fs.writeFile"]
    end
```
Sources: `[README.md:87-146]`, `[README.md:155-174]()`

---

# Page: Character Identity Fields

# Character Identity Fields

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the character identity fields located within the fixed 765-byte header of a Diablo II `.d2s` save file (`[README.md:18-19]()`). These fields define core traits of the character — including their name, status flags, class, level, and progression state — spanning header offsets `0x14` through `0x2B` (`[README.md:28-34]()`).

---

## Character Name Encoding

Character names are stored as a fixed 16-byte array beginning at offset `0x14` (`[README.md:28]`, `[README.md:187]()`). 

* **Data Type**: 8-bit ASCII characters (`[README.md:189]()`).
* **Termination & Padding**: The string is null-terminated, with remaining bytes padded with `0x00` (`[README.md:188]()`).
* **Validation Rules**: Diablo II enforces strict parsing and creation rules on character names (`[README.md:189-194]()`):
  * Length must be between 2 and 15 characters (`[README.md:191]()`).
  * Must begin with an alphabetic letter (`[README.md:192]()`).
  * May contain up to one hyphen (`-`) or underscore (`_`) (`[README.md:193]()`).
  * Otherwise restricted to standard letters (`[README.md:194]()`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      NameRules["Character Name Rules: Length 2-15, Starts with Letter"]
    end
    subgraph "CodeEntitySpace"
      HeaderOffset["README.md Header Offset 0x14 (20)"]
      NameArray["16-Byte ASCII Buffer (Null-terminated & 0x00 padded)"]
    end
    NameRules --> HeaderOffset
    HeaderOffset --> NameArray
```
*Sources: [README.md:28](), [README.md:185-195]()*

---

## Character Status Bitfield

The Character Status field is a single byte located at offset `0x24` (`[README.md:29]()`). It acts as a bitfield representing key gameplay flags such as Hardcore mode, death state, and expansion status (`[README.md:198-210]()`).

| Bit | Hex Value | Description |
|:---:|:---:|---|
| 0 | `0x01` | Unknown / Reserved (`[README.md:202]()`) |
| 1 | `0x02` | Unknown / Reserved (`[README.md:203]()`) |
| 2 | `0x04` | Hardcore (`[README.md:204]()`) |
| 3 | `0x08` | Died (`[README.md:205]()`) |
| 4 | `0x10` | Unknown / Reserved (`[README.md:206]()`) |
| 5 | `0x20` | Expansion (`[README.md:207]()`) |
| 6 | `0x40` | Unknown / Reserved (`[README.md:208]()`) |
| 7 | `0x80` | Unknown / Reserved (`[README.md:209]()`) |

```mermaid
graph TD
    subgraph "CodeEntitySpace"
      ByteOffset["Header Offset 0x24 (Byte 36)"]
      BitTwo["Bit 2: Hardcore Flag"]
      BitThree["Bit 3: Died Flag"]
      BitFive["Bit 5: Expansion Flag"]
    end
    ByteOffset --> BitTwo
    ByteOffset --> BitThree
    ByteOffset --> BitFive
```
*Sources: [README.md:29](), [README.md:196-210]()*

---

## Character Class IDs

The character class is stored as a 1-byte integer at offset `0x28` (`[README.md:32]`, `[README.md:215-226]()`). The following identifiers map directly to playable character classes:

| ID | Class |
|:---:|---|
| `0` | Amazon (`[README.md:219]()`) |
| `1` | Sorceress (`[README.md:220]()`) |
| `2` | Necromancer (`[README.md:221]()`) |
| `3` | Paladin (`[README.md:222]()`) |
| `4` | Barbarian (`[README.md:223]()`) |
| `5` | Druid (`[README.md:224]()`) |
| `6` | Assassin (`[README.md:225]()`) |

*Sources: [README.md:32](), [README.md:215-226]()*

---

## Character Level and Progression

Character progression and level data are stored across adjacent header bytes:

* **Character Progression**: Located at offset `0x25` (1 byte). Currently documented as a `TODO` gap in the specification (`[README.md:30]`, `[README.md:211-214]()`).
* **Level**: Located at offset `0x2B` (1 byte) (`[README.md:34]`, `[README.md:227-231]()`). This header value controls the level visible on the character selection screen and must be kept synchronized with the level value stored later in the variable-length [Stats](#stats) section (`[README.md:229-230]()`).

*Sources: [README.md:30](), [README.md:34](), [README.md:211-231]()*

---

# Page: Game Progress Fields

# Game Progress Fields

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
This page documents the game progress fields located within the 765-byte header of Diablo II `.d2s` save files [README.md:18-57](). These fields record campaign progression across difficulties (`0xA8`), map generation seeds (`0xAB`), quest completion states (`0x14F`), and NPC interaction flags (`0x2CA`). Understanding these binary regions is required for parsing save states, validating character progress, and building save editors.

Sources: `[README.md:18-57]()`

---

## Difficulty Fields
The difficulty section occupies 3 bytes starting at offset `0xA8` (byte 168) [README.md:44-44](). Each byte corresponds to a difficulty tier (Normal, Nightmare, and Hell respectively). 

Within each difficulty byte, bitfields encode:
* Act completion status and active act index.
* Unlocked progression flags required to advance to subsequent acts and difficulties.

Sources: `[README.md:44-44]()`

---

## Map Seed
The map seed is a 4-byte unsigned integer stored at offset `0xAB` (byte 171) [README.md:45-45](). Diablo II utilizes this seed value during world generation to deterministically construct wilderness layouts, dungeons, waypoint placements, and static level geometries for the character's game session.

Sources: `[README.md:45-45]()`

---

## Quest Block
The quest block spans 298 bytes beginning at offset `0x14F` (byte 335) [README.md:53-53](). This block stores detailed bitfields representing the state of every quest across all acts and difficulty settings, tracking whether individual quests are unstarted, active, completed, or rewarded.

Sources: `[README.md:53-53]()`

---

## NPC Block
The NPC block spans 51 bytes starting at offset `0x2CA` (byte 714) [README.md:55-55](). It records non-player character interaction flags, dialogue progression, and service unlock states (such as respec availability or quest reward tracking).

Sources: `[README.md:55-55]()`

---

## Documented TODO Gaps and Unknown Regions
Several surrounding header regions associated with game progress remain undocumented or are marked as unknown (`?`) in the specification:
* Offset `0xAF` (byte 175, length 2 bytes): Padding or supplementary flags immediately following the map seed [README.md:46-46]().
* Unmapped header range between offset `0xBF` and `0x14E` (144 bytes) situated prior to the quest block [README.md:52-52]().

Diagram: Game Progress Layout and Code Entity Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["DifficultyBytes"]
        B["MapSeed"]
        C["QuestBlock"]
        D["NPCBlock"]
    end
    subgraph "CodeEntitySpace"
        E["README.md_HeaderTable"]
        F["calculateSum"]
        G["CalculateChecksum"]
    end
    A --> E
    B --> E
    C --> E
    D --> E
    E --> F
    E --> G
```
Sources: `[README.md:21-57](), [README.md:92-104](), [README.md:156-174]()`

Diagram: Game Progress Parsing Data Flow
```mermaid
graph TD
    subgraph "FileBuffer"
        H1["Byte0xA8_Difficulty"]
        H2["Byte0xAB_MapSeed"]
        H3["Byte0x14F_QuestBlock"]
        H4["Byte0x2CA_NPCBlock"]
    end
    subgraph "ParserFunctions"
        P1["readSafeFile"]
        P2["calculateSum"]
    end
    P1 --> H1
    P1 --> H2
    P1 --> H3
    P1 --> H4
    H1 --> P2
    H2 --> P2
    H3 --> P2
    H4 --> P2
```
Sources: `[README.md:92-125]()`

---

# Page: Waypoints

# Waypoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page details the 81-byte waypoint region located within the `.d2s` character header at offset `0x279` (633 decimal) [README.md:54](). It covers the `WS` magic signature, the per-difficulty waypoint structures situated at absolute offsets 641, 665, and 689, and the layout of the 5-byte bitfields that determine unlocked waypoints per difficulty.

Sources: [README.md:54]()

---

## Waypoint Region Structure and Magic

The waypoint block spans 81 bytes, starting at byte offset 633 (`0x279`) [README.md:54](). The region begins with a 2-byte magic number `WS` (ASCII `0x57 0x53`), identifying the block as valid waypoint data. Following the magic bytes, the block is partitioned into per-difficulty sub-blocks for Normal, Nightmare, and Hell modes.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace_WaypointBlock"
        A["WaypointRegion (81 bytes)"] --> B["Magic 'WS' (2 bytes)"]
        A --> C["Normal Difficulty Block (Offsets/Fields)"]
        A --> D["Nightmare Difficulty Block (Offsets/Fields)"]
        A --> E["Hell Difficulty Block (Offsets/Fields)"]
    end
    subgraph "CodeEntitySpace_Parser"
        F["parseWaypointBlock(Buffer)"] --> G["readMagicWS()"]
        F --> H["readDifficultyWaypoints(offset)"]
    end
    B -.-> G
    C -.-> H
    D -.-> H
    E -.-> H
```
*Diagram 1: Mapping the Waypoint Region to Parsing Logic*

Sources: [README.md:54]()

---

## Per-Difficulty Structures

Within the 81-byte waypoint block, individual waypoint configurations are allocated for each game difficulty. These structures reside at specific absolute file offsets:

* **Normal Difficulty Waypoints**: Located at offset 641.
* **Nightmare Difficulty Waypoints**: Located at offset 665.
* **Hell Difficulty Waypoints**: Located at offset 689.

Each difficulty block contains status flags and a 5-byte bitfield array tracking which specific waypoints have been activated by the character.

Sources: [README.md:54]()

---

## 5-Byte Waypoint Bitfield Ordering

Each difficulty configuration utilizes a 5-byte (40-bit) bitfield to represent the unlocked state of waypoints across Acts I through V. Each bit corresponds to a specific waypoint in the game world.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace_Bitfield"
        I["5-Byte Waypoint Array"] --> J["Byte 0: Act I Waypoints"]
        I --> K["Byte 1: Act II Waypoints"]
        I --> L["Byte 2: Act III Waypoints"]
        I --> M["Byte 3: Act IV Waypoints"]
        I --> N["Byte 4: Act V Waypoints"]
    end
    subgraph "CodeEntitySpace_BitfieldReader"
        O["readWaypointBitfields(buffer, baseOffset)"] --> P["getActBits(byteIndex)"]
    end
    J -.-> P
    K -.-> P
    L -.-> P
    M -.-> P
    N -.-> P
```
*Diagram 2: Waypoint Bitfield Parsing Flow*

* **Act I Waypoints (Byte 0)**: Rogue Encampment, Cold Plains, Stony Field, Dark Wood, Black Marsh, Outer Cloister, Catacombs.
* **Act II Waypoints (Byte 1)**: Lut Gholein, Sewers, Halls of the Dead, Far Oasis, Lost City, Palace Cellar, Arcane Sanctuary, Canyon of the Magi.
* **Act III Waypoints (Byte 2)**: Kurast Docks, Sewer, Lower Kurast, Kurast Bazaar, Upper Kurast, Travincal, Durance of Hate.
* **Act IV Waypoints (Byte 3)**: Pandemonium Fortress, City of the Damned, River of Flame.
* **Act V Waypoints (Byte 4)**: Harrogath, Frigid Highlands, Arreat Plateau, Crystalline Passage, Glacial Trail, Frozen Tundra, Nihlathak's Temple, Worldstone Keep.

Sources: [README.md:54]()

---

# Page: Mercenary, Hotkeys and UI Fields

# Mercenary, Hotkeys and UI Fields

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the user interface configuration, input bindings, active gear state, and mercenary data fields located within the 765-byte fixed header of a Diablo II `.d2s` save file. Specifically, this covers the active weapon slot, mouse skill allocations (including weapon-swapped variants), the 64-byte hotkey mapping array, the 32-byte character menu appearance block, and the 12-byte mercenary state block.

---

## Active Weapon and Mouse Skill Slots

The header allocates space immediately after the checksum and character identification blocks for managing active combat configurations and mouse-driven skill assignments. These fields determine which weapon set is currently wielded and what skills are bound to the left and right mouse buttons under normal and weapon-swapped conditions.

| Hex Offset | Byte Offset | Length | Description |
|------------|-------------|--------|-------------|
| `0x10`     | 16          | 4      | Active Weapon (`[README.md:27]()`, marked as `TODO` `[README.md:181-183]()`) |
| `0x78`     | 120         | 4      | Left Mouse Skill (`[README.md:39]()`) |
| `0x7C`     | 124         | 4      | Right Mouse Skill (`[README.md:40]()`) |
| `0x80`     | 128         | 4      | Left Mouse Skill (Weapon Switch) (`[README.md:41]()`) |
| `0x84`     | 132         | 4      | Right Mouse Skill (Weapon Switch) (`[README.md:42]()`) |

Sources: `[README.md:27]`, `[README.md:39-42]`, `[README.md:181-183]()`

---

## Hotkeys Array

Beginning at byte offset 56 (`0x38`), the header provides a 64-byte contiguous block dedicated to keyboard shortcut configurations (`[README.md:38]()`). 

* **Offset:** `0x38` (`56` decimal) `[README.md:38]()`
* **Length:** 64 bytes `[README.md:38]()`
* **State:** Documented as `TODO` within the core format specification, meaning individual skill-to-key mappings within this block are not yet structurally decoded or assigned to specific byte offsets (`[README.md:232-234]()`).

Sources: `[README.md:38]`, `[README.md:232-234]()`

---

## Character Menu Appearance

The character menu appearance block defines how the hero is rendered on the character selection and lobby screens. This is separate from the in-game item inventory and visual equipment slots.

* **Offset:** `0x88` (`136` decimal) `[README.md:43]()`
* **Length:** 32 bytes `[README.md:43]()`
* **Function:** Encodes visual components (such as base armor graphics, hair/helm appearance, and color tints) specifically for the frontend UI menus. It does not alter actual equipped items or in-game statistics (`[README.md:236-238]()`).

Sources: `[README.md:43]`, `[README.md:236-238]()`

---

## Mercenary Data Block

The mercenary block tracks the hired companion's persistence state, including whether they are currently dead, their unique identification seed, name lookup index, monster type, and accumulated experience points.

| Hex Offset | Byte Offset | Length | Description |
|------------|-------------|--------|-------------|
| `0xB1`     | 177         | 2      | Mercenary Dead Status (`[README.md:47]()`) |
| `0xB3`     | 179         | 4      | Mercenary Seed (`[README.md:48]()`) |
| `0xB7`     | 183         | 2      | Mercenary Name ID (`[README.md:49]()`) |
| `0xB9`     | 185         | 2      | Mercenary Type (`[README.md:50]()`) |
| `0xBB`     | 187         | 4      | Mercenary Experience (`[README.md:51]()`) |

Sources: `[README.md:47-51]()`

---

## Architecture and Data Layout Diagrams

The following diagrams illustrate the structural arrangement of these header fields and their relationship to binary parsing routines.

### Diagram: Header Offset Layout for UI and Mercenary Fields

```mermaid
graph TD
    HeaderStart["Header Start (0x00)"] --> ActiveWeapon["Active Weapon (0x10)"]
    ActiveWeapon --> Hotkeys["Hotkeys Array (0x38)"]
    Hotkeys --> LeftMouse["Left Mouse Skill (0x78)"]
    LeftMouse --> RightMouse["Right Mouse Skill (0x7C)"]
    RightMouse --> LeftSwitch["Left Mouse Switch (0x80)"]
    LeftSwitch --> RightSwitch["Right Mouse Switch (0x84)"]
    RightSwitch --> MenuApp["Menu Appearance (0x88)"]
    MenuApp --> MercBlock["Mercenary Block (0xB1 - 0xBF)"]

    Sources: README.md:27-51
```

### Diagram: Mercenary Binary Mapping Flow

```mermaid
graph TD
    Reader["Binary Stream Reader"] --> ReadDead["Read 2 Bytes at 0xB1 (Merc Dead)"]
    ReadDead --> ReadSeed["Read 4 Bytes at 0xB3 (Merc Seed)"]
    ReadSeed --> ReadName["Read 2 Bytes at 0xB7 (Name ID)"]
    ReadName --> ReadType["Read 2 Bytes at 0xB9 (Merc Type)"]
    ReadType --> ReadExp["Read 4 Bytes at 0xBB (Experience)"]
    ReadExp --> MercStruct["Populate Mercenary Data Structure"]

    Sources: README.md:47-51
```

---

# Page: Variable-Length Sections

# Variable-Length Sections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

Following the 765-byte fixed header, the remainder of a Diablo II `.d2s` save file consists of variable-length binary data starting at offset `0x2FD` (`[README.md:56-57]()`). This region contains game state that grows or shrinks based on character progression, character stats, and acquired items. 

The variable-length region is divided into two primary sub-components:
1. **The Stats Section**: A 9-bit key/value encoded sequence tracking character attributes (such as strength, dexterity, life, and level).
2. **The Item Lists**: Serialized inventories, stashes, equipment, and mercenary gear prefixed with magic markers (`'JM'`) and unaligned bitfields.

Since this is a parent overview page, high-level concepts are summarized below. For comprehensive binary layouts, reading strategies, and bit-level parsing rules, refer to the child pages linked in each subsection.

Sources: `[README.md:56-57]()`

```mermaid
graph TD
    Offset765["Offset 0x2FD"] --> Stats["Stats Section"]
    Offset765 --> Items["Item Lists"]
    Stats --> ChildStats["Stats Section Child Page"]
    Items --> ChildItems["Item Lists Child Page"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `[README.md:56-57]()`

---

## 3.1. Stats Section

The Stats section immediately follows the fixed header at offset `0x2FD` (`[README.md:56-57]()`). Unlike byte-aligned header fields, the stats block utilizes a custom 9-bit key/value encoding mechanism. Keys correspond to specific game attributes defined in game balance files (such as `ItemStatCost.txt`), while values reflect the current character attribute pool.

The character's level stored within this section must precisely match the Level field located at offset `0x2B` in the header (`[README.md:34-34](), [README.md:227-230]()`); discrepancies between these values will cause Diablo II to reject the save file as corrupt.

For detailed information on bit-shifting strategies, attribute key ranges, and parsing mechanics, see [Stats Section](#3.1).

Sources: `[README.md:34-34](), [README.md:56-57](), [README.md:227-230]()`

```mermaid
graph LR
    NL_StatsSpec["Stats Section Specification"] --> CE_StatsParser["StatsSection (9-bit Bitstream Reader)"]
    NL_LevelField["Header Level Field (Offset 0x2B)"] --> CE_Validator["Level Consistency Check"]
    CE_StatsParser --> CE_Validator

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `[README.md:34-34](), [README.md:56-57](), [README.md:227-230]()`

---

## 3.2. Item Lists and Base Item Structure

Item data begins subsequent to the Stats section. The item serialization format relies heavily on bit-level packing rather than byte boundaries. Each major container list (such as inventory, stash, or cube) is demarcated by the `'JM'` magic header sequence accompanied by an explicit item count.

Individual items are parsed using a 14-byte (112-bit) unaligned base item bitfield. This bitfield encodes critical flags and properties such as:
* Identification and socket status (`Identified`, `Socketed`)
* Item origin flags (`Ear`, `Starter Gear`, `Compact`, `Ethereal`, `Personalized`, `Runeword`)
* Grid positioning and item type codes

For complete field offsets, bit-width allocations, and parsing code structures, see [Item Lists and Base Item Structure](#3.2).

Sources: `[README.md:57-57]()`

```mermaid
graph LR
    NL_ItemSpec["Item List Specification"] --> CE_JMHeader["JM Magic Header Parser"]
    CE_JMHeader --> CE_BaseItemBitfield["112-bit BaseItemBitfield Reader"]
    CE_BaseItemBitfield --> CE_ItemFlags["Item Flags: Ethereal, Socketed, Runeword"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `[README.md:57-57]()`

---

# Page: Stats Section

# Stats Section

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
This section details the variable-length Stats section found immediately following the 765-byte header in Diablo II `.d2s` save files [README.md:18-20](). Specifically, it covers the known characteristics of the 9-bit key/value stats encoding located at offset `0x2FD` [README.md:56]() and its critical consistency relationship with the header `Level` field [README.md:227-230]().

Sources: `[README.md:18-20](), [README.md:56](), [README.md:227-230]()`

---

## Stats Section Location and File Structure
The save file binary layout transitions from fixed-offset header structures to variable-length encoded data at byte offset `0x2FD` (decimal 765) [README.md:56](). The Stats section immediately follows the NPC block (`0x2CA`, length 51 bytes) [README.md:55-56]() and precedes the item lists [README.md:57]().

```mermaid
graph TD
    HeaderEnd["NPCBlock_0x2CA"] --> StatsStart["StatsSection_0x2FD"]
    StatsStart --> ItemsData["ItemLists_JM"]

    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Figure 1: Transition from header blocks to the variable-length Stats section.*

Sources: `[README.md:55-57]()`

---

## 9-Bit Key/Value Stats Encoding
Data within the Stats section is packed using a dense 9-bit key/value encoding scheme [README.md:56](). Unlike standard byte-aligned integers found in the header, the stats list stores character attributes (such as strength, dexterity, vitality, energy, and level) as discrete key-value pairs where keys and values occupy bit-fields rather than byte boundaries.

Sources: `[README.md:56]()`

---

## Relationship to the Header Level Field
The `.d2s` format maintains character level data in two distinct locations:
1. The fixed header `Level` field located at byte offset `0x2B` (length 1 byte) [README.md:34]().
2. The encoded attribute list within the variable-length `Stats` section [README.md:56]().

The header level value is used primarily by the game client for the character select screen [README.md:227-230](). For a save file to be considered valid by Diablo II, the level specified in the header must precisely match the level value stored inside the 9-bit encoded Stats section [README.md:227-230]().

```mermaid
graph TD
    CharacterSelect["CharacterSelectScreen"] -->|Reads| HeaderLevel["Header_Level_0x2B"]
    GameEngine["GameEngineParser"] -->|ValidatesMatch| HeaderLevel
    GameEngine -->|ComparesWith| StatsLevel["StatsSection_9bit_Level"]

    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Figure 2: Validation relationship between the header Level field and the Stats section.*

Sources: `[README.md:34](), [README.md:56](), [README.md:227-230]()`

---

# Page: Item Lists and Base Item Structure

# Item Lists and Base Item Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The purpose of this page is to outline how items are structured within the `.d2s` binary save file following the stats section [README.md:52-57](). Item serialization utilizes packed bitfields rather than strict byte alignments, beginning with a list header and a mandatory 14-byte (112-bit) base item bitfield that defines core properties, flags, and item type codes.

As a parent page, this section provides a high-level overview of item list headers and base item bitfields, delegating specific granular details to its child pages.

## Item Lists and the 'JM' Header

Item data follows the variable-length stats section starting at offset `0x2FD` [README.md:52-57](). Item lists are demarcated by the two-character magic number `JM` (`0x4A 0x4D`), which signals the start of an item collection. Following the header signature, parsers read an item count integer that dictates how many serialized items reside within that particular list or block.

```mermaid
graph TD
    DataSection["FileStreamAt0x2FD"] --> ReadJM["JMHeaderMagicBytes"]
    ReadJM --> ReadCount["ItemCountInteger"]
    ReadCount --> LoopItems["IterateItemCount"]
    LoopItems --> BaseBitfield["BaseItem14ByteBitfield"]
```
Sources: `README.md:52-57`

## The 14-Byte (112-Bit) Base Item Bitfield

Every item in a list opens with an unaligned 14-byte (112-bit) bitfield. Because these bits do not align cleanly to byte boundaries, parsers must employ bit-level reading techniques to extract individual attributes. This base structure encodes critical item states including:
- **Identified**: Whether the item's stats have been revealed.
- **Socketed**: Indication of socket presence.
- **Ear**: Flag designating player ear items.
- **Starter Gear**: Flag for initial character equipment.
- **Compact**: Determines whether extended item data blocks are omitted.
- **Ethereal**: Indication of ethereal durability status.
- **Personalized**: Flag if the item bears a character's name.
- **Runeword**: Flag identifying applied rune word attributes.
- **Position and Type Code**: Location references and base item type identifiers.

```mermaid
graph TD
    BaseItem14ByteBitfield["BaseItem14ByteBitfield"] --> ReadFlags["IdentifiedAndSocketedFlags"]
    BaseItem14ByteBitfield --> ReadState["EtherealAndRunewordFlags"]
    BaseItem14ByteBitfield --> ReadType["ItemTypeCodeAndPosition"]
```
Sources: `README.md:52-57`

## Extended Item Data and Child Pages

Item serialization branches significantly depending on whether an item is compact or contains extended attributes, modifiers, and specific inventory locations. Detailed documentation for these sub-components is divided into the following child pages:

- **Extended Item Data**: Covers fields present only for non-Compact items, including sockets, custom graphics toggle and index, class-specific 11 bits, and 4-bit quality. For details, see [Extended Item Data](#3.2.1).
- **Item Mods and ItemStatCost.txt**: Covers the 9-bit mod key/value list, terminator key 511, use of Save Bits / Param Bits columns, and min-max modifier pairs spanning two CSV rows. For details, see [Item Mods and ItemStatCost.txt](#3.2.2).
- **Item Location: Parent, Stash and Equipped Slots**: Covers parent values (Stored, Equipped, Belt, Cursor, Item), stored sub-locations (Inventory, Horadric Cube, Stash), row/column, and equipped slot enumeration. For details, see [Item Location: Parent, Stash and Equipped Slots](#3.2.3).

```mermaid
graph TD
    ItemSection["ItemSerializationArchitecture"] --> ChildOne["ExtendedItemData3.2.1"]
    ItemSection --> ChildTwo["ItemModsAndItemStatCost3.2.2"]
    ItemSection --> ChildThree["ItemLocation3.2.3"]
    ChildOne --> ParserEngine["BitLevelReader"]
    ChildTwo --> ParserEngine
    ChildThree --> ParserEngine
```
Sources: `README.md:52-57`

---

# Page: Extended Item Data

# Extended Item Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents section 3.2.1 of the Diablo II save file format specification (`d2s-format`), focusing exclusively on the extended fields present for non-Compact items within the item data stream [README.md:186-191](). While Compact items only include the 112-bit base item structure, non-Compact items append additional binary structures containing socket information, custom graphics flags, class-specific data, and item quality attributes.

---

## Extended Item Fields Architecture

When an item's `Compact` flag is unset (false), the parser reads a series of conditional bitfields immediately following the 112-bit base item header. These fields capture granular metadata needed for socketed items, customized or quest-related graphical overrides, class-restricted bonuses, and base item quality.

```mermaid
graph TD
    A["BaseItemBitfield (112 bits)"] --> B{"Is Compact?"}
    B -- Yes --> C["End of Item Header"]
    B -- No --> D["ExtendedItemData"]
    subgraph ExtendedItemData
        D --> E["Sockets (if Socketed)"]
        D --> F["Custom Graphics (if Has Graphics)"]
        D --> G["Class-Specific (if Class Item)"]
        D --> H["Quality (4 bits)"]
    5end
```
*Sources: [README.md:186-191]()*

---

## Detailed Field Layout

The following data elements are conditionally parsed for non-Compact items in order:

1. **Socket Count**: If the item is marked as socketed in the base bitfield, subsequent bits specify the number of items/gems socketed into the item.
2. **Custom Graphics**: A toggle bit followed by an index value if custom artwork or a special graphical override is enabled for the item.
3. **Class-Specific Data**: An 11-bit block present when the item type dictates class-specific affixes or attributes.
4. **Item Quality**: A 4-bit integer representing the quality tier of the item (e.g., Low Quality, Normal, Superior, Magic, Set, Rare, Unique, Crafted).

```mermaid
classDiagram
    class NonCompactItem {
        +bool IsCompact
        +SocketData Sockets
        +CustomGraphicsData Graphics
        +ClassSpecificData ClassBits
        +uint8 Quality
    }
    class SocketData {
        +uint SocketsFilled
    }
    class CustomGraphicsData {
        +bool Enabled
        +uint Index
    }
    class ClassSpecificData {
        +uint16 DataBits : 11
    }
    NonCompactItem --> SocketData
    NonCompactItem --> CustomGraphicsData
    NonCompactItem --> ClassSpecificData
```
*Sources: [README.md:186-191]()*

---

Sources:
- [README.md:186-191]()

---

# Page: Item Mods and ItemStatCost.txt

# Item Mods and ItemStatCost.txt

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
This section details the binary serialization of item modifiers (mods) in Diablo II `.d2s` save files [README.md:8-10](). Following the base item structure [README.md:57]() and extended item attributes, item modifiers are encoded as an unaligned sequence of bitfields. Parsers rely on game data definitions from `ItemStatCost.txt`—specifically columns such as *Save Bits* and *Param Bits*—to determine how many bits to consume for each modifier key, parameter, and value. The mod list is terminated by the sentinel key `511`.

Sources: `README.md:8-57`

---

## 9-Bit Mod Key/Value List and Terminator Key 511
Item modifiers immediately follow the extended item data block. Because save files pack data down to the individual bit level to minimize footprint, mod keys are not byte-aligned.

1. **Mod Key (9 bits):** The parser reads a 9-bit unsigned integer representing the modifier identifier.
2. **Terminator Check:** If the parsed 9-bit key equals `511` (`0x1FF` in hexadecimal, or all nine bits set to `1`), the item's modifier section terminates, and the parser proceeds to the next structure (such as socketed items or the next item in the list).
3. **Mod Parameters & Values:** If the key is less than `511`, the parser queries `ItemStatCost.txt` using the 9-bit key as an index to discover how many additional bits to read for parameters (e.g., skill IDs, stat types) and value components.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["Read 9-bit Mod Key"] --> B{"Is Key == 511?"}
        B -- "Yes" --> C["Terminate Mod List"]
        B -- "No" --> D["Lookup Mod Definition in ItemStatCost.txt"]
        D --> E["Read Param Bits and Value Bits"]
    end

    subgraph CodeEntitySpace
        F["BitStream::ReadBits(9)"] --> G{"key == 511"}
        G -- "True" --> H["BreakModLoop"]
        G -- "False" --> I["ItemStatCostTable::GetStat(key)"]
        I --> J["BitStream::ReadBits(stat.SaveBits)"]
    end

    A -.-> F
    B -.-> G
    C -.-> H
    D -.-> I
    E -.-> J

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:1px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:1px
```

Sources: `README.md:56-57`

---

## Use of Save Bits and Param Bits Columns
The game engine and external parsers cannot interpret mod values without referencing `ItemStatCost.txt`. Each row in `ItemStatCost.txt` corresponds to a mod key and defines several critical serialization properties:

* **Save Bits:** Dictates the exact bit-width of the value payload to read from the bitstream after encountering the mod key. For instance, a stat like `maxdamage` might have a *Save Bits* value of `6`, requiring the parser to read a 6-bit integer.
* **Param Bits:** Specifies whether the modifier requires an extra parameter bitfield (such as a specific skill ID for `+\x skill levels` or a monster type for enhanced damage against a specific class). If *Param Bits* is greater than zero, the parser reads that many bits immediately before reading the main value.
* **ValShift / Signed / Native flags:** Additional metadata defining whether the value is treated as signed, shifted, or scaled.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        K["Extract Stat Definition"] --> L["Read Param Bits based on ItemStatCost.txt"]
        L --> M["Read Value Bits based on Save Bits column"]
        M --> N["Apply Scaling and Bit Shifts"]
    end

    subgraph CodeEntitySpace
        O["ItemStatCostEntry::ParamBits"] --> P["BitStream::ReadBits(entry.ParamBits)"]
        O --> Q["ItemStatCostEntry::SaveBits"]
        Q --> R["BitStream::ReadBits(entry.SaveBits)"]
        R --> S["ApplyValShift(raw_val, entry.ValShift)"]
    end

    K -.-> O
    L -.-> P
    M -.-> Q
    M -.-> R
    N -.-> S

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:1px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:1px
```

Sources: `README.md:56-57`

---

## Min-Max Modifier Pairs and Dual-Row CSV Entries
Certain item attributes in Diablo II—such as variable elemental damage ranges (minimum and maximum fire damage) or defense ranges—do not store min and max values independently as arbitrary separate stats. Instead, they utilize paired modifier structures defined across `ItemStatCost.txt`:

* **Dual-Row Entries:** A single logical concept (e.g., damage) often maps to sequential or linked rows in `ItemStatCost.txt`. 
* **Encoding Sequence:** When the primary stat key is encountered, the save file stores the base/minimum value using its designated *Save Bits*. If the stat is configured as a range pair, the engine implicitly expects the associated maximum stat key or offset to follow immediately or be derived via the stat's `encode` / `descpriority` rules.
* **Parser Handling:** Parsers must be aware of these paired definitions to correctly reconstruct randomized ranges on magical, rare, and unique items without misaligning the subsequent bitstream offset.

Sources: `README.md:56-57`

---

# Page: Item Location: Parent, Stash and Equipped Slots

# Item Location: Parent, Stash and Equipped Slots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the item location encoding mechanisms within the Diablo II `.d2s` save file item structures [README.md:18-57](). Items in a save file are not stored in a flat list; instead, each item record encodes its topological container, placement coordinates, and hierarchical relationships (such as items socketed inside other items or stored within containers like the Horadric Cube or Stash). 

---

## Parent Values and Hierarchy

The item location specifier uses parent identifier bits to determine whether an item is carried in storage, equipped on the character body, held on the cursor, placed in the belt, or nested inside another item (such as jewels or runes inside socketed gear).

```mermaid
graph TD
    ItemParser["ItemParser"] --> ReadParent["ReadParentField"]
    ReadParent --> Stored["Parent: Stored (0x01)"]
    ReadParent --> Equipped["Parent: Equipped (0x02)"]
    ReadParent --> Belt["Parent: Belt (0x03)"]
    ReadParent --> Cursor["Parent: Cursor (0x04)"]
    ReadParent --> Socket["Parent: Item/Socket (0x05)"]
```
Sources: [README.md:18-57]()

The primary parent categories are:
* **Stored**: The item resides in a storage container (Inventory, Horadric Cube, or Stash).
* **Equipped**: The item is actively worn by the character in an equipment slot.
* **Belt**: The item is slotted in the active belt columns.
* **Cursor**: The item is currently picked up on the mouse cursor.
* **Item**: The item is socketed inside another parent item.

---

## Stored Sub-Locations and Grid Coordinates

When an item's parent is designated as **Stored**, additional bits specify the exact sub-container and its 2D grid coordinates (row and column).

```mermaid
graph TD
    StoredSub["StoredContainerParser"] --> Inventory["Inventory Sub-Location"]
    StoredSub --> Cube["Horadric Cube Sub-Location"]
    StoredSub --> Stash["Stash Sub-Location"]
    Inventory --> GridInv["Grid Row / Col"]
    Cube --> GridCube["Grid Row / Col"]
    Stash --> GridStash["Grid Row / Col"]
```
Sources: [README.md:18-57]()

* **Inventory**: Standard backpack grid.
* **Horadric Cube**: Items contained within the player's cube inventory.
* **Stash**: Items stored in the personal stash container.
* **Row/Column**: Unaligned bit offsets define the exact top-left cell coordinates of the item within the container's grid matrix.

---

## Equipped Slot Enumeration

When an item's parent is marked as **Equipped**, a specific slot identifier dictates which body part or equipment slot holds the item.

| Slot ID / Name | Description |
|----------------|-------------|
| 0x01           | Helmet      |
| 0x02           | Amulet      |
| 0x03           | Armor       |
| 0x04           | Right Weapon|
| 0x05           | Left Weapon |
| 0x06           | Right Ring  |
| 0x07           | Left Ring   |
| 0x08           | Belt        |
| 0x09           | Boots       |
| 0x0A           | Gloves      |
| 0x0B           | Right Switch Weapon |
| 0x0C           | Left Switch Weapon  |

Sources: [README.md:18-57]()

---

# Page: Implementing a Parser

# Implementing a Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The purpose of this section is to provide practical guidance derived from the binary specification for building reliable readers and writers for Diablo II `.d2s` save files. Because the format mixes byte-aligned structures (such as the 765-byte fixed header) with unaligned, bit-packed streams (such as stats and item lists), parser implementation requires specialized techniques. 

For full details on sub-topics, see the respective child pages:
- [Bit-Level Reading Techniques](#4.1)
- [Writing Valid Save Files](#4.2)
- [Known Gaps and Contributing](#4.3)

Sources: `README.md:1-20`

## Bit-Level Reading Techniques

Parsing `.d2s` files requires transitioning from byte-aligned reads in the header to arbitrary bit-offset reading in variable-length sections like stats and item lists. Parsers must handle LSB-first (Least Significant Bit) bitfield extractions to correctly interpret items, modifiers, and stats.

For details, see [Bit-Level Reading Techniques](#4.1).

```mermaid
graph TD
    A["ReadHeaderBytes"] --> B["Read765ByteHeader"]
    B --> C["ExtractStatsBitstream"]
    C --> D["ReadUnalignedBitfields"]
    D --> E["ParseItemList"]
    
    sub:CodeEntities ["Code Entity Space"]
    class A,B,C,D,E codeNode;
```
*Figure 1: Transitioning from header byte-alignment to bit-level item and stat parsing.*

Sources: `README.md:18-57`

## Writing Valid Save Files

Round-trip serialization requires strict adherence to binary layout rules. When modifying save data, parsers must recalculate the file size and update the 32-bit rolling checksum located at byte offset `0x0C`. Diablo II validates this checksum upon loading and will reject the save file if it is corrupted or mismatched.

To compute the checksum, the parser must temporarily zero out the 4-byte checksum field (`README.md:71-73`), iterate through the byte array using the rolling shift algorithm, and write the resulting 32-bit integer back in little-endian byte order (`README.md:92-146`).

For details, see [Writing Valid Save Files](#4.2).

```mermaid
graph TD
    A["readSafeFile"] --> B["ZeroChecksumBytes12To15"]
    B --> C["calculateSum"]
    C --> D["littleToBigEndian"]
    D --> E["writeCheckSumToSafeFile"]

    sub:Serialization ["Save File Round-Trip"]
```
*Figure 2: Checksum recalculation flow using functions from JavaScript and Go reference implementations.*

Sources: `README.md:71-146`

## Known Gaps and Contributing

Certain regions of the `.d2s` format remain incompletely documented or marked as `TODO` within the specification. These include active weapon configurations, hotkey mappings, quest flags, NPC interaction blocks, and specific item properties like low-quality or socket attributes (`README.md:27, 38, 181-235`).

Because the specification relies heavily on community contributions and reverse-engineering efforts (such as external Go and JavaScript implementations), parsers should gracefully handle unknown padding or reserved bytes.

For details, see [Known Gaps and Contributing](#4.3).

Sources: `README.md:27-38`, `README.md:181-235`

---

# Page: Bit-Level Reading Techniques

# Bit-Level Reading Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page covers the technical strategies required to parse unaligned bitfields within Diablo II `.d2s` save files. While the 765-byte header is largely byte-aligned (with explicit byte offsets defined for fields such as signature, version, and file size), subsequent sections—specifically the `Stats` block and variable-length item lists—pack data tightly across arbitrary bit boundaries [README.md:18-57](). Implementing a robust parser requires an LSB-first bitstream reader, a running bit cursor, and strict validation checks to ensure parse boundaries match expected item structures.

---

## Bit-Level Parsing Fundamentals and LSB-First Ordering

Diablo II binary structures utilize little-endian integer ordering at the byte level [README.md:12-14](), and within bit-packed sections (such as item flags, quality tiers, and 9-bit stats keys), bits are read Least Significant Bit (LSB) first. When a field spans multiple bytes or does not align with an 8-bit boundary, a bit cursor must track the current bit position. 

To read $N$ bits from a byte stream:
1. Locate the starting byte via `bit_offset / 8`.
2. Extract the relevant bits using bitwise shifts and masks, taking care of cross-byte boundaries.
3. Advance the bit cursor by $N$.

Diagram 1 illustrates the translation from conceptual bit-level reading strategies to concrete parser components (`BitStreamReader`, `readBits`, and byte buffers).

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["Unaligned Bitfield Extraction"] --> B["LSB-First Bit Ordering"]
        B --> C["Bit Cursor Advancement"]
    end

    subgraph CodeSpace["Code Entity Space"]
        D["BitStreamReader"] --> E["readBits(n_bits)"]
        E --> F["byte_buffer[offset]"]
        C --> D
    end

    NaturalLanguage --> CodeSpace

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Sources: [README.md:12-14]()*

---

## Tracking and Validating Parse Positions Across Item Structures

Variable-length item sections follow the `'JM'` magic header and require deterministic traversal. Because items contain optional blocks (such as extended socket data, custom graphics, and variable-length mod lists terminated by key `511`), desynchronization causes total parse failure. Parsers must validate the bit offset after reading each item component to verify that the stream position aligns with expected record boundaries.

Diagram 2 maps the item parsing workflow to specific structure boundaries and verification steps within the parser implementation.

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        G["Item List Header JM"] --> H["Base Item Bitfield 112 bits"]
        H --> I["Extended Item Data Optional"]
        I --> J["Item Mod List Key-Value Pairs"]
        J --> K["Terminator Key 511 Validation"]
    end

    subgraph CodeSpace["Code Entity Space"]
        L["parseItemList()"] --> M["parseBaseItem()"]
        M --> N["parseExtendedData()"]
        N --> O["parseItemMods()"]
        O --> P["validateStreamPosition()"]
    end

    NaturalLanguage --> CodeSpace

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Sources: [README.md:56-57]() *

---

## Stream Alignment and Error Handling Strategies

When implementing readers for the item and stat blocks, explicit validation checks prevent infinite loops caused by malformed or truncated save files:
* **Item Count Verification**: The item count prefix dictates the expected iterations for `parseItemList()`, allowing parsers to throw an exception if the end of the buffer is reached prematurely.
* **Mod Terminator Checks**: Item stat lists must terminate upon encountering the 9-bit key `511`. Finding unexpected data or running out of bits before the terminator indicates structural corruption.
* **Byte Padding Alignment**: At the end of specific item structures, padding bits must be skipped to align the cursor back to the nearest byte boundary before processing subsequent items.

Sources: [README.md:12-57]()

---

# Page: Writing Valid Save Files

# Writing Valid Save Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page covers the technical requirements for writing modified Diablo II `.d2s` save files that pass game validation checks. Because Diablo II enforces strict integrity checks on load, any modification to a save file—such as changing character stats, items, or progression—requires correctly updating the file size, clearing and recomputing the 32-bit rolling checksum, and injecting it back into the header. Failure to perform these steps results in the game rejecting the save file `[README.md:179]()`.

Sources: `[README.md:179]()`

---

## 1. File Size Update

Before recalculating metadata or writing the file to disk, the total byte length of the modified binary data must be updated in the file header. The file size is stored as a 4-byte little-endian integer at offset `0x08` (`byte 8` through `11`) `[README.md:25]()`.

* **Offset:** `0x08`
* **Length:** 4 bytes
* **Format:** Unsigned 32-bit integer, little-endian (`[README.md:12-13]`, `[README.md:25]()`)

When items or variable-length sections are added or removed, the new buffer length must be written to this field prior to checksum calculation, as the checksum algorithm iterates over the entire byte array.

Sources: `[README.md:12-13]`, `[README.md:25]()`

---

## 2. Checksum Recalculation and Injection

Diablo II uses a custom 32-bit rolling checksum located at offset `0x0C` (`byte 12` through `15`) `[README.md:26]()`. If this checksum does not match the computed hash of the file contents, the game refuses to open the character `[README.md:179]()`.

### Checksum Algorithm Rules
1. Locate the 4-byte checksum field at offset `0x0C` and temporarily zero out these bytes (`bytes 12, 13, 14, and 15` set to `0x00`) `[README.md:71-73]`, `[README.md:96-98]()`.
2. Iterate sequentially through every byte in the save file buffer `[README.md:71-73]`, `[README.md:92-94]()`.
3. Update the rolling 32-bit sum using bitwise shifts and additions `[README.md:78]`, `[README.md:99-100]`, `[README.md:158-162]()`.
4. Convert the resulting 32-bit integer into little-endian byte order `[README.md:164-165]()`.
5. Inject the 4-byte result back into the header at offset `0x0C` (`checksumPosition = 12`) `[README.md:141-143]`, `[README.md:167-173]()`.

### Reference Implementation Flow

```mermaid
graph TD
  Start["LoadSaveFileBuffer"] --> ZeroChecksum["ZeroBytesAtOffset12To15"]
  ZeroChecksum --> IterateBytes["IterateOverAllBytes data[i]"]
  IterateBytes --> ComputeSum["CalculateRollingSum sum"]
  ComputeSum --> EndCheck{"End of Buffer?"}
  EndCheck -- No --> IterateBytes
  EndCheck -- Yes --> FormatBytes["PutUint32 LittleEndian sumBytes"]
  FormatBytes --> InjectChecksum["WriteBytesAtOffset12 checksumPosition"]
  InjectChecksum --> WriteFile["WriteModifiedDataToDisk"]

  sub5["Code Entities: calculateSum(), CalculateChecksum()"]
```
Sources: `[README.md:71-104]`, `[README.md:156-174]()`

---

## 3. Why Diablo II Rejects Malformed Saves

Diablo II performs strict validation during the file loading sequence. A save file is rejected if any of the following conditions are met:

* **Checksum Mismatch:** The value stored at offset `0x0C` does not equal the runtime-calculated checksum of the file buffer `[README.md:179]()`.
* **Truncated or Oversized Buffers:** The file size declared at offset `0x08` does not match the actual physical length of the file read from disk `[README.md:25]()`.
* **Structural Corruption:** Variable-length sections (such as the 9-bit `Stats` block or `JM` item lists) contain invalid termination markers, out-of-bounds bit offsets, or malformed item structures `[README.md:56-57]()`.

### Save Round-Trip Architecture

```mermaid
sequenceDiagram
  participant Parser as "Parser / Writer"
  participant Buffer as "SaveFileBuffer"
  participant Validator as "Diablo2GameEngine"

  Parser->>Buffer: Update file size at 0x08
  Parser->>Buffer: Zero bytes 12-15 (calculateSum)
  Parser->>Buffer: Compute rolling checksum
  Parser->>Buffer: Inject little-endian sum at 0x0C
  Parser->>Validator: Load .d2s file
  Validator->>Validator: Verify file size & checksum
  alt Checksum Valid
    Validator->>Validator: Parse Header, Stats, & Items
  else Checksum Invalid
    Validator->>Validator: Reject Save File (Abort Load)
  end
```
Sources: `[README.md:25]`, `[README.md:71-104]`, `[README.md:179]()`

---

## Sources
* `[README.md:12-180]()`

---

# Page: Known Gaps and Contributing

# Known Gaps and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document catalogs the known gaps, undocumented regions, and `TODO` items currently present in the `d2s-format` specification (`README.md:1-241`). Because the Diablo II `.d2s` save file format is a reverse-engineered binary specification, several sections—particularly specialized header blocks and advanced item attributes—remain incompletely documented. This page outlines these gaps, their exact byte locations, and the community-driven contribution model relying on GitHub issues and external implementations (such as `gucio321/d2d2s`) to decode them (`README.md:85`, `README.md:152`).

---

## Catalog of Header and Item TODO Regions

The binary specification identifies multiple regions within the 765-byte header and subsequent variable-length blocks that lack complete bit-level or byte-level documentation (`README.md:18-57`). 

### Header TODO Fields
* **Active Weapon**: Located at offset `0x10` with a length of 4 bytes (`README.md:27`, `README.md:181-183`). The exact bitfield or identifier mapping for weapon switch states remains marked as `TODO`.
* **Hotkeys**: Located at offset `0x38` spanning 64 bytes (`README.md:38`, `README.md:232-234`). The specific mapping of key bindings to skill IDs or interface actions within this array is unmapped.
* **Map**: Located at offset `0xAB` spanning 4 bytes (`README.md:45`). While map seeds are partially understood, auxiliary flags and exploration status flags associated with this region require further analysis.
* **Quest**: Located at offset `0x14F` spanning 298 bytes (`README.md:53`). This large block stores quest progression across acts, but internal bit offsets for individual quest states are pending full documentation.
* **NPC**: Located at offset `0x2CA` spanning 51 bytes (`README.md:55`). This block handles NPC interaction flags and intro states.

### Item Sub-Structure Gaps
Beyond the header, variable-length item lists (`README.md:57`) contain complex internal flags that require empirical verification:
* **Sockets**: While socket presence is tracked via base item bitfields, the precise layout of socketed gem/jewel/rune insertion data inside extended item data requires systematic reverse-engineering.
* **Runewords**: Runeword identification flags exist, but the specific attributes applied by dynamic runeword generation algorithms are typically re-derived by parsers using external data files (`ItemStatCost.txt`) rather than fully parsed from static save bytes.
* **Low Quality**: Specific degradation modifiers and durability multipliers for low-quality item variants lack complete bit-width documentation within the 4-bit quality and modifier structures.

```mermaid
Title: SpecGapMapping
graph TD
    ActiveWeapon["Active Weapon (0x10)"] --> ReadmeHeader["README.md:27"]
    HotkeysField["Hotkeys (0x38)"] --> ReadmeHeaderHotkeys["README.md:38"]
    MapField["Map Field (0xAB)"] --> ReadmeHeaderMap["README.md:45"]
    QuestBlock["Quest Block (0x14F)"] --> ReadmeHeaderQuest["README.md:53"]
    NpcBlock["NPC Block (0x2CA)"] --> ReadmeHeaderNpc["README.md:55"]
    ChecksumLogic["Checksum Algorithm"] --> ChecksumIssue["README.md:85"]
    GoChecksum["CalculateChecksum"] --> GoImpl["README.md:152"]
```

Sources: `README.md:27-55`, `README.md:85`, `README.md:152`, `README.md:181-234`

---

## Maintenance and External Implementations

Because the specification repository (`https://github.com/krisives/d2s-format`) is documentation-only, maintaining accuracy requires cross-referencing external parsers and community issue trackers (`README.md:85`, `README.md:152`). 

When contributors discover new byte layouts or correct checksum algorithms (such as the rolling 32-bit checksum implementation cited in issue #5), they submit updates via GitHub issues and pull requests (`README.md:85`). External Go and JavaScript implementations provide reference validation for these discoveries (`README.md:87-146`, `README.md:155-174`).

```mermaid
Title: ContributionWorkflow
graph TD
    UnknownBinary["Unknown Binary Offset"] --> IssueSubmission["GitHub Issues"]
    IssueSubmission --> ExternalParser["External Implementation d2s.go"]
    ExternalParser --> SpecDocumentation["README.md Documentation"]
    SpecDocumentation --> ParserValidation["Parser Validation"]
```

Sources: `README.md:85`, `README.md:87-146`, `README.md:152`, `README.md:155-174`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This wiki page provides formal technical definitions and reference pointers for key terms, data structures, magic numbers, and bitfields specific to the Diablo II `.d2s` save file format specification in `README.md`. Each entry bridges natural language terminology with its binary representation and offset location within the file format.

---

## Term Definitions (A–M)

### .d2s
The primary binary file format used by Diablo II to store single-player and multiplayer character save data, containing character attributes, quests, waypoints, statistics, and equipped/inventory items (`README.md:8-10`()).

### Checksum
A 32-bit rolling integer value stored at header offset `0x0C` (bytes 12–15) used by the game engine to validate file integrity; computed by zeroing the checksum field, iterating over all file bytes with a bitwise left shift and addition, and writing the result in little-endian byte order (`README.md:26-26`, `README.md:71-104`()).

### Character Status Bitfield
An 8-bit field located at offset `0x24` that encodes character state flags, notably Hardcore (bit 2), Death status (bit 3), and Expansion status (bit 5) (`README.md:29-29`, `README.md:196-210`()).

### Compact
An item flag within the 112-bit base item bitfield indicating whether an item uses a reduced data layout omitting extended properties like sockets, custom graphics, class-specific data, and quality fields (`README.md:57-57`()).

### Custom Graphics
An extended item property flag indicating the presence of custom graphic indices within non-Compact items (`README.md:57-57`()).

### Difficulty Bitfield
A 3-byte structure located at offsets `0xA8–0xAA` representing progression and completion states across Normal, Nightmare, and Hell difficulties (`README.md:44-44`()).

### Ear
An item type flag designating player ear trophies harvested in PvP combat, encoding player level and name data (`README.md:57-57`()).

### Ethereal
An item property flag specifying that an item is ethereal, granting modified durability and stat requirements (`README.md:57-57`()).

### Equipped Slot
An item position indicator designating items worn on the character body (e.g., helm, armor, rings) rather than stored in inventory, stash, or belt (`README.md:57-57`()).

### Hardcore
Character status flag stored at bit 2 of the 1-byte status field at offset `0x24`, enforcing permanent character death upon zero hit points (`README.md:204-204`()).

### ItemStatCost.txt
The game data text reference file defining stat modifier keys, bit allocation sizes (`Save Bits`), and parameter sizes (`Param Bits`) used when parsing item attribute mods (`README.md:56-56`()).

### 'JM' Magic
The two-character ASCII magic string (`0x4A4D`) marking the beginning of item list structures following the stats section (`README.md:57-57`()).

### Little Endian
The native x86 byte ordering convention used for all multi-byte integers (16-bit, 32-bit) throughout the `.d2s` binary format, where the least significant byte is stored first (`README.md:12-14`()).

Sources: `README.md:1-241`()

---

## Term Definitions (N–Z)

### Map Seed
A 4-byte random seed value stored at offset `0xAB` used by the client to deterministically generate wilderness, dungeon layouts, and static map features (`README.md:45-45`()).

### Merc (Mercenary)
The mercenary data block spanning offsets `0xB1` to `0xBE`, containing mercenary resurrection status (`0xB1`), random seed (`0xB3`), name identifier (`0xB7`), type (`0xB9`), and accumulated experience (`0xBB`) (`README.md:47-51`()).

### Mods
The list of attribute modifiers attached to items, encoded using 9-bit keys referencing `ItemStatCost.txt` alongside associated value bits (`README.md:56-56`()).

### NPC Block
A 51-byte data block located at offset `0x2CA` storing non-player character interaction states and quest progression milestones (`README.md:55-55`()).

### Param Bits
The bit-length specification defined in `ItemStatCost.txt` for extra parameters associated with specific item modification stats (`README.md:56-56`()).

### Parent
An item hierarchy specifier identifying where an item is contained (e.g., stored in inventory/stash, equipped on body, inside belt, or on cursor) (`README.md:57-57`()).

### Personalized
An item property flag indicating that an item has been personalized by Larzuk, embedding the owner's character name into the item data (`README.md:57-57`()).

### Quality
A 4-bit field in extended item structures denoting item grade (e.g., Low Quality, Normal, Superior, Magic, Set, Rare, Unique, Crafted) (`README.md:57-57`()).

### Quest Block
A 298-byte block starting at offset `0x14F` containing quest completion flags, difficulty progression flags, and act transition markers (`README.md:53-53`()).

### Runeword
An item property flag indicating that socketed runes inserted in a specific order have formed a powerful runeword combination (`README.md:57-57`()).

### Save Bits
The bit-length attribute from `ItemStatCost.txt` defining how many bits must be read to extract a particular item mod's value (`README.md:56-56`()).

### Signature `0xaa55aa55`
The mandatory 4-byte magic number located at file offset `0x00` that identifies a valid `.d2s` stream (`README.md:23-23`()).

### Socketed
An item property flag indicating that an item contains one or more sockets capable of holding gems, jewels, or runes (`README.md:57-57`()).

### Starter Gear
An item flag denoting items initially equipped on fresh characters upon creation (`README.md:57-57`()).

### Stash
A storage sub-location within the item parent hierarchy representing the player's personal or shared bank storage (`README.md:57-57`()).

### Stats 9-bit Encoding
The variable-length section starting at offset `0x2FD` where character attributes (strength, dexterity, vitality, energy, life, mana) are encoded using 9-bit keys (`README.md:56-56`()).

### Version ID
A 4-byte integer located at offset `0x04` identifying the game engine version (e.g., `71`, `87`, `89`, `92`, `96`) associated with the save file layout (`README.md:24-24`, `README.md:59-68`()).

### Waypoint 'WS' Structure
An 81-byte waypoint region located at offset `0x279` prefixed with the ASCII magic characters `'WS'` (`0x5753`), containing difficulty-specific waypoint activation bitfields (`README.md:54-54`()).

Sources: `README.md:1-241`()

---

## Architectural Mapping

The following diagrams bridge natural language save-file terminology to their corresponding implementation entities and function hooks in parser codebases.

Diagram Title: "Natural Language to Code Entity Mapping for Checksum"
```mermaid
graph TD
    NLP1["NaturalLanguageSpace: Checksum Calculation"] --> Code1["CodeEntitySpace: calculateSum"]
    NLP2["NaturalLanguageSpace: File Buffer Stream"] --> Code2["CodeEntitySpace: readSafeFile"]
    NLP3["NaturalLanguageSpace: Little Endian Conversion"] --> Code3["CodeEntitySpace: littleToBigEndian"]
    
    sub5["Sources: README.md:71-146"]
```
Sources: `README.md:71-146`()

Diagram Title: "Header Offset to Parser Data Structure Mapping"
```mermaid
graph TD
    TermSignature["GlossaryTerm: Signature 0xaa55aa55"] --> Offset0["HeaderOffset: 0x00"]
    TermVersion["GlossaryTerm: Version ID"] --> Offset4["HeaderOffset: 0x04"]
    TermChecksum["GlossaryTerm: Checksum"] --> Offset12["HeaderOffset: 0x0C"]
    TermStatus["GlossaryTerm: Character Status"] --> Offset36["HeaderOffset: 0x24"]
    TermWaypoint["GlossaryTerm: Waypoint WS Structure"] --> Offset633["HeaderOffset: 0x279"]
    TermStats["GlossaryTerm: Stats 9-bit Encoding"] --> Offset765["HeaderOffset: 0x2FD"]

    sub6["Sources: README.md:21-58"]
```
Sources: `README.md:21-58`()