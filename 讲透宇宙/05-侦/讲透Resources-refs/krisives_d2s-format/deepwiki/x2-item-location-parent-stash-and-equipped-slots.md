<!-- source: DeepWiki mcp.deepwiki.com · repo krisives/d2s-format · extra page Item Location: Parent, Stash and Equipped Slots · fetched 2026-11-16 -->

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

