<!-- source: DeepWiki mcp.deepwiki.com · repo nokka/d2s · page 3 Parsing Pipeline · fetched 2026-11-16 -->

# Parsing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [d2s.go](d2s.go)

</details>



## Purpose and Scope

This page provides a high-level overview of how the `d2s` library orchestrates the sequential reading and parsing of a Diablo II binary save file (`.d2s`). The core entry points `Parse()` and `ParseFromContent()` delegate raw binary ingestion to the internal `parse()` function [d2s.go:14-30](), which sequences through fixed-size headers, bit-packed attributes, static skill lists, and dynamic item trees.

Because this is a parent page, deep technical dives into bit-manipulation internals, complex item data models, and conditional expansion-only structures are delegated to the child pages:
- **bitReader Utility**: See [bitReader Utility](#3.1).
- **Item Parsing**: See [Item Parsing](#3.2).
- **Corpse, Mercenary and Iron Golem Sections**: See [Corpse, Mercenary and Iron Golem Sections](#3.3).

Sources: `[d2s.go:1-73]()`

---

## Orchestration Flow

The parsing pipeline executes sequentially because Diablo II save files contain a mix of fixed-size byte blocks, length-prefixed arrays, and bitstreams lacking explicit section length markers. The order of parsing is strictly maintained by `parse()` [d2s.go:32-73]().

```mermaid
graph TD
    A["Parse / ParseFromContent"] --> B["parseHeader"]
    B --> C["parseAttributes"]
    C --> D["parseSkills"]
    D --> E["parseItems"]
    E --> F["parseCorpse"]
    F --> G{"status.Expansion?"}
    G -- Yes --> H["parseMercItems"]
    H --> I{"Class == Necromancer & Expansion?"}
    G -- No --> J[End]
    I -- Yes --> K["parseIronGolem"]
    I -- No --> J[End]
```
*Figure 1: High-level sequence of section parsers inside `parse()`.*

Sources: `[d2s.go:14-73]()`

---

## Pipeline Stages and Child Pages

### 1. Header, Attributes, and Skills
- **Header (`parseHeader`)**: Ingests the initial 765-byte character header (plus 2 bytes overlap from attributes) into the `Header` struct [d2s.go:76-94]().
- **Attributes (`parseAttributes`)**: Utilizes a `bitReader` wrapper around `io.ByteReader` to stream 9-bit attribute identifiers until the `0x1ff` terminator is encountered [d2s.go:97-162](). For bit-level reading mechanics, see [bitReader Utility](#3.1).
- **Skills (`parseSkills`)**: Reads a 32-byte skill structure, validating the `"if"` magic header and applying class-specific offsets from `skillOffsetMap` [d2s.go:167-206]().

### 2. Items and Containers
- **Items (`parseItems`)**: Expects the `"JM"` header signature, then delegates item list parsing to `ParseItemList` [d2s.go:210-234](). This covers inventory, stash, cube, and equipped items.
- For detailed item structures, rare/crafted/runeword bit flags, and socketable stat applications, see [Item Parsing](#3.2).

### 3. Expansion-Only and Conditional Sections
- **Corpse (`parseCorpse`)**: Reads player corpse data, checking for death state via item counts [d2s.go:236-250]().
- **Mercenary and Iron Golem**: Conditionally parsed if the character is flagged as an expansion character (`status.Expansion`), with Iron Golems further restricted to Necromancers [d2s.go:57-70]().
- For detailed header signatures (`JM`, `jf`, `kf`) and conditional byte offsets, see [Corpse, Mercenary and Iron Golem Sections](#3.3).

```mermaid
graph LR
    subgraph "Natural Language Space"
        N1["Header Data"] --> N2["Attribute Bitstream"]
        N2 --> N3["Skill Allocations"]
        N3 --> N4["Item Container Trees"]
        N4 --> N5["Corpse & Mercenary"]
    end
    subgraph "Code Entity Space"
        C1["parseHeader(io.Reader, *Character)"] --> C2["parseAttributes(io.ByteReader, *Character)"]
        C2 --> C3["parseSkills(io.Reader, *Character)"]
        C3 --> C4["parseItems(io.ByteReader, *Character)"]
        C4 --> C5["parseCorpse / parseMercItems"]
    end
    N1 -.-> C1
    N2 -.-> C2
    N3 -.-> C3
    N4 -.-> C4
    N5 -.-> C5
```
*Figure 2: Mapping natural language save sections to their corresponding Go functions.*

Sources: `[d2s.go:32-250]()`

---

