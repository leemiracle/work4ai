<!-- source: DeepWiki mcp.deepwiki.com · repo krisives/d2s-format · page 5 Glossary · fetched 2026-11-16 -->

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