<!-- source: DeepWiki mcp.deepwiki.com · repo YosysHQ/icestorm · extra page Chip Database Generation · fetched 2026-11-16 -->

# Chip Database Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [icebox/Makefile](icebox/Makefile)
- [icebox/icebox.py](icebox/icebox.py)
- [icebox/icebox_chipdb.py](icebox/icebox_chipdb.py)
- [icebox/iceboxdb.py](icebox/iceboxdb.py)
- [icefuzz/cached_dsp3_5k.txt](icefuzz/cached_dsp3_5k.txt)
- [icefuzz/database.py](icefuzz/database.py)
- [icefuzz/export.py](icefuzz/export.py)
- [icepack/Makefile](icepack/Makefile)
- [iceprog/Makefile](iceprog/Makefile)

</details>



## Purpose and Scope

This page documents `icebox_chipdb.py`, the script that generates the `chipdb-*.txt` files consumed by place-and-route tools such as `nextpnr-ice40`. These files encode the complete structural description of a given iCE40 device: tile topology, routing net connectivity, configuration bit locations, and special cell declarations. The generator draws exclusively from the `icebox.py` and `iceboxdb.py` libraries — no binary bitstreams are read at generation time.

For background on the `iceconfig` class and the databases it exposes, see [2.2.1](#2.2.1). For how `iceboxdb.py` was originally produced from fuzzing, see [4.3](#4.3). For how `icetime` reads and uses the resulting `chipdb-*.txt` files, see [2.3](#2.3).

---

## Build System Integration

The `icebox/Makefile` defines one Make target per supported device. Each target invokes `icebox_chipdb.py` with a device-select flag, captures output to a `.new` file, and atomically renames it.

[icebox/Makefile:9-33]()

| Make Target | Flag | Output File |
|---|---|---|
| `chipdb-1k.txt` | *(default)* | `chipdb-1k.txt` |
| `chipdb-384.txt` | `-3` | `chipdb-384.txt` |
| `chipdb-5k.txt` | `-5` | `chipdb-5k.txt` |
| `chipdb-lm4k.txt` | `-4` | `chipdb-lm4k.txt` |
| `chipdb-u4k.txt` | `-u` | `chipdb-u4k.txt` |
| `chipdb-8k.txt` | `-8` | `chipdb-8k.txt` |

All six targets depend on `icebox.py`, `iceboxdb.py`, and `icebox_chipdb.py`. Any change to those files triggers regeneration of all chipdb files.

The chipdb files are installed to `$(PREFIX)/share/$(PROGRAM_PREFIX)icebox/` by the `install` target.

[icebox/Makefile:44-56]()

Sources: `icebox/Makefile`

---

## Command-Line Usage

```
icebox_chipdb.py [options]

  -3    create chipdb for 384 device
  -5    create chipdb for 5k device
  -8    create chipdb for 8k device
  -4    create chipdb for lm4k device
  -u    create chipdb for u4k device
  (none) create chipdb for 1k device (default)
```

[icebox/icebox_chipdb.py:27-46]()

The script unconditionally writes to `stdout`. The Makefile redirects this output to the destination file.

At most one device flag should be set at a time. The flags map directly to `iceconfig.setup_empty_*` calls:

[icebox/icebox_chipdb.py:67-79]()

---

## Data Flow

**Data flow from sources to chipdb output:**

```mermaid
graph TD
    iceboxdb["iceboxdb.py\n(raw tile config strings)"]
    icebox["icebox.py\niceconfig class"]
    chipdb_script["icebox_chipdb.py"]
    output["chipdb-*.txt"]

    iceboxdb --> icebox
    icebox --> chipdb_script
    chipdb_script --> output
```

The `icebox_chipdb.py` script creates a single `iceconfig` instance, calls `setup_empty_<device>()`, and then queries the instance for every category of data:

| Data Category | `iceconfig` Method / Attribute |
|---|---|
| Tile grid dimensions | `ic.max_x`, `ic.max_y` |
| Tile dictionaries | `ic.io_tiles`, `ic.logic_tiles`, `ic.ramb_tiles`, `ic.ramt_tiles`, `ic.dsp_tiles[0..3]`, `ic.ipcon_tiles` |
| Per-tile config DB | `ic.tile_db(x, y)` |
| Package pin locations | `icebox.pinloc_db` |
| Global buffer inputs | `ic.gbufin_db()` |
| Pad-in to PIO mapping | `ic.padin_pio_db()` |
| IO latch tiles | `ic.iolatch_db()` |
| IeRen block mapping | `ic.ieren_db()` |
| Column buffer layout | `ic.colbuf_db()` |
| Extra bits | `ic.extra_bits_db()` |
| Warmboot cell info | `icebox.warmbootinfo_db` |
| PLL cell info | `icebox.pllinfo_db`, `icebox.noplls_db` |
| DSP net mapping | `ic.get_dsp_nets_db(x, y)` |
| DSP config bits | `ic.get_dsp_config_db(x, y)` |
| Hard IP extra cells | `icebox.extra_cells_db` |
| SPRAM cells | `icebox.spram_db` |
| Routing net groups | `ic.group_segments(all_tiles, connect_gb=False)` |

Sources: `icebox/icebox_chipdb.py`, `icebox/icebox.py`

---

## Output File Format

The chipdb file is a plain-text file with directives introduced by lines beginning with `.`. The file header contains a quick reference of all section types as a comment block.

[icebox/icebox_chipdb.py:90-204]()

**Structure of a chipdb file:**

```mermaid
graph TD
    A[".device declaration"] --> B[".pins sections (per package)"]
    B --> C[".gbufin"]
    C --> D[".gbufpin"]
    D --> E[".iolatch"]
    E --> F[".ieren"]
    F --> G[".colbuf"]
    G --> H["Tile location declarations\n(.io_tile .logic_tile .ramb_tile\n.ramt_tile .dsp0-3_tile .ipcon_tile)"]
    H --> I["Tile bit declarations\n(.*_tile_bits)"]
    I --> J[".extra_cell declarations\n(WARMBOOT, PLL, MAC16, SPRAM, SB_I2C, ...)"]
    J --> K[".extra_bits"]
    K --> L[".net declarations"]
    L --> M[".buffer and .routing declarations"]
```

### Section Reference

| Section | Syntax | Description |
|---|---|---|
| `.device` | `.device DEVICE WIDTH HEIGHT NUM_NETS` | Device type and grid dimensions, net count |
| `.pins` | `.pins PACKAGE` followed by `PIN_NUM TILE_X TILE_Y PIO_NUM` per line | Package pin to IO tile and block |
| `.gbufin` | `TILE_X TILE_Y GLB_NUM` per line | IO tile that drives a global network via `fabout` |
| `.gbufpin` | `TILE_X TILE_Y PIO_NUM GLB_NUM` per line | IO tile that drives a global network via pad |
| `.iolatch` | `TILE_X TILE_Y` per line | IO tiles driving the bank latch via `fabout` |
| `.ieren` | `PIO_TILE_X PIO_TILE_Y PIO_NUM IEREN_TILE_X IEREN_TILE_Y IEREN_NUM` | IO block to IeRen block association |
| `.colbuf` | `SRC_X SRC_Y DST_X DST_Y` per line | Column buffer source/destination positions |
| `.*_tile X Y` | `.io_tile`, `.logic_tile`, etc. | Declares existence of a tile at coordinates |
| `.*_tile_bits COLS ROWS` | Followed by `FUNCTION CONFIG_BIT_NAMES...` per line | Non-routing configuration bits for tile type |
| `.extra_cell X Y <type>` | Followed by `KEY VALUE...` per line | Special cells: `WARMBOOT`, `PLL`, `MAC16`, `SPRAM`, `SB_I2C`, `SB_SPI`, `SB_RGBA_DRV`, etc. |
| `.extra_bits` | `FUNCTION BANK_NUM ADDR_X ADDR_Y` per line | Non-routing global configuration bits |
| `.net N` | Followed by `X Y name` per line | A routing net and all its tile-local names |
| `.buffer X Y DST_NET BITS` | Followed by `BIT_PATTERN SRC_NET` per line | A buffered mux in the specified tile |
| `.routing X Y DST_NET BITS` | Followed by `BIT_PATTERN SRC_NET` per line | A pass-gate routing switch in the specified tile |

Sources: `icebox/icebox_chipdb.py:90-204`

---

## Net Group Computation

The net index (`NUM_NETS` in the `.device` line, and all `.net N` sections) is derived by computing routing connectivity groups across the entire device.

[icebox/icebox_chipdb.py:206-208]()

The call is:

```python
all_group_segments = ic.group_segments(all_tiles, connect_gb=False)
```

`group_segments` is defined on the `iceconfig` class in `icebox.py`. It traces all routing and buffer connections declared in tile databases, unions connected segments into groups (using a seed-and-flood algorithm), and returns a set of frozensets. Each frozenset is one logical net containing all `(x, y, netname)` segments that are physically connected.

[icebox/icebox.py:798-895]()

The `connect_gb=False` argument means global network connections are not merged across tiles during this phase — global nets still appear as individual segments per tile in the `.net` sections, rather than being collapsed into one super-net.

**Net group computation and output:**

```mermaid
flowchart LR
    all_tiles["all_tiles\n(set of (x,y))"]
    group_segments["iceconfig.group_segments\nall_tiles, connect_gb=False"]
    all_group_segments["all_group_segments\nset of frozensets of (x,y,netname)"]
    seg_to_net["seg_to_net\ndict: (x,y,netname) -> int"]
    net_to_segs["net_to_segs\nlist: int -> frozenset"]
    dot_net[".net N sections"]
    dot_buf[".buffer / .routing sections"]

    all_tiles --> group_segments
    group_segments --> all_group_segments
    all_group_segments --> seg_to_net
    all_group_segments --> net_to_segs
    net_to_segs --> dot_net
    seg_to_net --> dot_buf
```

Each segment group is assigned an index by its position in `net_to_segs`. The `seg_to_net` dict is used when emitting `.buffer` and `.routing` sections to look up the integer net index for any named segment.

[icebox/icebox_chipdb.py:365-397]()

Sources: `icebox/icebox_chipdb.py:206-373`, `icebox/icebox.py:798-895`

---

## Tile Non-Routing Bits

The function `print_tile_nonrouting_bits` [icebox/icebox_chipdb.py:271-291]() emits a `.*_tile_bits` section for a given tile type. It:

1. Picks a representative tile of that type.
2. Determines its CRAM dimensions (`len(tile[0])` columns, `len(tile)` rows).
3. Iterates `ic.tile_db(x, y)` for all entries that are not `routing` or `buffer`.
4. Groups each remaining entry under a function key formed by joining its fields with `.` (e.g. `LC_0.LUT_INIT_0`, `IOB_0.PINTYPE_0`).
5. Outputs each function key followed by its config bit names.

[icebox/icebox_chipdb.py:271-302]()

This is called for `logic`, `io`, `ramb`, `ramt` tile types (always), and for `dsp0`–`dsp3` and `ipcon` tile types when the device is an Ultra/UltraPlus variant (i.e., `ic.is_ultra()` returns `True`).

---

## Extra Cell Sections

Three categories of extra cells are emitted after tile bit declarations:

**WARMBOOT:**  
Always one WARMBOOT cell. Its location depends on whether the device is Ultra (`ic.is_ultra()`): Ultra devices place it at `(max_x, 0)`, others at `(0, 0)`.

[icebox/icebox_chipdb.py:303-309]()

**PLL:**  
One `.extra_cell` per PLL, sourced from `icebox.pllinfo_db`. The `ic.pll_list()` method returns the PLL identifiers for the device (e.g., `["1k"]`, `["8k_0", "8k_1"]`). Packages where the PLL is not available are listed as `LOCKED <pkg>` lines.

[icebox/icebox_chipdb.py:311-323]()

**MAC16 (DSP):**  
One `.extra_cell X Y 0 MAC16` per DSP block (identified by entries in `ic.dsp_tiles[0]`). Net and config data come from `ic.get_dsp_nets_db(x, y)` and `ic.get_dsp_config_db(x, y)`.

[icebox/icebox_chipdb.py:325-335]()

**Hard IP and SPRAM (UltraPlus only):**  
Cells from `icebox.extra_cells_db[ic.device]` (covers `SB_I2C`, `SB_SPI`, `SB_LEDDA_IP`, `SB_HFOSC`, `SB_LFOSC`, `SB_RGBA_DRV`, `SB_FILTER_50NS`) and `icebox.spram_db[ic.device]` (covers `SB_SPRAM256KA`).

[icebox/icebox_chipdb.py:337-355]()

Sources: `icebox/icebox_chipdb.py:303-355`, `icebox/icebox.py:264-278`

---

## Buffer and Routing Section Generation

After all `.net` sections, the script iterates every tile and emits `.buffer` and `.routing` sections. For each tile, it:

1. Reads `ic.tile_db(idx[0], idx[1])` for all entries of type `buffer` or `routing`.
2. Filters for entries where both the source and destination net names are present in the tile (via `ic.tile_has_net`).
3. Groups entries by their canonical bit tuple (entry type + sorted bit names with `!`-prefixes stripped).
4. For each group, identifies the shared destination net index from `seg_to_net`.
5. For each entry in the group, computes a binary pattern string (which bits are active vs. inactive) and looks up the source net index.

[icebox/icebox_chipdb.py:375-397]()

The resulting output for a buffer looks like:

```
.buffer 5 4 312 B3[2],B4[2]
10 208
01 277
```

This declares a buffer in tile (5,4) driving net 312, controlled by bits `B3[2]` and `B4[2]`, where pattern `10` selects source net 208 and pattern `01` selects source net 277.

Sources: `icebox/icebox_chipdb.py:375-397`, `icebox/icebox.py:421-455`

---

