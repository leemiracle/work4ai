<!-- source: DeepWiki mcp.deepwiki.com · repo krisives/d2s-format · extra page Item Mods and ItemStatCost.txt · fetched 2026-11-16 -->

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

