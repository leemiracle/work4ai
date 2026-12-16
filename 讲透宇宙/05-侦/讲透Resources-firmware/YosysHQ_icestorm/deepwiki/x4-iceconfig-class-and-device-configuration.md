<!-- source: DeepWiki mcp.deepwiki.com · repo YosysHQ/icestorm · extra page iceconfig Class and Device Configuration · fetched 2026-11-16 -->

# iceconfig Class and Device Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [icebox/icebox.py](icebox/icebox.py)
- [icebox/icebox_chipdb.py](icebox/icebox_chipdb.py)
- [icebox/iceboxdb.py](icebox/iceboxdb.py)
- [icefuzz/cached_dsp3_5k.txt](icefuzz/cached_dsp3_5k.txt)
- [icefuzz/database.py](icefuzz/database.py)
- [icefuzz/export.py](icefuzz/export.py)

</details>



## Purpose and Scope

This page documents the `iceconfig` class defined in [icebox/icebox.py:47-776](), which is the central Python object representing an in-memory iCE40 device configuration. It holds all tile data, provides device-aware database lookups, and implements the routing net-following logic used by every `icebox_*` tool.

This page covers instance state, `setup_empty_*` initialization methods, tile data dictionaries, tile-type and database dispatch, per-device peripheral databases (`pinloc_db`, `gbufin_db`, `iolatch_db`, `extra_bits_db`), the `follow_net` routing traversal, and DSP/IPCON net and config databases.

