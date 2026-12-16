<!-- source: DeepWiki mcp.deepwiki.com · repo YosysHQ/icestorm · extra page Analysis and Inspection Utilities · fetched 2026-11-16 -->

# Analysis and Inspection Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [icebox/icebox.py](icebox/icebox.py)
- [icebox/icebox_chipdb.py](icebox/icebox_chipdb.py)
- [icebox/icebox_colbuf.py](icebox/icebox_colbuf.py)
- [icebox/icebox_diff.py](icebox/icebox_diff.py)
- [icebox/icebox_explain.py](icebox/icebox_explain.py)
- [icebox/icebox_html.py](icebox/icebox_html.py)
- [icebox/icebox_maps.py](icebox/icebox_maps.py)
- [icebox/icebox_stat.py](icebox/icebox_stat.py)
- [icebox/icebox_vlog.py](icebox/icebox_vlog.py)

</details>



This page documents the `icebox_*` Python utility scripts that analyze, inspect, and transform `.asc` bitstream files. All tools in this section depend on the `icebox` Python library (specifically the `iceconfig` class) and accept `.asc` files as primary input. They do not produce `.asc` output (except `icebox_colbuf.py` in fix mode).

For documentation of the underlying `iceconfig` class and its databases, see [2.2.1](#2.2.1). For conversion tools between `.asc` and the HLC format, see [2.2.3](#2.2.3). For the tool that generates the chip database files consumed by place-and-route, see [2.2.4](#2.2.4).

---

## Tool Overview

**Tool-to-file mapping:**

| Tool | File | Input | Output |
|---|---|---|---|
| `icebox_vlog` | `icebox/icebox_vlog.py` | `.asc` | Verilog netlist |
| `icebox_explain` | `icebox/icebox_explain.py` | `.asc` | Human-readable bit report |
| `icebox_diff` | `icebox/icebox_diff.py` | two `.asc` files | Diff report |
| `icebox_stat` | `icebox/icebox_stat.py` | `.asc` | Resource utilization counts |
| `icebox_html` | `icebox/icebox_html.py` | *(none — uses iceboxdb)* | HTML tile documentation |
| `icebox_maps` | `icebox/icebox_maps.py` | *(none — uses iceboxdb)* | Tile bit layout text maps |
| `icebox_colbuf` | `icebox/icebox_colbuf.py` | `.asc` | Check/fix report, optional `.asc` |

**Data flow through the analysis utilities:**

```mermaid
graph TD
    ASC[".asc bitstream"]
    IC["icebox.iceconfig\n(read_file)"]
    DB["iceboxdb\n(tile databases)"]

    ASC --> IC
    DB --> IC

    IC --> VLOG["icebox_vlog.py\n→ Verilog module"]
    IC --> EXPLAIN["icebox_explain.py\n→ bit report"]
    IC --> DIFF["icebox_diff.py\n→ diff report"]
    IC --> STAT["icebox_stat.py\n→ utilization counts"]
    IC --> COLBUF["icebox_colbuf.py\n→ colbuf check/fix"]
    DB --> HTML["icebox_html.py\n→ HTML docs"]
    DB --> MAPS["icebox_maps.py\n→ bitmap text maps"]
```

Sources: [icebox/icebox_vlog.py:1-30](), [icebox/icebox_explain.py:1-30](), [icebox/icebox_diff.py:1-40](), [icebox/icebox_stat.py:1-55](), [icebox/icebox_html.py:1-65](), [icebox/icebox_maps.py:1-50](), [icebox/icebox_colbuf.py:1-60]()

---

## icebox_vlog — Bitstream to Verilog Netlist

`icebox_vlog.py` reconstructs a Verilog structural netlist from a placed-and-routed `.asc` bitstream. The output is a `module` declaration containing instantiations of `SB_IO`, `SB_PLL40_*`, `SB_WARMBOOT`, and LUT/FF logic expressed as `always`/`assign` statements.

### Command-Line Flags

| Flag | Description |
|---|---|
| `-s` | Strip all comments from output |
| `-S` | Strip only interconnect wire comments |
| `-l` | Map IO tile ports to package pin numbers |
| `-L` | Look up `.sym` symbol names from `chipdb-*.txt` |
| `-n <name>` | Output module name (default: `chip`) |
| `-p <pcf>` | Read `set_io` port names from a PCF file |
| `-P <pcf>` | Like `-p`, with iCEcube2 name normalization heuristics |
| `-d <pkg>` | Specify package for pin lookup |
| `-c` | Collect multi-bit ports into buses |
| `-R` | Enable IeRen database checks on input buffers |
| `-D` | Enable exactly-one-driver consistency checks |

### Processing Pipeline

```mermaid
flowchart TD
    ASC["input .asc\n(ic.read_file)"]
    PLL["PLL detection\n(ic.pll_list, pllinfo_db)"]
    SEGS["segment grouping\n(ic.group_segments)"]
    IO["IO cell classification\n(iocells, iocells_in,\niocells_out, iocells_type)"]
    NETS["net naming\n(next_netname, seg_to_net,\nseg2net, nets)"]
    LUT["LUT/FF emission\n(luts_queue, special_5k_queue)"]
    OUT["Verilog module output\n(text_ports, text_wires,\ntext_func)"]

    ASC --> PLL
    ASC --> SEGS
    SEGS --> IO
    IO --> NETS
    NETS --> LUT
    PLL --> OUT
    NETS --> OUT
    LUT --> OUT
```

Sources: [icebox/icebox_vlog.py:139-370]()

### Key Globals and Functions

- `seg2net` (dict): maps a `(x, y, netname)` segment tuple to a wire name string.
- `nets` (dict): reverse map from wire name to the set of segments on that net.
- `luts_queue` (set): collects `(x, y, lut_idx)` tuples that need logic cell Verilog emitted.
- `special_5k_queue` (set): collects UltraPlus (5k/u4k) IpCon/DSP tile coordinates.
- `iocells_type` (dict): maps `(x, y, io_idx)` to a 6-character `PINTYPE` string.
- `iocells_negclk` (set): IO cells with `NegClk` configuration.
- `next_netname()`: allocates the next auto-generated wire name (`n1`, `n2`, …), skipping names already used as port names.
- `seg_to_net(seg, default)`: returns the wire name for a segment; auto-allocates if absent; if `default="-"`, allocates a new disconnected `open_N` wire.
- `is_interconn(netname)`: returns `True` for routing-only net prefixes (`sp4_`, `sp12_`, `span4_`, `span12_`, `logic_op_`, `neigh_op_`, `slf_op_`, `local_`).
- `get_pll_bit(pllinfo, name)` / `get_pll_bits(pllinfo, name, n)`: read PLL configuration bit values from the loaded tile data.

The PCF `-P` mode strips common iCEcube2 name suffixes (`_ibuf`, `_obuft`, `_obuf`, `_gb_io`, `_pad`) and lowercases port names before inserting them into `pcf_data` [icebox/icebox_vlog.py:95-119]().

Symbol lookup (`-L`) reads `chipdb-*.txt` to match net index numbers in the `.asc` `.sym` statements to wire names [icebox/icebox_vlog.py:387-414]().

---

## icebox_explain — Human-Readable Bit Report

`icebox_explain.py` reads an `.asc` file and, for each tile that has non-default configuration bits set, prints a human-readable translation using the tile database.

### Command-Line Flags

| Flag | Description |
|---|---|
| `-b` | Print the raw bit names (`B3[7]`) alongside each interpreted statement |
| `-m` | Print the raw tile bitmap rows alongside each tile |
| `-A` | Print all tiles, including those with only default bits |
| `-t 'X Y'` | Print only the tile at coordinates (X, Y) |

### Core Function: `print_tile`

[icebox/icebox_explain.py:73-156]()

`print_tile(stmt, ic, x, y, tile, db)` performs the following steps:

1. Builds `bits` (set of `"Br[c]"`) and `mapped_bits` from the tile's data rows.
2. Iterates `db` (the tile database) to find matching entries; skips `LC_` entries and checks net presence for routing/buffer entries.
3. Computes a `text_default_mask` to suppress output for tiles with only the default `IE_0`/`IE_1` (IO input enable) or `PowerUp` (RAM) bits set.
4. Builds `bitinfo` rows for the bitmap display. Bits in the LUT configuration range (columns 36–45) are shown as `*`/`-`. Bits that are `1` but have no database entry are shown as `?` and trigger a warning.
5. For each active logic cell (`used_lc`), calls `icebox.get_lutff_lut_bits()` and `icebox.get_lutff_seq_bits()` to emit an `LC_N <lut_bits> [CarryEnable] [DffEnable] [Set_NoReset] [AsyncSetReset]` line.
6. For each `.extra_bit`, calls `ic.lookup_extra_bit(bit)` to print the function name.

The function iterates over all tile dictionaries in order: `io_tiles`, `logic_tiles`, `ramb_tiles`, `ramt_tiles`, `dsp_tiles[0..3]`, `ipcon_tiles` [icebox/icebox_explain.py:158-181]().

---

## icebox_diff — Bitstream Comparison

`icebox_diff.py` takes exactly two `.asc` files and prints a unified-diff-style comparison of every tile that differs between them.

Usage:
```
icebox_diff bitmap1.asc bitmap2.asc
```

### Key Functions

- `format_bits(line_nr, this_line, other_line)` [icebox/icebox_diff.py:37-45](): returns a string of `Bn[m]` bit names for positions where the two lines differ, aligned in columns of width 8. Positions that are `1` in `this_line` but `0` in `other_line` are annotated; the other direction uses empty space.

- `explained_bits(db, tile)` [icebox/icebox_diff.py:47-68](): returns a set of `"<bits> function args"` strings for all non-routing, non-LC database entries whose bit pattern matches the given tile. This is used to show *what changed*, not just *which bits changed*.

- `diff_tiles(stmt, tiles1, tiles2)` [icebox/icebox_diff.py:70-101](): iterates over the union of keys from both tile dictionaries. Prints tiles present in only one file with full `+`/`-` prefix lines. For tiles present in both but different, prints changed rows with `format_bits` annotations, followed by the human-readable `explained_bits` diff.

The tool covers `io_tiles`, `logic_tiles`, `ramb_tiles`, and `ramt_tiles` [icebox/icebox_diff.py:103-107]().

### Output Format

```
  .logic_tile 5 8
- 000000000000000000000000000000000000100000000000000000
+   ...
- <B0[6]> LC_2.CarryEnable
+ <B1[5]> routing sp4_v_b_3,local_g0_5
```

---

## icebox_stat — Resource Utilization

`icebox_stat.py` scans a placed `.asc` file and counts the major resource types in use.

### Command-Line Flags

| Flag | Description |
|---|---|
| `-v` | Verbose mode: prints progress messages before each analysis phase |

### Counted Resources

| Resource | Detection Method |
|---|---|
| `DFFs` | `lutff_N/out` segment present AND `get_lutff_seq_bits()[1] == "1"` |
| `LUTs` | Any `lutff_N/in_*` segment present in a LOGIC tile |
| `CARRYs` | Any `lutff_N/cout` segment present in a LOGIC tile |
| `BRAMs` | Any `ram/*` segment in a RAMB or RAMT tile (counted per even-row pair) |
| `IOBs` | Any `io_N/D_IN_*` or `io_N/D_OUT_*` segment in an IO tile |
| `PLLs` | PLL with `PLLTYPE != "000"` (reads `pllinfo_db`, `iotile_l_db`) |
| `GLBs` | Any `glb_netwk_N` segment (counts distinct N values 0–7) |

[icebox/icebox_stat.py:57-139]()

The detection uses `ic.group_segments()` to traverse all active routing connections, then checks each segment's tile type and net name pattern [icebox/icebox_stat.py:68-107]().

---

## icebox_html — HTML Tile Documentation

`icebox_html.py` generates a set of static HTML pages documenting the tile types and their configuration bits for a given device. It operates directly on `iceboxdb` data (not on a specific `.asc` file). This tool is used to produce the human-browsable bitstream documentation for Project IceStorm.

### Command-Line Flags

| Flag | Description |
|---|---|
| `-x N` / `-y N` | Start with the tile at coordinate (N, N) |
| `-d <outdir>` | Write output files to this directory |
| `-8` | Target HX8K device |
| `-3` | Target LP384 device |

Default target is HX1K.

### Generated Files

- `index.html` — full-chip tile grid with clickable highlighted tiles
- `tile_X_Y.html` — per-tile detail page for each tile in `mktiles`

The `mktiles` set is hardcoded to include a representative sample of tiles covering all distinct neighbour-type combinations [icebox/icebox_html.py:66-138]().

### Page Structure for Each Tile (`print_tile`)

[icebox/icebox_html.py:199-600]()

```mermaid
flowchart TD
    PT["print_tile(tx, ty)"]
    BM["Configuration Bitmap\n(bitmap_cells grid,\ncolored by entry type)"]
    NC["Nets and Connectivity\n(ic.group_segments for tile,\ngrouped by net2cat)"]
    RC["Routing Configuration\n(connectivity matrix,\nbuffer/routing entries)"]
    NRC["Non-Routing Config\n(other_config_groups,\nIOB/LC/ColBufCtrl/etc)"]

    PT --> BM
    PT --> NC
    PT --> RC
    PT --> NRC
```

The `net2cat(netname)` function [icebox/icebox_html.py:342-371]() maps net name prefixes to display categories:

| Prefix | Category |
|---|---|
| `glb_netwk_`, `fabout` | Global Networks |
| `local_` | Local Tracks |
| `lutff_N/` | Logic Unit N |
| `neigh_op_`, `logic_op_` | Neighbourhood |
| `sp4_v_`, `span4_vert_` | Span-4 Vertical |
| `sp4_h_`, `span4_horz_` | Span-4 Horizontal |
| `sp12_v_`, `span12_vert_` | Span-12 Vertical |
| `sp12_h_`, `span12_horz_` | Span-12 Horizontal |

The bitmap legend uses colors for cell type:
- `#faa` (R) — routing switch
- `#afa` (B) — buffer
- `#aaf` — non-routing config bit (further subdivided by type letter: `O` ColBufCtrl, `L` LC, `N` NegClk, `C` CarryInSet, `I` IOB, `T` IoCtrl, `G` Icegate, `A` Cascade, `M` RamConfig/RamCascade, `P` PLL)

Sources: [icebox/icebox_html.py:245-310]()

---

## icebox_maps — Tile Bit Layout Text Maps

`icebox_maps.py` prints text-mode visualizations of tile bit layouts and net lists. It does not read `.asc` files — it works directly from the `iceboxdb` database objects.

### Modes (`-m <mode>`)

| Mode | Output |
|---|---|
| `bitmaps` | 16×N character grid per tile type showing bit function codes |
| `io_tile_nets_l` | Net list for left IO tile (`iotile_l_db`) |
| `io_tile_nets_r` | Net list for right IO tile (`iotile_r_db`) |
| `io_tile_nets_t` | Net list for top IO tile (`iotile_t_db`) |
| `io_tile_nets_b` | Net list for bottom IO tile (`iotile_b_db`) |
| `logic_tile_nets` | Net list for logic tile (`logictile_db`) |
| `ramb_tile_nets` | Net list for RAM bottom tile (`rambtile_db`) |
| `ramt_tile_nets` | Net list for RAM top tile (`ramttile_db`) |

### Bitmap Character Codes

`get_bit_group(x, y, db)` [icebox/icebox_maps.py:51-79]() scans a database for all entries that reference bit `Br[c]` and returns a single character:

| Character | Meaning |
|---|---|
| `i` | IOB_0, IOB_1, or IoCtrl entry |
| `r` | routing entry |
| `b` | buffer entry |
| `l` | LC_ logic entry |
| `N` | NegClk entry |
| `o` | ColBufCtrl entry |
| `C` | CarryInSet entry |
| `a` | Cascade entry |
| `-` | no database entry (bit unused) |
| `?` | unrecognized entry type |
| `X` | bit appears in multiple different entry types |

### Net List Format

`print_db_nets(stmt, db, pos)` [icebox/icebox_maps.py:89-111]() collects all net names referenced in routing or buffer entries of a given database, filters them through `icebox.pos_has_net(pos, netname)` for the given tile position, then sorts them using `icebox.key_netname`. Consecutive nets sharing the same alphabetic prefix are printed on one line with comma-separated numeric suffixes.

Sources: [icebox/icebox_maps.py:51-158]()

---

## icebox_colbuf — Column Buffer Bit Checker and Fixer

`icebox_colbuf.py` verifies and optionally repairs the `ColBufCtrl` configuration bits that enable global network column buffers in each tile region. A column buffer must be enabled in the source tile for a global network if any tile in the same column region uses that network via a buffer connection.

### Command-Line Flags

| Flag | Description |
|---|---|
| `-c` | Check mode: report errors and exit with non-zero status if found |
| `-f` | Fix mode: report and correct errors, write output `.asc` file |

Exactly one of `-c` or `-f` must be given. Usage:

```
icebox_colbuf -c input.asc
icebox_colbuf -f input.asc [output.asc]
```

If `-f` is given with only one file argument, the input is overwritten.

### Internal Architecture

```mermaid
flowchart TD
    READ["ic.read_file(input.asc)"]
    CBD["ic.colbuf_db()\n→ colbuf_map\n(dest_tile → src_tile)"]
    BUF["make_cache('buffer', tile_db)\n→ find glb_netwk_N buffer entries"]
    CBC["make_cache('ColBufCtrl', tile_db)\n→ find ColBufCtrl entries"]
    AT_BUF["analyze_tile(ic, cache, tile)\n→ used_glbs_map"]
    AT_CBC["analyze_tile(ic, cache, tile)\n→ driven_glbs_map"]
    CMP["Compare used_glbs_map vs driven_glbs_map"]
    FIX["set_colbuf(ic, tile, bit, value)\n→ patch tile data"]
    WRITE["ic.write_file(output.asc)"]

    READ --> CBD
    READ --> BUF
    READ --> CBC
    BUF --> AT_BUF
    CBC --> AT_CBC
    AT_BUF --> CMP
    AT_CBC --> CMP
    CBD --> CMP
    CMP -->|errors found, fixup_mode| FIX
    FIX --> WRITE
```

### Key Functions

- `make_cache(stmt, raw_db)` [icebox/icebox_colbuf.py:64-77](): pre-processes a tile database into a list of `[glb_index, [(row, col, value), ...]]` entries for fast per-tile matching. Handles inverted bit values (entries starting with `!`).

- `match_cache_entry(cache_entry, tile_dat)` [icebox/icebox_colbuf.py:79-83](): returns `True` if all bits in a cache entry match the current tile data.

- `analyze_tile(ic, cache, tile_pos)` [icebox/icebox_colbuf.py:85-91](): runs `match_cache_entry` for every entry in the cache and returns the set of global network indices active in that tile.

- `set_colbuf(ic, tile, bit, value)` [icebox/icebox_colbuf.py:119-130](): locates the `ColBufCtrl` database entry for `glb_netwk_N` in the given tile and directly patches the tile data string.

### Error Classes

| Condition | Message | Fix Action |
|---|---|---|
| Used in tile region but no ColBufCtrl bit set in source tile | `Missing driver for glb_netwk_N in tile T` | Set the ColBufCtrl bit to `"1"` |
| ColBufCtrl bit set in source tile but no tile in region uses that network | `Unused driver for glb_netwk_N in tile T` | Clear the ColBufCtrl bit to `"0"` |

Sources: [icebox/icebox_colbuf.py:93-157]()

---

## Relationships Between Tools

```mermaid
graph LR
    subgraph "iceboxdb module"
        LTDB["logictile_db"]
        IODB["iotile_l/r/t/b_db"]
        RBTDB["rambtile_db / ramttile_db"]
    end

    subgraph "icebox.iceconfig"
        RF["read_file()"]
        TDB["tile_db(x,y)"]
        TT["tile_type(x,y)"]
        GS["group_segments()"]
        CBD["colbuf_db()"]
        PLL["pll_list()"]
    end

    LTDB --> TDB
    IODB --> TDB
    RBTDB --> TDB

    RF --> TDB
    TDB --> VLOG["icebox_vlog.py\n(seg_to_net, luts_queue)"]
    TDB --> EXPLAIN["icebox_explain.py\n(print_tile)"]
    TDB --> DIFF["icebox_diff.py\n(explained_bits, diff_tiles)"]
    GS --> STAT["icebox_stat.py\n(dff/lut/carry/bram counts)"]
    GS --> VLOG
    TDB --> HTML["icebox_html.py\n(print_tile, net2cat)"]
    TDB --> MAPS["icebox_maps.py\n(get_bit_group, print_db_nets)"]
    CBD --> COLBUF["icebox_colbuf.py\n(colbuf_map, set_colbuf)"]
    TDB --> COLBUF
    PLL --> VLOG
    PLL --> STAT
```

Sources: [icebox/icebox.py:421-455](), [icebox/icebox_vlog.py:139-200](), [icebox/icebox_stat.py:54-107](), [icebox/icebox_colbuf.py:93-130]()

---

