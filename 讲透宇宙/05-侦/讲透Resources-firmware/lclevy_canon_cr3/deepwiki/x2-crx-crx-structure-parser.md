<!-- source: DeepWiki mcp.deepwiki.com · repo lclevy/canon_cr3 · extra page Crx — CRX Structure Parser · fetched 2026-11-16 -->

# Crx — CRX Structure Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CRaw3/Crx.py](CRaw3/Crx.py)

</details>



### Purpose and Scope
The `Crx` class is responsible for parsing the proprietary Canon CRX raw image data stream stored within CR3 containers. Guided by parameters from the `cmp1` box, `Crx` deconstructs the byte stream into a rigid hierarchical structure consisting of **Tiles**, **Planes**, and **Subbands**. This page documents the class implementation, its binary struct definitions, parsing algorithms, validation checks, and introspection methods.

Sources: `[CRaw3/Crx.py:6-14]()`

---

### 1. Data Structures and Binary Markers

The CRX stream is organized around three distinct markers (`0xff01`, `0xff02`, and `0xff03`), each paired with big-endian `struct` layouts and `namedtuple` definitions for convenient field extraction.

*   **Tiles (`Crx.TILE_MARKER = 0xff01`)**: Defined by `S_CRXTILE` (`>HHLH2s`), mapping to `NT_CRXTILE`.
*   **Planes (`Crx.PLANE_MARKER = 0xff02`)**: Defined by `S_CRXPLANE` (`>HHLL`), mapping to `NT_CRXPLANE`.
*   **Subbands (`Crx.SUBBAND_MARKER = 0xff03`)**: Defined by `S_CRXSUBBAND` (`>HHLL`), mapping to `NT_CRXSUBBAND`.

| Entity | Marker Constant | Struct Format | NamedTuple | Key Fields |
| :--- | :--- | :--- | :--- | :--- |
| **Tile** | `0xff01` (`CRaw3/Crx.py:89`) | `>HHLH2s` (`CRaw3/Crx.py:87`) | `NT_CRXTILE` (`CRaw3/Crx.py:88`) | `index`, `offset`, `size` |
| **Plane** | `0xff02` (`CRaw3/Crx.py:53`) | `>HHLL` (`CRaw3/Crx.py:51`) | `NT_CRXPLANE` (`CRaw3/Crx.py:52`) | `index`, `offset`, `size`, `supportsPartial`, `roundedBits` |
| **Subband** | `0xff03` (`CRaw3/Crx.py:18`) | `>HHLL` (`CRaw3/Crx.py:16`) | `NT_CRXSUBBAND` (`CRaw3/Crx.py:17`) | `index`, `offset`, `size`, `supportsPartial`, `quantValue`, `val_19bits` |

Sources: `[CRaw3/Crx.py:16-19](), [CRaw3/Crx.py:51-53](), [CRaw3/Crx.py:87-89]()`

---

### 2. Hierarchical Parsing Engine

The parsing process follows a top-down traversal strategy implemented across three primary methods: `parse_tile()`, `parse_plane()`, and `parse_subband()`.

```mermaid
graph TD
    A["parse_tile()"] -->|"Iterates Ticks & 0xff01"| B["parse_plane()"]
    B -->|"Iterates Planes & 0xff02"| C["parse_subband()"]
    C -->|"Parses 0xff03 Markers"| D["Populates subbands dict"]
    
    subgraph "Code Entity Space"
        A
        B
        C
        D
    end
```
*Figure 1: Hierarchical parsing flow from tiles down to subbands.*

Sources: `[CRaw3/Crx.py:20-115]()`

#### Tile Parsing (`parse_tile`)
`parse_tile()` initializes the data offset using the base address and `cmp1.hsize`. It loops through the header, checking for `TILE_MARKER` (`0xff01`) and length `8`. It determines the expected subband count based on wavelet levels (`cmp1.wl`), then invokes `parse_plane()` for each tile.

Sources: `[CRaw3/Crx.py:91-115]()`

#### Plane Parsing (`parse_plane`)
`parse_plane()` processes chunks within a tile by matching `PLANE_MARKER` (`0xff02`). It extracts bitfields for `pindex`, `supportsPartial`, and `roundedBits`, then delegates inner parsing to `parse_subband()`.

Sources: `[CRaw3/Crx.py:55-85]()`

#### Subband Parsing (`parse_subband`)
`parse_subband()` unpacks `S_CRXSUBBAND` structures following `SUBBAND_MARKER` (`0xff03`). Bitwise operations extract individual properties:
*   `sb_index`: Bits 28–31 (`(val & 0xf0000000) >> 28`)
*   `supportsPartial`: Bit 27 (`(val & 0x08000000) >> 27`)
*   `quantValue`: Bits 19–26 (`(val & 0x07f80000) >> 19`)
*   `_19bits`: Bits 0–18 (`(val & 0x0007ffff)`)

Sources: `[CRaw3/Crx.py:20-49]()`

---

### 3. Size Consistency and Validation Checks

To guarantee bitstream integrity, `Crx` performs strict size assertions at every level of the hierarchy:

1.  **Subband Count Check**: Validates that if wavelet level `cmp1.wl > 0`, exactly 10 subbands are present; otherwise, exactly 1 subband is found.
    *   Code reference: `[CRaw3/Crx.py:46-49]()`
2.  **Plane Size Check**: Verifies that a plane's total size (`psize`) matches the sum of all inner subband sizes.
    *   Code reference: `[CRaw3/Crx.py:79-81]()`
3.  **Tile Size Check**: Verifies that a tile's total size (`tsize`) matches the sum of all inner plane sizes.
    *   Code reference: `[CRaw3/Crx.py:109-111]()`

Sources: `[CRaw3/Crx.py:46-49](), [CRaw3/Crx.py:79-81](), [CRaw3/Crx.py:109-111]()`

---

### 4. Display and Introspection Methods

For debugging and inspection, `Crx` provides formatted dump utilities that output hierarchical details to standard output:

*   `display_tiles()`: Iterates over `self.tiles` and prints tile index, offset, and size (`[CRaw3/Crx.py:117-119]()`).
*   `display_planes()`: Iterates over `self.planes` and prints plane attributes including index, offset, size, partial support, and rounded bits (`[CRaw3/Crx.py:121-124]()`).
*   `display_subbands()`: Iterates over `self.subbands`, printing subband parameters alongside a hex dump of the first 64 bytes of subband payload data (`[CRaw3/Crx.py:126-131]()`).

Sources: `[CRaw3/Crx.py:117-131]()`

---

### 5. Architecture and Class Entity Mapping

```mermaid
classDiagram
    class Crx {
        +int base
        +bytes data
        +Cmp1 cmp1
        +dict tiles
        +dict planes
        +dict subbands
        +parse_tile() int
        +parse_plane(d, ttotal, tindex) int
        +parse_subband(d, ptotal, tindex, pindex) int
        +display_tiles() void
        +display_planes() void
        +display_subbands() void
    }

    class NT_CRXTILE {
        +int index
        +int offset
        +int size
    }

    class NT_CRXPLANE {
        +int index
        +int offset
        +int size
        +int supportsPartial
        +int roundedBits
    }

    class NT_CRXSUBBAND {
        +int index
        +int offset
        +int size
        +int supportsPartial
        +int quantValue
        +int val_19bits
    }

    Crx --> NT_CRXTILE : "contains"
    Crx --> NT_CRXPLANE : "contains"
    Crx --> NT_CRXSUBBAND : "contains"
```
*Figure 2: Mapping of `Crx` class attributes and associated named tuples.*

Sources: `[CRaw3/Crx.py:6-131]()`

---

