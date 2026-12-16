<!-- source: DeepWiki mcp.deepwiki.com · repo krisives/d2s-format · page 2 Header Structure · fetched 2026-11-16 -->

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

