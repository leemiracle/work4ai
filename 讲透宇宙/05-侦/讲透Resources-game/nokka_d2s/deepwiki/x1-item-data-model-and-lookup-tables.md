<!-- source: DeepWiki mcp.deepwiki.com · repo nokka/d2s · extra page Item Data Model and Lookup Tables · fetched 2026-11-16 -->

# Item Data Model and Lookup Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [item.go](item.go)

</details>



## Purpose and Scope
This section details the internal representation of items parsed from Diablo II `.d2s` save files within the `d2s` Go library. It covers the comprehensive `Item` Go struct, category detection logic (`getTypeID`), item code constants, and the underlying data structures that map binary identifiers to human-readable names, magical properties, attributes, and socketed inventories.

Sources: `item.go:1-76`

---

## The `Item` Struct
The `Item` struct serves as the primary data model for every item encountered in a character save file, whether equipped, in inventory, in a stash, or inside a container (like a cube or socketed item). It holds raw binary flags (identified, socketed, ethereal, etc.), positional data, quality tiers, and complex nested attributes such as runewords, set bonuses, magical affixes, and nested socketed items.

```go
type Item struct {
	Identified          uint64             `json:"identified"`
	Socketed            uint64             `json:"socketed"`
	// ... position, type, and quality metadata ...
	MagicAttributes     []MagicAttribute   `json:"magic_attributes"`
	SocketedItems       []Item             `json:"socketed_items"`
	BaseDamage          *WeaponDamage      `json:"base_damage,omitempty"`
}
```

Key fields include:
- **Binary State Flags**: `Identified`, `Socketed`, `Ethereal`, `StarterItem`, `SimpleItem`, `Personalized`, `GivenRuneword` [item.go:4-14]
- **Location & Position**: `LocationID`, `EquippedID`, `PositionX`, `PositionY`, `AltPositionID` [item.go:16-20]
- **Classification**: `Type`, `TypeID`, `TypeName` [item.go:21-23]
- **Durability & Stats**: `DefenseRating`, `MaxDurability`, `CurrentDurability`, `Quantity` [item.go:34-38]
- **Affixes & Names**: `MagicPrefix`, `MagicPrefixName`, `MagicSuffix`, `MagicSuffixName`, `RareName`, `RareName2`, `UniqueID`, `UniqueName`, `RunewordName`, `SetName` [item.go:39-56]
- **Nested Structures**: `MagicAttributes`, `SocketedItems`, `BaseDamage`, `RunewordAttributes`, `SetAttributes` [item.go:45-59]

Sources: `item.go:4-60`

---

## Item Type Classification (`getTypeID`)
During parsing, items are categorized to determine their base category using the `Item.getTypeID()` method. This method inspects the item's string code (`i.Type`) against known lookup maps (`armorCodes`, `shieldCodes`, `weaponCodes`) to return an internal category identifier.

```mermaid
graph TD
    sub-graph-code["Code Entity Space"]
        ItemStruct["Item.getTypeID()"] --> CheckArmor["armorCodes[i.Type]"]
        CheckArmor -->|Exists| ReturnArmor["armor (const)"]
        CheckArmor -->|Not Found| CheckShield["shieldCodes[i.Type]"]
        CheckShield -->|Exists| ReturnShield["shield (const)"]
        CheckShield -->|Not Found| CheckWeapon["weaponCodes[i.Type]"]
        CheckWeapon -->|Exists| ReturnWeapon["weapon (const)"]
        CheckWeapon -->|Not Found| ReturnOther["other (const)"]
    end

    style ItemStruct fill:#none,stroke:#000
    style CheckArmor fill:#none,stroke:#000
    style CheckShield fill:#none,stroke:#000
    style CheckWeapon fill:#none,stroke:#000
```
*Figure: Flow of item type identification through `getTypeID`.*

Sources: `item.go:62-76`

---

## Item Codes and Constants
Diablo II references items using 3-character string codes (e.g., `"utp"` for Archon Plate, `"dr6"` for Alpha Helm). The codebase defines extensive string constants representing armor, weapons, shields, and miscellaneous gear types.

```go
const (
	AlphaHelm         string = "dr6"
	AncientArmor      string = "aar"
	Antlers           string = "dr3"
	ArchonPlate       string = "utp"
	Armet             string = "ulm"
    // ...
)
```

These constants map directly to lookup tables that feed into parser logic to decode base statistics, permitted socket counts, and valid magical property ranges.

Sources: `item.go:79-163`

---

## Item Data Architecture
The following diagram illustrates how the `Item` struct encapsulates scalar properties, collections of attributes, and recursive child items (such as gems or runes slotted into equipment).

```mermaid
graph TD
    sub-graph-code["Code Entity Space"]
        Item["Item struct"] --> ScalarFields["Primitive Flags & Stats\nIdentified, Ethereal, Level, Quality"]
        Item --> Affixes["Affix Metadata\nMagicPrefix, MagicSuffix, RareName, UniqueID"]
        Item --> MagicAttributes["MagicAttributes []MagicAttribute"]
        Item --> SocketedItems["SocketedItems []Item"]
        Item --> BaseDamage["BaseDamage *WeaponDamage"]
        
        SocketedItems --> ChildItem["Item struct (Recursive)"]
    end
```
*Figure: Structural composition of the `Item` Go type.*

Sources: `item.go:4-60`

---

