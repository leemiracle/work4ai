<!-- source: DeepWiki mcp.deepwiki.com · repo krisives/d2s-format · page 3 Variable-Length Sections · fetched 2026-11-16 -->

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