For the binary/ASCII bitstream formats that `iceconfig` reads and writes, see [Bitstream Format](#3). For the `icebox_*` utility scripts that consume `iceconfig`, see [Analysis and Inspection Utilities](#2.2.2). For how the underlying database strings in `iceboxdb.py` are generated, see [Chip Database Generation](#2.2.4).

---

## Class Overview

`iceconfig` holds the complete runtime state of a single iCE40 device's configuration memory. Every higher-level icebox tool creates one instance and either populates it from an `.asc` file or initializes it as empty.

**Figure: iceconfig instance data model**

```mermaid
classDiagram
    class iceconfig {
        +str device
        +int max_x
        +int max_y
        +bool warmboot
        +dict logic_tiles
        +dict io_tiles
        +dict ramb_tiles
        +dict ramt_tiles
        +list dsp_tiles
        +dict ipcon_tiles
        +dict ram_data
        +set extra_bits
        +dict symbols
        +clear()
        +setup_empty_384()
        +setup_empty_1k()
        +setup_empty_lm4k()
        +setup_empty_u4k()
        +setup_empty_5k()
        +setup_empty_8k()
        +tile(x,y)
        +tile_db(x,y)
        +tile_type(x,y)
        +tile_pos(x,y)
        +follow_net(netspec)
        +pinloc_db(package)
        +gbufin_db()
        +iolatch_db()
        +extra_bits_db()
        +colbuf_db()
        +get_dsp_nets_db(x,y)
        +get_dsp_config_db(x,y)
    }
```

Sources: [icebox/icebox.py:47-65]()

---

## `clear()` and Instance State

`clear()` [icebox/icebox.py:51-65]() resets all instance attributes to empty defaults. It is called by `__init__` and by every `setup_empty_*` method before repopulating.

| Attribute | Type | Contents |
|---|---|---|
| `device` | `str` | Device string: `"384"`, `"1k"`, `"lm4k"`, `"u4k"`, `"5k"`, `"8k"` |
| `max_x`, `max_y` | `int` | Grid boundary (inclusive) |
| `warmboot` | `bool` | Warmboot enable flag |
| `logic_tiles` | `dict` | `(x,y)` → list of 16 bit-strings, each 54 chars wide |
| `io_tiles` | `dict` | `(x,y)` → list of 16 bit-strings, each 18 chars wide |
| `ramb_tiles` | `dict` | `(x,y)` → list of 16 bit-strings, each 42 chars wide |
| `ramt_tiles` | `dict` | `(x,y)` → list of 16 bit-strings, each 42 chars wide |
| `dsp_tiles` | `list[dict]` | 4-element list; each element is `(x,y)` → list of 16 × 54-char strings |
| `ipcon_tiles` | `dict` | `(x,y)` → list of 16 × 54-char strings |
| `ram_data` | `dict` | `(x,y)` → list of BRAM initialization data strings |
| `extra_bits` | `set` | Set of `(bank, addr_x, addr_y)` tuples for non-tile config bits |
| `symbols` | `dict` | Optional debug symbol information |

Each bit-string row is stored as a fixed-width string of `'0'` and `'1'` characters, indexed as `tile[row][col]`.

---

## Device Initialization: `setup_empty_*` Methods

Each method calls `clear()`, sets `device`, `max_x`, `max_y`, and populates the tile dicts with all-zero bit strings.

**Figure: Device grid layouts**

```mermaid
graph TD
    subgraph "setup_empty_384"
        d384["device=384\nmax_x=7 max_y=9\nLogic: x in 1..6 y in 1..8\nIO: perimeter"]
    end
    subgraph "setup_empty_1k"
        d1k["device=1k\nmax_x=13 max_y=17\nLogic: interior, skip x=3,10\nRAMB/RAMT: x=3,10\nIO: perimeter"]
    end
    subgraph "setup_empty_lm4k"
        dlm4k["device=lm4k\nmax_x=25 max_y=21\nLogic: interior, skip x=6,19\nRAMB/RAMT: x=6,19\nIO: perimeter"]
    end
    subgraph "setup_empty_8k"
        d8k["device=8k\nmax_x=33 max_y=33\nLogic: interior, skip x=8,25\nRAMB/RAMT: x=8,25\nIO: perimeter"]
    end
    subgraph "setup_empty_5k"
        d5k["device=5k\nmax_x=25 max_y=31\nLogic: interior, skip x=6,19\nRAMB/RAMT: x=6,19\nIO: top and bottom\nDSP/IPCON: left and right edges"]
    end
    subgraph "setup_empty_u4k"
        du4k["device=u4k\nmax_x=25 max_y=21\nLogic: interior, skip x=6,19\nRAMB/RAMT: x=6,19\nIO: top and bottom\nDSP/IPCON: left and right edges"]
    end
```

Sources: [icebox/icebox.py:67-219]()

### RAM Column Positions

| Device | RAMB/RAMT X columns |
|---|---|
| 1k | 3, 10 |
| lm4k | 6, 19 |
| u4k | 6, 19 |
| 5k | 6, 19 |
| 8k | 8, 25 |
| 384 | none |

RAM tiles are split by row parity: odd `y` → `ramb_tiles`, even `y` → `ramt_tiles`.

### DSP/IPCON Placement (UltraPlus: 5k and u4k)

On `5k` and `u4k`, the left (`x=0`) and right (`x=max_x`) columns are occupied by DSP and IPCON tiles instead of IO. DSP tiles occupy four consecutive rows; IPCON tiles fill the remaining rows.

**Figure: UltraPlus left/right column tile assignment (5k)**

```mermaid
graph TD
    subgraph "x=0 or x=25 column (5k)"
        Y5["y=5"] --> DSP0_A["dsp_tiles[0]"]
        Y6["y=6"] --> DSP1_A["dsp_tiles[1]"]
        Y7["y=7"] --> DSP2_A["dsp_tiles[2]"]
        Y8["y=8"] --> DSP3_A["dsp_tiles[3]"]
        Y10["y=10"] --> DSP0_B["dsp_tiles[0]"]
        Y11["y=11"] --> DSP1_B["dsp_tiles[1]"]
        Y12["y=12"] --> DSP2_B["dsp_tiles[2]"]
        Y13["y=13"] --> DSP3_B["dsp_tiles[3]"]
        YX["other y"] --> IPCON["ipcon_tiles"]
    end
```

Sources: [icebox/icebox.py:166-196]()

---

## Tile Access and Type Dispatch

### `tile(x, y)`

[icebox/icebox.py:227-235]() returns the raw tile data (list of bit-strings) by probing all tile dicts in order: `io_tiles` → `logic_tiles` → `ramb_tiles` → `ramt_tiles` → `dsp_tiles[0..3]` → `ipcon_tiles`. Returns `None` if the coordinate has no tile.

### `tile_type(x, y)`

[icebox/icebox.py:457-471]() returns a string type label based on position and tile membership:

| Condition | Return value |
|---|---|
| Edge tile on non-Ultra device, or y==0 or y==max_y | `"IO"` |
| `(x,y) in ramb_tiles` | `"RAMB"` |
| `(x,y) in ramt_tiles` | `"RAMT"` |
| `(x,y) in logic_tiles` | `"LOGIC"` |
| Ultra device, side column, dsp_tiles[i] | `"DSP0"` .. `"DSP3"` |
| Ultra device, side column, other | `"IPCON"` |

### `tile_pos(x, y)`

[icebox/icebox.py:473-479]() returns a single-character position code used for net-following logic:

| Code | Meaning |
|---|---|
| `"l"` | Left edge (x=0) |
| `"r"` | Right edge (x=max_x) |
| `"b"` | Bottom edge (y=0) |
| `"t"` | Top edge (y=max_y) |
| `"x"` | Interior |
| `None` | Corner (x and y both at boundary) |

### `tile_db(x, y)`

[icebox/icebox.py:421-455]() returns the correct module-level database object for the tile at `(x,y)`. The database objects are parsed from `iceboxdb.py` at module load time.

**Figure: tile_db dispatch to iceboxdb.py database objects**

```mermaid
flowchart TD
    TDB["tile_db(x, y)"]
    TDB --> Q1{"device in\n384,1k,lm4k,8k\nand x==0?"}
    Q1 -->|yes| IOL["iotile_l_db"]
    Q1 -->|no| Q2{"x==max_x\nand not ultra?"}
    Q2 -->|yes| IOR["iotile_r_db"]
    Q2 -->|no| Q3{"y==0?"}
    Q3 -->|"yes, 5k/u4k"| IOB5["iotile_b_5k_db"]
    Q3 -->|"yes, other"| IOB["iotile_b_db"]
    Q3 -->|no| Q4{"y==max_y?"}
    Q4 -->|"yes, 5k/u4k"| IOT5["iotile_t_5k_db"]
    Q4 -->|"yes, other"| IOT["iotile_t_db"]
    Q4 -->|no| Q5{"device?"}
    Q5 -->|"1k, logic"| LDB1["logictile_db"]
    Q5 -->|"1k, ramb"| RB1["rambtile_db"]
    Q5 -->|"1k, ramt"| RT1["ramttile_db"]
    Q5 -->|"5k/u4k, logic"| LDB5["logictile_5k_db"]
    Q5 -->|"5k/u4k, ramb"| RB8["rambtile_8k_db"]
    Q5 -->|"5k/u4k, ramt"| RT8["ramttile_8k_db"]
    Q5 -->|"5k/u4k, ipcon"| IPCON["ipcon_5k_db"]
    Q5 -->|"5k/u4k, dsp[0..3]"| DSP["dsp0..3_5k_db"]
    Q5 -->|"8k/lm4k, logic"| LDB8["logictile_8k_db"]
    Q5 -->|"8k/lm4k, ramb"| RBK["rambtile_8k_db"]
    Q5 -->|"8k/lm4k, ramt"| RTK["ramttile_8k_db"]
    Q5 -->|"384, logic"| LDB384["logictile_384_db"]
```

Sources: [icebox/icebox.py:421-455]()

These module-level database variables (e.g. `logictile_db`, `rambtile_db`) are populated at import time by parsing the multi-line string literals embedded in `iceboxdb.py`. Each entry in a database list is a tuple of the form `(bits_list, entry_type, ...)`.

---

## Peripheral Device Databases

These methods return slices of module-level dictionaries, keyed by device string. All underlying data originates from `iceboxdb.py`.

### `pinloc_db(package=None)`

[icebox/icebox.py:237-247]() returns pin location data. Each entry is a tuple `(pin_name, tile_x, tile_y, pio_num)`.

- With no argument, returns the default package for the device.
- With `package="tq144"`, looks up `pinloc_db["1k-tq144"]`.

Default package per device:

| Device | Default package key |
|---|---|
| 384 | `384-qn32` |
| 1k | `1k-tq144` |
| lm4k | `lm4k-cm49` |
| u4k | `u4k-sg48` |
| 5k | `5k-sg48` |
| 8k | `8k-ct256` |

### `gbufin_db()`

[icebox/icebox.py:249-250]() returns `gbufin_db[self.device]` — a list of `(tile_x, tile_y, glb_num)` tuples mapping IO tiles to the global network they can drive via `fabout`.

### `iolatch_db()`

[icebox/icebox.py:252-253]() returns `iolatch_db[self.device]` — a list of `(tile_x, tile_y)` tuples identifying which IO tiles drive the latch signal for their bank via `fabout`.

### `extra_bits_db()`

[icebox/icebox.py:258-259]() returns `extra_bits_db[self.device]` — a dict mapping `(bank, addr_x, addr_y)` tuples to `(function_name,)` tuples for configuration bits that don't belong to any tile.

### `lookup_extra_bit(bit)`

[icebox/icebox.py:221-225]() looks up a specific extra bit tuple in `extra_bits_db`, returning `("UNKNOWN_FUNCTION",)` if not found.

### `ieren_db()`

[icebox/icebox.py:261-262]() returns `ieren_db[self.device]` — a list of `(pio_tx, pio_ty, pio_num, ieren_tx, ieren_ty, ieren_num)` tuples associating IO blocks with their IeRen (input enable / receive enable) blocks.

### `pll_list()`

[icebox/icebox.py:264-277]() returns the list of PLL identifier strings for the device:

| Device | PLL list |
|---|---|
| 1k | `["1k"]` |
| lm4k | `["lm4k"]` |
| u4k | `["u4k"]` |
| 5k | `["5k"]` |
| 8k | `["8k_0", "8k_1"]` |
| 384 | `[]` |

### `colbuf_db()`

[icebox/icebox.py:284-362]() returns a list of `(src_x, src_y, dst_x, dst_y)` tuples describing which tile's `ColBufCtrl` bits distribute the global clock network vertically. Each destination tile `(dst_x, dst_y)` has exactly one source `(src_x, src_y)`. The source `y` values are device-specific:

| Device | Source y bands |
|---|---|
| 1k | y≤4→4, 5-8→5, 9-12→12, 13+→13 |
| lm4k/u4k | y≤4→4, 5-10→5, 11-16→16, 17+→17 |
| 8k | y≤8→8, 9-16→9, 17-24→24, 25+→25 |
| 5k | y≤4→4, 5-10→5, 11-14→14, 15-20→15, 21-26→26, 27+→27 |
| 384 | y≤2→2, 3-4→3, 5-6→6, 7+→7 |

### `is_ultra()`

[icebox/icebox.py:281-282]() returns `True` for `device in ["5k", "u4k"]`. Used throughout the class to branch between Ultra/UltraPlus behavior (side-column DSP/IPCON instead of IO) and the behavior of all other devices.

---

## Net Following: `follow_net(netspec)`

`follow_net` [icebox/icebox.py:688-776]() is the core routing traversal function. Given a net specifier `(x, y, netname)`, it returns the set of all net specifiers directly connected to it.

**Figure: follow_net resolution steps**

```mermaid
flowchart TD
    FN["follow_net(x, y, netname)"]
    FN --> FUNC["rlookup_funcnet(x,y,netname)\nfunction output nets"]
    FN --> CARRY["carry_in / lutff_7/cout\nvertical carry chain"]
    FN --> GLB["glb_netwk_*\nbroadcast to all tiles"]
    FN --> SP4R["sp4_r_v_b_N\nright-shift sp4 vertical"]
    FN --> SP4V["sp4_v_[bt]_N\nleft-shift sp4 vertical"]
    FN --> LOGOP["logic_op / neigh_op\nlookup_funcnet for cell output"]
    FN --> DIR["tile_follow_net for\nl, r, t, b directions"]
    DIR --> CORNER["ultraplus_follow_corner\nfor Ultra corner routing"]
    DIR --> NONULTRA["span4 vert/horz\ncorner bending for non-Ultra"]
    FN --> RES["neighbours set"]
```

Sources: [icebox/icebox.py:688-776]()

### Carry Chain

The carry chain runs vertically within a column. `follow_net` adds:
- `(x, y-1, "lutff_7/cout")` when `netname == "carry_in"` and `y > 1`
- `(x, y+1, "carry_in")` when `netname == "lutff_7/cout"` and `y+1 < max_y`

### Global Networks

When `netname` starts with `"glb_netwk_"`, the net is added to every valid tile position on the entire device.

### Span-4 Routing

Two complementary moves handle `sp4` vertical shift registers:
- `sp4_r_v_b_N` at `(x, y)` connects to `sp4_v_b_N` at `(x+1, y)`.
- `sp4_v_[bt]_N` at `(x, y)` connects to `sp4_r_v_b_N` at `(x-1, y)`.

### `tile_follow_net(x, y, direction, netname)` and `tile_has_net(x, y, netname)`

`tile_follow_net` [icebox/icebox.py:518-529]() maps a net at a boundary position to its continuation in the specified direction, using the `pos_follow_net` module-level function.

`tile_has_net` [icebox/icebox.py:486-516]() is `@functools.lru_cache` decorated and checks whether a named net exists at a given tile position. It dispatches to `pos_has_net` for normal nets, and has explicit handling for `logic_op_*` nets which only exist at specific edge positions.

### UltraPlus Corner Routing

`ultraplus_follow_corner` [icebox/icebox.py:624-655]() and `ultraplus_trace_corner_idx` [icebox/icebox.py:658-670]() handle the special routing that exists at the corners `"bl"`, `"br"`, `"tl"`, `"tr"` of Ultra devices, where `span4_horz/vert` nets bend around the corner to connect horizontal and vertical segments.

---

## Function Net Lookup: `follow_funcnet` and `lookup_funcnet`

`follow_funcnet(x, y, func)` [icebox/icebox.py:531-548]() returns all tiles that could receive the output of logic function `func` (0–7) from tile `(x, y)`. It generates eight directional neighbours using names like `neigh_op_bot_N` for interior tiles and `logic_op_bot_N` for edge tiles.

`lookup_funcnet(nx, ny, x, y, func)` [icebox/icebox.py:550-586]() resolves a functional net reference to its canonical source:

| Source tile type | Canonical net |
|---|---|
| logic tile | `"lutff_N/out"` |
| dsp tile | `"mult/O_N"` |
| ramb tile (1k) | `"ram/RDATA_N"` |
| ramb tile (8k/5k/lm4k) | `"ram/RDATA_(15-N)"` |
| IO tile (from interior) | `"io_0/D_IN_0"`, `"io_0/D_IN_1"`, etc. |

`rlookup_funcnet(x, y, netname)` [icebox/icebox.py:588-622]() is the reverse: given a canonical output net name, it returns the set of functional-op net names that correspond to it.

---

## DSP Net and Config Databases

These methods apply only to UltraPlus (`5k` and `u4k`) devices and require `(x, y)` to be in `dsp_tiles[0]`.

### `get_dsp_nets_db(x, y)`

[icebox/icebox.py:365-403]() returns a dict from DSP port name to `(tile_x, tile_y, netname)`. The DSP macro spans 4 tile rows starting at `y`. Ports are distributed across those rows:

| Port group | Tile row offset | Net pattern |
|---|---|---|
| CLK | y+2 | `lutff_global/clk` |
| CE | y+2 | `lutff_global/cen` |
| IRSTTOP | y+1 | `lutff_global/s_r` |
| IRSTBOT | y+0 | `lutff_global/s_r` |
| ORSTTOP | y+3 | `lutff_global/s_r` |
| ORSTBOT | y+2 | `lutff_global/s_r` |
| A[0..7] | y+2 | `lutff_N/in_3` |
| A[8..15] | y+2 | `lutff_N/in_1` |
| B[0..7] | y+1 | `lutff_N/in_3` |
| B[8..15] | y+1 | `lutff_N/in_1` |
| C[0..7] | y+3 | `lutff_N/in_3` |
| C[8..15] | y+3 | `lutff_N/in_1` |
| D[0..7] | y+0 | `lutff_N/in_3` |
| D[8..15] | y+0 | `lutff_N/in_1` |
| O[0..31] | y+(i//8) | `mult/O_N` |
| CO | y+4 | `slf_op_0` |
| CI | y+0 | `lutff_4/in_0` |

Sources: [icebox/icebox.py:365-403]()

### `get_dsp_config_db(x, y)`

[icebox/icebox.py:406-419]() returns a dict from configuration key string to `(tile_x, tile_y, bit_string)`. It merges a `"default"` entry from the module-level `dsp_config_db` with any device+position-specific override entry keyed as `"device_x_y"`. Offsets are added to the supplied `x`, `y` coordinates.

---

## Net Segment Grouping

`group_segments(all_from_tiles, extra_connections, extra_segments, connect_gb)` [icebox/icebox.py:798-]() performs union-find over all net segments to produce equivalence classes of electrically connected nets. It is called by `all_group_segments()` which caches the result, and is used by `icebox_chipdb.py` to assign integer net indices.

`get_net_number(segment)` [icebox/icebox.py:778-785]() returns the integer net index for a given `(x, y, netname)` segment, lazily building a reverse map from `all_group_segments()` on first call.

---

## Relationship to iceboxdb.py

All tile database objects (`logictile_db`, `rambtile_db`, etc.) and all peripheral databases (`pinloc_db`, `gbufin_db`, etc.) are module-level variables in `icebox.py`, populated by parsing the string literals embedded in `iceboxdb.py`.

**Figure: Data flow from iceboxdb.py into iceconfig methods**

```mermaid
flowchart LR
    ICEBOXDB["iceboxdb.py\n(embedded string literals)"]
    ICEBOXDB --> |"parsed at import"| MODVARS["icebox.py module-level vars\nlogictile_db, rambtile_db,\npinloc_db, gbufin_db,\niolatch_db, extra_bits_db,\ndsp_config_db, ..."]
    MODVARS --> |"tile_db(x,y)"| TILEDB["per-tile config\nentry lists"]
    MODVARS --> |"pinloc_db()"| PINLOC["pin location tuples"]
    MODVARS --> |"gbufin_db()"| GBUF["global buffer\ninput tuples"]
    MODVARS --> |"extra_bits_db()"| EBITS["extra config bit\nmappings"]
    MODVARS --> |"get_dsp_config_db()"| DSPCFG["DSP config\nbit locations"]
    ICECFG["iceconfig instance\nself.device, self.max_x, ..."]
    TILEDB --> ICECFG
    PINLOC --> ICECFG
    GBUF --> ICECFG
    EBITS --> ICECFG
    DSPCFG --> ICECFG
```

Sources: [icebox/icebox.py:18](), [icebox/iceboxdb.py:1-19](), [icefuzz/export.py:1-19]()

The `icefuzz/export.py` script writes `iceboxdb.py` by reading the `database_*.txt` files produced by `icefuzz/database.py`. The string variable names in `iceboxdb.py` (e.g. `database_io_txt`, `database_logic_txt`) correspond directly to the database objects loaded into `icebox.py` at import time.

---

