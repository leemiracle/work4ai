<!-- source: DeepWiki mcp.deepwiki.com · repo YosysHQ/icestorm · extra page HLC Format and ASC Conversion · fetched 2026-11-16 -->

# HLC Format and ASC Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [icebox/icebox_asc2hlc.py](icebox/icebox_asc2hlc.py)
- [icebox/icebox_colbuf.py](icebox/icebox_colbuf.py)
- [icebox/icebox_diff.py](icebox/icebox_diff.py)
- [icebox/icebox_explain.py](icebox/icebox_explain.py)
- [icebox/icebox_hlc2asc.py](icebox/icebox_hlc2asc.py)
- [icebox/icebox_html.py](icebox/icebox_html.py)
- [icebox/icebox_maps.py](icebox/icebox_maps.py)
- [icebox/icebox_stat.py](icebox/icebox_stat.py)
- [icebox/icebox_vlog.py](icebox/icebox_vlog.py)
- [icebox/tc_logic_xpr.py](icebox/tc_logic_xpr.py)
- [icebox/tc_rxlat_netnames.py](icebox/tc_rxlat_netnames.py)
- [icebox/tc_xlat_netnames.py](icebox/tc_xlat_netnames.py)

</details>



## Purpose and Scope

This page documents the **High-Level Configuration (HLC)** format and the two tools that translate between it and the `.asc` ASCII bitstream format: `icebox_asc2hlc.py` and `icebox_hlc2asc.py`. HLC is a human-readable, position-independent representation of an iCE40 FPGA configuration.

