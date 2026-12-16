<!-- source: DeepWiki mcp.deepwiki.com · repo krisives/d2s-format · extra page Extended Item Data · fetched 2026-11-16 -->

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

