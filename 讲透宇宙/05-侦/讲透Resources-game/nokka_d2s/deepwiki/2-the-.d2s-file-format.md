<!-- source: DeepWiki mcp.deepwiki.com · repo nokka/d2s · page 2 The .d2s File Format · fetched 2026-11-16 -->

# The .d2s File Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the binary save format used by Diablo II, which is parsed by the `d2s` package [README.md:5]. A `.d2s` file contains all character state, including metadata, attributes, skills, items, quest progress, and expansion-specific data structures. 

As a parent page, this document outlines the macro-level layout of the binary structure and delegates deep technical specifics to its child pages:
- For header fields, magic numbers, checksums, and timestamps, see [Header Layout](#2.1).
- For attribute bitstreams, magical property mappings, 9-bit IDs, and bit-reversal mechanics, see [Bit-Level Sections](#2.2).

---

## High-Level Binary Save Layout

The `.d2s` file is organized into sequential sections starting with a fixed-size 765-byte header, followed by variable-length bitstreams and byte-aligned structures for attributes, skills, items, and expansion extensions (such as mercenaries and corpses).

```mermaid
graph TD
    A["".d2s Binary File""] --> B["Header Section (765 Bytes)"]
    A --> C["Attributes Section (Bitstream)"]
    A --> D["Skills Section (64 Bytes)"]
    A --> E["Items Section (Item Lists)"]
    A --> F["Expansion Sections (Corpse / Merc / Golem)"]
    
    B --> BA["d2s.Parse Header Layout"]
    C --> CA["Bit-Level Attributes Parser"]
    E --> EA["ParseItemList Function"]
    F --> FA["Conditional Expansion Buffers"]
```
Sources: `README.md:54-94`

---

## 1. Header Layout

The file begins with a fixed `765-byte` header containing essential character metadata [README.md:57]. This includes the file identifier, version ID, file size, checksum, active weapon swap, character name, status flags, progression, class, level, timestamps, assigned skills, mouse button bindings, difficulty, map ID, mercenary data, quests, waypoints, and NPC introductions [README.md:59-94].

Because the header contains fixed offsets and multi-byte values, it serves as the initial entry point for the parser to validate file integrity and extract high-level character attributes.

For complete details on the 765-byte layout, field offsets, identifiers, and waypoint data, see [Header Layout](#2.1).

Sources: `README.md:54-94`

---

## 2. Bit-Level Sections

Following the header, the format transitions from byte-aligned fields to compressed bitstreams. The attributes section stores character stats (strength, dexterity, vitality, energy, gold, experience) using variable-width bit fields. Magical items and attributes rely on specific bit IDs, termination markers (such as `0x1ff`), and bit-reversal routines to correctly decode property values.

```mermaid
graph LR
    Stream["Binary Stream"] --> Reader["bitReader Struct"]
    Reader --> ReadBits["ReadBits Method"]
    ReadBits --> Align["Byte Alignment"]
    ReadBits --> Rev["Bit Reversal / 0x1ff Terminator"]
```
Sources: `README.md:1-53`

For detailed technical breakdowns of attribute bitstreams, magical properties, and bit-level parsing logic, see [Bit-Level Sections](#2.2).

Sources: `README.md:1-53`

---

## 3. Items and Equipment

The items section follows the attributes and skills bitstreams. Diablo II save files store items in a sequential list covering equipped gear, inventory, belt, stash (in expansion mode), and cube contents. Each item entry begins with header markers (such as `JM`), followed by item flags, location data, type codes, and advanced property bitstreams for socketables, rare/crafted attributes, and runewords.

Sources: `README.md:1-53`

---

## 4. Expansion, Corpse, and Mercenary Sections

Expansion characters include additional trailing blocks that capture state specific to the Lord of Destruction expansion. These sections include mercenary equipment and experience, player corpse records (marked with `kf` headers), and Iron Golem item links. If a character is saved in classic mode, these sections are omitted.

Sources: `README.md:1-53`

---