For documentation on the `.asc` format itself, see [3.2](#3.2). For the `icepack`/`iceunpack` tools that handle `.asc` ↔ `.bin` conversion, see [2.1](#2.1). For the `iceconfig` class that both tools use to load and write `.asc` files, see [2.2.1](#2.2.1).

---

## Overview of the HLC Format

The HLC format is a tiled, textual configuration format. It differs from `.asc` in three key ways:

| Property | `.asc` Format | HLC Format |
|---|---|---|
| Span wire names | Tile-local (`sp4_h_r_0`, etc.) | Position-independent (`span4_y3_g4_1`, etc.) |
| LUT contents | Raw 16-bit binary string | Human-readable logic expression (`a & b \| !c`) |
| `fabout` net at global buffer tiles | `fabout` | `glb_netwk_N` |

### HLC File Structure

**Diagram: HLC File Structure**

```mermaid
block-beta
  columns 1
  block:preamble["Preamble"]
    A["device &quot;HX1K&quot; 12 16"]
    B["warmboot = off"]
  end
  block:tiles["Tile Blocks (one per active tile)"]
    C["logic_tile X Y\n  src_net -> dst_net\n  src_net ~> dst_net\n  lc N { ... }"]
    D["io_tile X Y\n  src_net -> dst_net"]
    E["ramb_tile X Y / ramt_tile X Y\n  src_net -> dst_net"]
  end
```

Sources: [icebox/icebox_hlc2asc.py:566-626]()

### HLC Syntax Summary

| Syntax | Meaning |
|---|---|
| `device "HX1K" 12 16` | Device name and fabric dimensions |
| `warmboot = on\|off` | Warmboot flag (parsed but not encoded in `.asc`) |
| `logic_tile X Y` | Begin logic tile block at grid position (X, Y) |
| `io_tile X Y` | Begin IO tile block |
| `ramb_tile X Y` / `ramt_tile X Y` | Begin RAM tile blocks |
| `net_a -> net_b` | Buffer connection (active buffer from `net_a` to `net_b`) |
| `net_a ~> net_b` | Routing connection |
| `net_a -> net_b -> net_c` | Chained connections (shorthand) |
| `net .sym> name` | Assign debug symbol `name` to a net |

Within a `logic_tile` block, a `lc N` sub-block describes logic cell `N` (0–7). It contains a LUT represented as a logic expression over inputs `in_0`, `in_1`, `in_2`, `in_3`.

---

## `icebox_asc2hlc`: ASC → HLC

`icebox_asc2hlc.py` reads an `.asc` file via the `icebox.iceconfig` API and emits HLC to stdout.

**Diagram: asc2hlc Processing Pipeline**

```mermaid
flowchart LR
    ASC[".asc file"] --> IC["icebox.iceconfig\n.read_file()"]
    IC --> TILES["Tile Iteration"]
    TILES --> XLAT["translate_netname()\nfor span wires"]
    TILES --> FAB["lookup_fabout()\nfor fabout nets"]
    TILES --> LUT2EX["lut_to_logic_expression()\nfor LUT bits"]
    XLAT --> HLC["HLC output"]
    FAB --> HLC
    LUT2EX --> HLC
```

Sources: [icebox/icebox_asc2hlc.py:1-211]()

### `translate_netname`

[icebox/icebox_asc2hlc.py:56-211]()

```python
def translate_netname(x, y, fw, fh, net)
```

Converts a tile-local span wire name to a position-independent global name. The function takes the tile coordinates `(x, y)`, the fabric dimensions `(fw, fh)`, and the tile-local net name. It returns a globally unique name, or returns `net` unchanged if the name is not a span wire.

**Diagram: translate_netname Span Wire Families**

```mermaid
flowchart TD
  subgraph "Logic/RAM Tiles (interior)"
    A["sp4_h_r_N / sp4_h_l_N"] --> B["span4_yY_gG_I"]
    C["sp4_v_b_N / sp4_v_t_N"] --> D["span4_xX_gG_I"]
    E["sp4_r_v_b_N"] --> F["span4_xX_gG_I or dummy_yY_gG_I"]
    G["sp12_h_r_N / sp12_h_l_N"] --> H["span12_yY_gG_I"]
    I["sp12_v_b_N / sp12_v_t_N"] --> J["span12_xX_gG_I"]
  end
  subgraph "I/O Tiles (boundary)"
    K["span4_horz_N"] --> L["span4_yY_gG_I"]
    M["span4_vert_N"] --> N["span4_xX_gG_I"]
    O["span4_horz_r_N / span4_horz_l_N"] --> P["span4_bottom/top/left/right/topleft/bottomright"]
    Q["span4_vert_b_N / span4_vert_t_N"] --> R["span4_bottom/top/left/right/topleft/bottomright"]
  end
```

The global name format encodes the wire's geometric identity:
- `span4_yY_gG_I` — a horizontal span-4 wire at row `Y`, group `G`, index `I`
- `span4_xX_gG_I` — a vertical span-4 wire at column `X`, group `G`, index `I`
- `dummy_yY_gG_I` — a non-connecting stub wire (right edge of fabric)

Sources: [icebox/icebox_asc2hlc.py:56-211]()

### `lookup_fabout`

[icebox/icebox_asc2hlc.py:216-220]()

```python
def lookup_fabout(x, y)
```

Returns the human-readable name of the `fabout` net for IO tile `(x, y)`. For the eight IO tiles that feed the global buffer network (`GLB_NETWK_INTERNAL_TILES`), it returns `glb_netwk_N` (where `N` is the global net index). For all other IO tiles it returns `'fabout'`.

The constant `GLB_NETWK_INTERNAL_TILES` [icebox/icebox_asc2hlc.py:20-23]() specifies which IO tile positions correspond to each global network index.

Sources: [icebox/icebox_asc2hlc.py:20-23](), [icebox/icebox_asc2hlc.py:216-220]()

### `lut_to_logic_expression`

[icebox/icebox_asc2hlc.py:358-540]()

```python
def lut_to_logic_expression(lut, args)
```

Converts a raw 16-character LUT string (e.g. `'00010000'`) and a list of argument names (e.g. `['a', 'b', 'c', 'd']`) into a compact human-readable logic expression string (e.g. `'a & b & !c'`).

The algorithm works in stages:

1. **`discard_unused_arguments`** — removes inputs that have no effect on the output, reducing LUT width.
2. **Top-level AND/OR factoring** — detects inputs that make the output constant (0 or 1) when set to a specific value, extracting them as top-level `& arg` or `| !arg` factors.
3. **Top-level XOR factoring** — detects inputs that invert the output, extracting them as top-level `^ arg` factors.
4. **Ternary condition detection** — recognizes patterns of the form `condition ? a : b` among pairs of remaining arguments.
5. **Recursive descent** — applies the above steps recursively to the reduced LUT.

Helper functions:

| Function | Role |
|---|---|
| `discard_argument(lut, args, i, keep)` | Remove argument `i`, fixing its value to `keep` |
| `discard_unused_arguments(lut, args)` | Remove all arguments that do not affect the output |
| `negate_expr(expr)` | Negate a tuple-form logic expression (applying De Morgan's laws) |
| `stringify(expr, parenthize)` | Convert a tuple-form expression to a string |

Sources: [icebox/icebox_asc2hlc.py:238-540]()

---

## `icebox_hlc2asc`: HLC → ASC

`icebox_hlc2asc.py` reads an HLC file (from stdin or a file argument) and writes an `.asc` to stdout via `icebox.iceconfig.write_file('/dev/stdout')`.

**Diagram: hlc2asc Parser Class Hierarchy**

```mermaid
classDiagram
  class Main {
    +ic: iceconfig
    +device: str
    +warmboot: bool
    +tiles: dict
    +read(fields)
    +new_block(fields)
    +writeout()
  }
  class Tile {
    +ic: iceconfig
    +x: int
    +y: int
    +data: list
    +db: list
    +bits_lookup: dict
    +buffers: list
    +routings: list
    +bits_set: set
    +bits_cleared: set
    +apply_directive(*fields)
    +set_bits(bits)
    +read(fields)
    +new_block(fields)
  }
  class LogicTile {
    +read(fields)
    +new_block(fields)
  }
  class IOTile {
    +blocks: list
    +read(fields)
  }
  class RAMBTile {
    +power_up: bool
  }
  class RAMTTile {
  }
  Tile <|-- LogicTile
  Tile <|-- IOTile
  Tile <|-- RAMBTile
  Tile <|-- RAMTTile
  Main "1" --> "*" Tile : tiles dict
```

Sources: [icebox/icebox_hlc2asc.py:558-845]()

### `untranslate_netname`

[icebox/icebox_hlc2asc.py:30-279]()

```python
def untranslate_netname(x, y, fw, fh, net)
```

The inverse of `translate_netname`. Given a tile position `(x, y)`, fabric size `(fw, fh)`, and a global HLC net name, it returns the tile-local name expected by the `icebox` tile database. If the input net name does not match any recognized span wire pattern, it is returned unchanged.

The function handles all the same span wire families as `translate_netname`:
- `span4_yY_gG_I` → `sp4_h_r_N` or `sp4_h_l_N` (or `span4_horz_N` at IO tiles)
- `span4_xX_gG_I` → `sp4_v_b_N`, `sp4_v_t_N`, or `sp4_r_v_b_N`
- `span4_bottom_gG_I`, `span4_top_gG_I`, `span4_left_gG_I`, `span4_right_gG_I` → IO tile boundary names
- `span4_topleftN_I`, `span4_bottomrightN_I` → corner wire names
- `span12_*` variants follow the same pattern

Sources: [icebox/icebox_hlc2asc.py:30-279]()

### `revert_to_fabout`

[icebox/icebox_hlc2asc.py:287-294]()

```python
def revert_to_fabout(ic, x, y, net)
```

Called on the destination net of every buffer or routing statement in an IO tile. If `net` is `glb_netwk_N` and the current tile `(x, y)` matches the expected position for that global network (via `ic.gbufin_db()`), the function returns `'fabout'`. This restores the tile-database-compatible name. If the global network exists but the tile is not the right position, a `ParseError` is raised.

Sources: [icebox/icebox_hlc2asc.py:287-294]()

### `logic_expression_to_lut`

[icebox/icebox_hlc2asc.py:381-506]()

```python
def logic_expression_to_lut(s, args)
```

The inverse of `lut_to_logic_expression`. Parses a string logic expression and evaluates it for all `2^N` input combinations to produce a LUT string.

The parser uses a recursive-descent approach with an explicit stack, handling:
- `!` (NOT, prefix)
- `&` (AND)
- `^` (XOR)
- `|` (OR)
- `?` `:` (ternary)
- `(` `)` (grouping)
- `0`, `1` (constants)
- Named arguments matched against the `args` list

The internal representation uses constant integers (`EXPR_AND`, `EXPR_XOR`, `EXPR_OR`, `EXPR_TERN`, `EXPR_NOT`, `EXPR_ZERO`, `EXPR_ONE`) [icebox/icebox_hlc2asc.py:297]() as expression node type tags, with nested lists/tuples forming the expression tree. The `evaluate(expr, args)` function [icebox/icebox_hlc2asc.py:322-369]() recursively evaluates this tree for a given input assignment.

Sources: [icebox/icebox_hlc2asc.py:297-506]()

### `writeout()` Fixup Mechanism

After all tiles are parsed, `Main.writeout()` [icebox/icebox_hlc2asc.py:628-721]() applies three automatic fixups before writing the `.asc`:

1. **IE/REN bit fixup** — Iterates over `ic.ieren_db()`. For each IO block that was declared, sets the appropriate `IE_N` and `REN_N` bits in the corresponding ieren tile. On the `1k` device, all unused ieren entries have `IE` set by default (inverted polarity).

2. **RAMB power-up bit fixup** — For each RAMB tile, sets or clears the `RamConfig.PowerUp` bit based on the `power_up` flag of the `RAMBTile` object and the device type.

3. **Column buffer enablement** — For every buffer or routing in every tile that sources from `glb_netwk_N`, looks up the column buffer driving tile via `ic.colbuf_db()`, creates a tile object for it if not already present, and applies `ColBufCtrl` for the global net.

Sources: [icebox/icebox_hlc2asc.py:628-721]()

---

## Net Name Translation: End-to-End

**Diagram: Roundtrip Net Name Flow**

```mermaid
flowchart LR
  subgraph "ASC Domain"
    T1["tile (3,5): sp4_h_r_12"]
    T2["tile (7,5): sp4_h_l_0"]
  end
  subgraph "HLC Domain"
    G["span4_y5_g5_0\n(global, position-independent)"]
  end
  T1 -- "translate_netname(3,5,12,16,'sp4_h_r_12')" --> G
  T2 -- "translate_netname(7,5,12,16,'sp4_h_l_0')" --> G
  G -- "untranslate_netname(3,5,12,16,'span4_y5_g5_0')" --> T1
  G -- "untranslate_netname(7,5,12,16,'span4_y5_g5_0')" --> T2
```

The same global name `span4_y5_g5_0` is shared by all tile-local names that refer to the same physical span wire. All segments in a connected span group produce the same global name.

Sources: [icebox/icebox_asc2hlc.py:56-211](), [icebox/icebox_hlc2asc.py:30-279]()

---

## LUT ↔ Logic Expression: End-to-End

```mermaid
flowchart LR
  LUT["LUT string\ne.g. '00010000'"] -- "lut_to_logic_expression(['a','b','c'])" --> EX["'a & b & !c'"]
  EX -- "logic_expression_to_lut(['a','b','c'])" --> LUT
```

| Example LUT | Arguments | Resulting Expression |
|---|---|---|
| `0000000000000000` | any | `0` |
| `1111111111111111` | any | `1` |
| `1010101010101010` | `['a','b','c','d']` | `a` |
| `0001000000000000` | `['a','b','c','d']` | `a & b & !c & !d` (approx.) |
| `0110011001100110` | `['a','b','c','d']` | `a ^ b` |
| `0010111000101110` | `['a','b','c']` | `c ? a : (a & b)` (example) |

Sources: [icebox/icebox_asc2hlc.py:238-540](), [icebox/icebox_hlc2asc.py:297-506]()

---

## Test Scripts

Three test scripts in `icebox/` validate the conversion logic independently of any real hardware:

### `tc_logic_xpr.py`

[icebox/tc_logic_xpr.py:22-43]()

Exhaustively tests all 65536 possible 4-input LUT configurations. For each:
1. Calls `lut_to_logic_expression(lut, ('a', 'b', 'c', 'd'))`
2. Calls `logic_expression_to_lut(s, ('a', 'b', 'c', 'd'))` on the result
3. Asserts the LUT string is recovered exactly

This validates that the expression converter and its inverse are a perfect roundtrip for every possible logic function.

### `tc_xlat_netnames.py`

[icebox/tc_xlat_netnames.py:20-65]()

Tests **forward** translation (`translate_netname`) for the `384`, `1k`, and `8k` devices. For each device:
- Groups all span wire segments using `ic.group_segments()`
- Asserts that every segment in a connected group translates to the **same** global name
- Asserts there are **no duplicate** global names across different groups

### `tc_rxlat_netnames.py`

[icebox/tc_rxlat_netnames.py:21-55]()

Tests **backward** translation (`untranslate_netname`) for the `384`, `1k`, and `8k` devices. For each span wire group:
1. Translates the first segment forward to get the global name
2. For every segment `(x, y, net)` in the group, calls `untranslate_netname(x, y, fw, fh, global_name)`
3. Asserts the result equals the original tile-local `net`

**Diagram: Test Coverage Map**

```mermaid
flowchart TD
  TC1["tc_logic_xpr.py"] --> FWD["lut_to_logic_expression\n(asc2hlc)"]
  TC1 --> BWD["logic_expression_to_lut\n(hlc2asc)"]
  TC2["tc_xlat_netnames.py"] --> TN["translate_netname\n(asc2hlc)"]
  TC3["tc_rxlat_netnames.py"] --> UTN["untranslate_netname\n(hlc2asc)"]
  TC3 --> TN
```

Sources: [icebox/tc_logic_xpr.py:1-44](), [icebox/tc_xlat_netnames.py:1-81](), [icebox/tc_rxlat_netnames.py:1-71]()

---

