<!-- source: DeepWiki mcp.deepwiki.com · repo nokka/d2s · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [d2s.go](d2s.go)
- [item.go](item.go)
- [skills.go](skills.go)

</details>



## Purpose and Scope
This page provides a definitive reference for domain-specific, binary format, and library-specific terms used throughout the `d2s` Go parser package. Each entry explains the technical role of the term and points directly to the relevant data structures and parser functions in the codebase.

---

## File Format and Magic Headers

### `.d2s`
The binary file format utilized by Diablo II to persist complete character state, progression, attributes, equipment, stash, and quest data [README.md:5](). The parser ingests this file stream via `Parse` or `ParseFromContent` [d2s.go:14-30]().

### `JM` Header
The 2-byte magic identifier (`0x4A, 0x4D`) that marks the beginning of the character's item section (including inventory, stash, cube, and equipped items) [d2s.go:219-226](). 

### `if` Header
The 2-byte magic identifier (`0x69, 0x66`) located at the start of the skill allocation block, verified before parsing skill point indices [d2s.go:176-183]().

### `jf` Header
The magic header prefix associated with corpse item data structures, marking secondary item lists for deceased characters [d2s.go:236-237]().

### `kf` Header
The magic header prefix marking the start of the Iron Golem item data, which is parsed conditionally for Necromancer expansion characters [d2s.go:66-70]().

### `0x1ff` Terminator
A 9-bit sentinel value (`111111111` in binary) that signals the end of the attribute bitstream during attribute stream iteration [d2s.go:107-111]().

```
Title: Binary Marker to Parsing Function Mapping

graph TD
  subgraph "Binary Space"
    A["0x1ff Terminator"]
    B["'if' Header Bytes"]
    C["'JM' Header Bytes"]
  end
  subgraph "Code Entity Space"
    D["d2s.go:parseAttributes"]
    E["d2s.go:parseSkills"]
    F["d2s.go:parseItems"]
  end
  A --> D
  B --> E
  C --> F
```
*Sources: d2s.go:101-111, d2s.go:176-183, d2s.go:219-226*

---

## Item Terminology and Properties

### Simple Item
An item flag stored in the item binary structure (`SimpleItem`) indicating that the item is saved with a reduced set of binary attributes (typically basic potions or un-magical items) [item.go:10]().

### Socketables
Gems, runes, or jewels embedded inside socketed items. These are parsed recursively and stored in the `SocketedItems` slice of the parent `Item` struct [item.go:58]().

### Rarity IDs / Quality
The numeric identifier representing an item's classification quality (e.g., Low Quality, Normal, Superior, Magic, Set, Rare, Unique), mapped to the `Quality` field of the `Item` struct [item.go:27]().

```
Title: Item Property Data Model Mapping

graph TD
  subgraph "Natural Language Space"
    U["Simple Item Flag"]
    V["Embedded Socketed Items"]
    W["Item Quality / Rarity ID"]
  end
  subgraph "Code Entity Space"
    X["item.go:Item.SimpleItem"]
    Y["item.go:Item.SocketedItems"]
    Z["item.go:Item.Quality"]
  end
  U --> X
  V --> Y
  W --> Z
```
*Sources: item.go:10, item.go:27, item.go:58*

---

## Parser Utilities and Offsets

### `bitsRead` / `bitReader`
The internal bitstream reader utility struct and associated methods (such as `ReadBits`) used to parse packed bit-level attributes and magical properties that do not align with byte boundaries [d2s.go:97-100]().

### Skill Offset (`skillOffsetMap`)
A class-specific index offset mapping each character class (Amazon, Sorceress, Necromancer, Paladin, Barbarian, Druid, Assassin) to its respective starting index within the global 300+ skill ID list [skills.go:10-18](). The offset is retrieved via `skillOffsetMap` during `parseSkills` [d2s.go:185-188]().

*Sources: d2s.go:97-100, skills.go:10-18, d2s.go:185-188*

---

## Quests and Game State

### `prisonOfIce`
An Act V quest definition containing specific bitflags used to determine quest completion and whether the permanent "Scroll of Resistance" reward has been consumed by the character [README.md:170-176]().

*Sources: README.md:170-176*