<!-- source: DeepWiki mcp.deepwiki.com · repo nokka/d2s · extra page Socketables · fetched 2026-11-16 -->

# Socketables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [item.go](item.go)
- [socketables.go](socketables.go)

</details>



## Purpose and Scope

This page documents the technical implementation and data layout of socketables (runes, gems, and skulls) within the `d2s` library. It details how stat bonuses for socketed items are structured across weapons, armor, and shields, and how these bonuses are represented through Go data structures and lookup tables.

Sources: [`socketables.go:1-96]()`, [`item.go:1-60]()`

---

## Socketable Data Structures

When an item contains socketed components (such as runes or gems), the base `Item` struct tracks them using `SocketedItems`, which is a slice of nested `Item` objects. Each socketable item brings its own set of magical bonuses that modify the host item's properties. 

These bonuses are predefined in lookup maps keyed by item constant names (e.g., `ElRune`, `ChippedAmethyst`), mapping to slices of `MagicAttribute` structures. Each `MagicAttribute` contains an attribute identifier (`ID`), a description template string (`Name`), and numerical parameter values (`Values`).

```mermaid
graph TD
    sub5["Code Entity Space"]
    A["Item struct"] --> B["SocketedItems []Item"]
    B --> C["Nested Item"]
    D["socketablesWeapons map"] --> E["MagicAttribute struct"]
    F["socketablesArmor map"] --> E
    E --> G["ID, Name, Values"]

    sub6["Natural Language Space"]
    H["Host Weapon/Armor"] --> I["Socketed Runes/Gems"]
    I --> J["Stat Bonuses"]
```
*Figure 1: Natural Language to Code Entity Space mapping for socketable attributes.*

Sources: [`item.go:55-60]()`, [`socketables.go:3-87]()`

---

## Weapon Socketable Bonuses

The library defines weapon socketable effects in the `socketablesWeapons` map [`socketables.go:3-87]()`. Each rune and tier of gem/skull provides specific enhancements when inserted into a weapon socket.

### Table: Example Weapon Socketable Runes and Gems

| Socketable Constant | Attribute ID(s) | Description | Values |
| :--- | :--- | :--- | :--- |
| `ElRune` | 19, 89 | `+{0} to Attack rating`, `+{0} to Light Radius` | `[50]`, `[1]` [`socketables.go:5]()` |
| `NefRune` | 81 | `Knockback` | `[1]` [`socketables.go:8]()` |
| `EthRune` | 116 | `{0}% Target Defense` | `[-25]` [`socketables.go:9]()` |
| `ShaelRune` | 93 | `{0}% Increased Attack Speed` | `[20]` [`socketables.go:17]()` |
| `ZodRune` | 152 | `Indestructible` | `[1]` [`socketables.go:37]()` |
| `ChippedSkull` | 60, 62 | `{0}% Life Stolen Per Hit`, `{0}% Mana Stolen Per Hit` | `[2]`, `[1]` [`socketables.go:75]()` |

Sources: [`socketables.go:3-87]()`

---

## Armor and Shield Socketable Bonuses

Armor and shields utilize distinct attribute lookup maps (such as `socketablesArmor`) to define modifiers applied when gems, skulls, or runes are socketed into body armor, helms, or shields.

```mermaid
graph TD
    sub7["Code Entity Space"]
    P["ParseItemList"] --> Q["Item struct"]
    Q --> R["NrOfItemsInSockets"]
    Q --> S["SocketedItems []Item"]
    S --> T["socketablesArmor / socketablesWeapons lookup"]
    T --> U["MagicAttribute Assignment"]

    sub8["Natural Language Space"]
    V["Raw Item Data Stream"] --> W["Socket Count Extraction"]
    W --> X["Nested Socketable Parsing"]
    X --> Y["Applied Item Modifiers"]
```
*Figure 2: Data flow pipeline for resolving socketed items and their attribute bonuses.*

Sources: [`item.go:24-58]()`, [`socketables.go:89-96]()`

---

## Summary of Socketable Integration

The `Item` struct fields related to sockets provide the necessary metadata during binary stream parsing:
* `NrOfItemsInSockets`: Indicates how many socketables are currently inserted [`item.go:24]()`.
* `TotalNrOfSockets`: Represents the maximum capacity of sockets on the item [`item.go:37]()`.
* `SocketedItems`: Contains the parsed sub-items representing each rune, gem, or skull [`item.go:58]()`.

Sources: [`item.go:24-58]()`, [`socketables.go:1-96]()`

---

