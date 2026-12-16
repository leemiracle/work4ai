<!-- source: DeepWiki mcp.deepwiki.com · repo YosysHQ/icestorm · page 4 Fuzzing and Database Generation · fetched 2026-11-16 -->

# Fuzzing and Database Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [icebox/iceboxdb.py](icebox/iceboxdb.py)
- [icefuzz/Makefile](icefuzz/Makefile)
- [icefuzz/cached_dsp3_5k.txt](icefuzz/cached_dsp3_5k.txt)
- [icefuzz/database.py](icefuzz/database.py)
- [icefuzz/export.py](icefuzz/export.py)
- [icefuzz/fuzzconfig.py](icefuzz/fuzzconfig.py)
- [icefuzz/icecube.sh](icefuzz/icecube.sh)
- [icefuzz/make_aig.py](icefuzz/make_aig.py)
- [icefuzz/make_pll.py](icefuzz/make_pll.py)

</details>



This page describes the `icefuzz` directory: the system Project IceStorm uses to reverse-engineer the iCE40 bitstream format. It covers how the proprietary iCEcube2 toolchain is driven to produce thousands of known-configuration bitstreams, how those bitstreams are analyzed to extract configuration bit patterns, and how the resulting data is compiled into `iceboxdb.py`.

For how `iceboxdb.py` is consumed by the icebox Python library, see [icebox Python Library](#2.2). For the chipdb generation that runs on top of `iceboxdb.py`, see [Chip Database Generation](#2.2.4). For timing data extraction (a parallel pipeline using `.sdf` files), see [Timing Data Extraction](#4.4).

---

## Overview

The iCE40 bitstream format was not publicly documented by Lattice. IceStorm reverse-engineered it by a systematic fuzzing approach:

1. **Generate** many small Verilog designs that instantiate individual primitives with randomized parameters.
2. **Synthesize and place-and-route** each design through the proprietary iCEcube2 toolchain to produce a binary bitstream.
3. **Convert** each bitstream to the `.asc` ASCII format using `iceunpack`.
4. **Extract** bit patterns per tile type from the `.asc` and `.glb` output files.
5. **Classify** extracted bits into routing, IOB, PLL, ColBufCtrl, and other functional categories.
6. **Export** the final database into `iceboxdb.py` as embedded Python string constants.

The entire system lives under the `icefuzz/` directory. The `Makefile` coordinates all phases. Normal users of IceStorm do not need to run this pipeline — the pre-computed `cached_*.txt` files and the compiled `iceboxdb.py` are committed to the repository.

Sources: [icefuzz/Makefile:1-215](), [icefuzz/fuzzconfig.py:1-128]()

---

## Pipeline Architecture

**Diagram: Full Fuzzing and Database Generation Pipeline**

```mermaid
flowchart TD
    A["make_*.py scripts\n(test case generators)"] -->|"Verilog + PCF files"| B["icecube.sh\n(iCEcube2 wrapper)"]
    B -->|".bin .asc .glb .sdf .vsb"| C["extract.py\n(per-tile bit extraction)"]
    C -->|"data_DEVICE_TEST.txt"| D["Makefile aggregation\n(grep + sort-u)"]
    D -->|"bitdata_TYPE.txt"| E["database.py\n(bit classification)"]
    E -->|"database_TYPE.txt"| F["export.py\n(embed into Python)"]
    F -->|"../icebox/iceboxdb.py"| G["iceboxdb.py\n(embedded string constants)"]
    B -->|".glb"| H["glbcheck.py\n(consistency check)"]
    H -->|"pass/fail"| B
    G -->|"consumed by"| I["icebox.py\n(tile_db, follow_net, etc.)"]
```

Sources: [icefuzz/Makefile:187-194](), [icefuzz/icecube.sh:482-505](), [icefuzz/export.py:1-19]()

---

## Device and Test Configuration (`fuzzconfig.py`)

`icefuzz/fuzzconfig.py` is imported by all `make_*.py` scripts. It defines per-device constants based on the `ICEDEVICE` environment variable.

| Variable | Purpose |
|---|---|
| `device_class` | Read from `ICEDEVICE` env var (`1k`, `8k`, `5k`, `u4k`, `384`, `4k`) |
| `num` | Number of randomized test cases to generate per test type (20) |
| `pins` | List of usable I/O package pins for the selected device |
| `gpins` | Global buffer input pins (kept separate from regular `pins`) |
| `num_ramb40` | Number of RAMB40 blocks available on the device |
| `num_dsp` | Number of DSP blocks (non-zero for `5k` and `u4k`) |

The `output_makefile(working_dir, fuzzname)` function writes a `Makefile` into each test working directory. Each rule invokes `icecube.sh` to build a `.bin` file, and then `glbcheck.py` to validate the result.

Sources: [icefuzz/fuzzconfig.py:1-128]()

---

## Test Case Generation (`make_*.py`)

Each test type has a corresponding `make_*.py` script. When run, a script:

1. Creates a working directory named `work_DEVICECLASS_TESTNAME/`.
2. Generates `num` randomized Verilog (`.v`) and constraint (`.pcf`) files.
3. Calls `output_makefile()` to write a `Makefile` that will invoke `icecube.sh` on each pair.

The `Makefile` at the top level invokes these via the `data_template` pattern:

```
data_$(DEVICECLASS)_$(TEST).txt: make_$(TEST).py ../icepack/icepack
    ICEDEVICE=$(DEVICECLASS) python3 make_$(TEST).py
    +ICEDEV=$(DEVICE) $(MAKE) -C work_$(DEVICECLASS)_$(TEST)
    ICEDEVICE=$(DEVICECLASS) python3 extract.py work_$(DEVICECLASS)_$(TEST)/*.glb > $@
```

**Diagram: Test Types by Device Class**

```mermaid
flowchart LR
    subgraph "all_devices"
        T1["binop"]
        T2["pin2pin"]
        T3["mesh"]
        T4["fanout"]
        T5["logic"]
        T6["cluster"]
        T7["iopack"]
        T8["io"]
        T9["gbio / gbio2"]
        T10["prim"]
        T11["fflogic"]
    end
    subgraph "not_384"
        T12["ram40"]
        T13["mem"]
        T14["pll"]
        T15["aig"]
    end
    subgraph "5k_only"
        T16["dsp"]
        T17["upip"]
    end
    subgraph "u4k_only"
        T18["dsp"]
        T19["uip"]
    end
```

Sources: [icefuzz/Makefile:36-63](), [icefuzz/fuzzconfig.py:120-128]()

### Example: `make_pll.py`

`make_pll.py` randomly selects from `SB_PLL40_CORE`, `SB_PLL40_2F_CORE`, `SB_PLL40_PAD`, `SB_PLL40_2_PAD`, and `SB_PLL40_2F_PAD`. It generates random values for `DIVR`, `DIVF`, `DIVQ`, `FILTER_RANGE`, `FEEDBACK_PATH`, `DELAY_ADJUSTMENT_MODE_FEEDBACK`, `FDA_FEEDBACK`, `FDA_RELATIVE`, `SHIFTREG_DIV_MODE`, and `PLLOUT_SELECT` parameters. Pin assignments are drawn from random permutations of `pins`.

Sources: [icefuzz/make_pll.py:1-129]()

### Example: `make_aig.py`

`make_aig.py` generates random and-inverter graphs (AIG). For `1k`-class devices it generates 100 AND gates; for `8k`-class it generates 1000. This exercises the logic tile routing exhaustively.

Sources: [icefuzz/make_aig.py:1-61]()

---

## iCEcube2 Integration (`icecube.sh`)

`icecube.sh` is the bridge between the fuzzing infrastructure and the proprietary Lattice iCEcube2 toolchain. It is invoked as:

```
bash icecube.sh [-1k|-8k|-384|-ul1k|-up5k|-lm4k|-u4k] <project_name>
```

The `ICEDEV` environment variable (or the flag) determines the device/package pair.

**Diagram: icecube.sh Internal Pipeline**

```mermaid
flowchart TD
    A["input.v + input.pcf + input.sdc"] --> B["LSE synthesis\n(synthesis -f impl_lse.prj)"]
    B -->|"impl/impl.edf"| C["edifparser\n(netlist conversion)"]
    C -->|"netlist/oadb-top"| D["sbtplacer\n(placement)"]
    D -->|"outputs/placer/"| E["packer"]
    E -->|"outputs/packer/"| F["sbrouter\n(routing)"]
    F -->|"outputs/router/"| G["netlister\n(Verilog + SDF output)"]
    G -->|"top_sbt.v, top_sbt.sdf"| H["sbtimer\n(timing analysis)"]
    H -->|"top_timing.rpt, top_sbt.sdf"| I["bitmap\n(bitstream generation)"]
    I -->|"top_bitmap.bin, top_bitmap_glb.txt"| J["iceunpack\n(bin to asc)"]
    J -->|"project.asc"| K["Output files"]
```

### Output Files

After `icecube.sh` completes, the following files are copied to the working directory:

| File | Source | Contents |
|---|---|---|
| `<name>.bin` | `outputs/bitmap/top_bitmap.bin` | Binary bitstream |
| `<name>.glb` | `outputs/bitmap/top_bitmap_glb.txt` | Global buffer annotation file |
| `<name>.asc` | Via `iceunpack` | ASCII bitstream |
| `<name>.psb` | `outputs/placer/top_sbt.pcf` | Post-place PCF |
| `<name>.vsb` | `outputs/netlist/top_sbt.v` | Post-route Verilog netlist |
| `<name>.sdf` | `outputs/netlist/top_sbt.sdf` | Standard Delay Format (HX timing) |
| `<name>.slp` | `outputs/netlist/top_sbt_lp.sdf` | LP-variant SDF (when `ICE_SBTIMER_LP=1`) |
| `<name>.rpt` | `outputs/netlist/top_timing.rpt` | Timing report |

The `ICECUBEDIR` environment variable sets the iCEcube2 installation directory (default: `/opt/lscc/iCEcube2.2015.08`).

Sources: [icefuzz/icecube.sh:31-505]()

### Device/Package Mapping

`icecube.sh` translates the `ICEDEV` string (e.g., `hx1k-tq144`) into the three variables iCEcube2 requires: `iCE40DEV`, `iCEPACKAGE`, and `icetech`. A subset of supported mappings:

| `ICEDEV` | `iCE40DEV` | `iCEPACKAGE` | `icetech` |
|---|---|---|---|
| `hx1k-tq144` | `iCE40HX1K` | `TQ144` | `SBTiCE40` |
| `hx8k-ct256` | `iCE40HX8K` | `CT256` | `SBTiCE40` |
| `lp384-cm49` | `iCE40LP384` | `CM49` | `SBTiCE40` |
| `up5k-sg48` | `iCE40UP5K` | `SG48` | `SBTiCE40UP` |
| `lm4k-cm49` | `iCE40LM4K` | `CM49` | `SBTiCE40LM` |
| `u4k-sg48` | `iCE5LP4K` | `SG48` | `SBTiCE5LP` |

Sources: [icefuzz/icecube.sh:83-320]()

---

## Bit Extraction (`extract.py`)

After `icecube.sh` runs, `extract.py` is invoked with the `.glb` files from a test's working directory:

```
python3 extract.py work_DEVICE_TEST/*.glb > data_DEVICE_TEST.txt
```

`extract.py` parses each `.glb` file (iCEcube2's global buffer annotation), identifies which tile each bit belongs to by tile type, and normalizes `logic_op_prefix` names. The output `data_*.txt` files have one line per bit per design, with a tile-type prefix (`io`, `logic`, `ramb`, `ramt`, `dsp0_5k`, etc.) followed by the raw bit record.

`glbcheck.py` is called after each `icecube.sh` run to verify consistency between the `.asc` and `.glb` outputs.

Sources: [icefuzz/Makefile:187-194](), [icefuzz/fuzzconfig.py:121-128]()

---

## Makefile Aggregation

The top-level `icefuzz/Makefile` aggregates all `data_DEVICE_TEST.txt` files into per-tile-type `bitdata_TYPE.txt` files using `grep` and `sort -u`:

```makefile
bitdata_io.txt: data_cached.txt $(addprefix data_$(DEVICECLASS)_,$(addsuffix .txt,$(TESTS)))
    grep ^io $^ | tr -s ' ' | tr -d '\r' | cut -f2- -d' ' | sort -u > $@
```

This union of all observations across all test cases gives the complete set of known routing and configuration bit patterns for each tile type.

The `data_cached.txt` target combines all `cached_*.txt` files, which contain pre-computed bit data checked in to the repository. These cached files allow the `database` target to be built without running new iCEcube2 jobs when only some device classes are being re-fuzzed.

Sources: [icefuzz/Makefile:63-180]()

---

## Database Processing (`database.py`)

`database.py` reads each `bitdata_TYPE.txt` file and produces a structured `database_TYPE.txt`. The central function is `read_database(filename, tile_type)`.

**Diagram: read_database Internal Processing**

```mermaid
flowchart TD
    A["bitdata_TYPE.txt\n(raw iCEcube2 annotations)"] --> B["Parse each line\ninto (bit, record) tuples\nraw_db list"]
    B --> C{"Record type?"}
    C -->|"routing"| D["Add to raw_db\nas routing triple"]
    C -->|"Enable bit of Mux MuxEn"| E["route_to_buffer set\nadd_mux_bits dict\nConvert routing -> buffer"]
    C -->|"IoCtrl"| F["Strip prefix\nSkip LP384 reversals"]
    C -->|"IOB_0 / IOB_1"| G["Add PINTYPE bits"]
    C -->|"PLL"| H["Normalize PLLCONFIG_ names"]
    C -->|"ColBufCtrl"| I["Normalize glb_netwk_ names\n(1k_ / 8k_ prefix)"]
    C -->|"Cascade"| J["Remap to buffer or RamCascade"]
    C -->|"RamConfig"| K["Normalize PowerUp / CBIT_"]
    C -->|"NegClk / Icegate / LC_N"| L["Add single-key tuple"]
    C -->|"IpConfig"| M["Normalize CBIT_ prefix"]
    D & E & F & G & H & I & J & K & L & M --> N["func_to_bits dict\nGroup bits by function"]
    N --> O["bit_groups: union overlapping bit sets"]
    O --> P["Resolve active-high vs active-low\n(add ! prefix for inactive bits)"]
    P --> Q["database_TYPE.txt\n(tab-separated bit groups + function tuples)"]
```

### Bit Record Format

The raw `bitdata_TYPE.txt` lines look like iCEcube2 internal annotations:

```
(row col) routing <source_wire> <X> <dest_wire>
(row col) Enable bit of Mux <mux_name> => <source> <dest>
(row col) IO control bit: IE_0
(row col) Column buffer control bit: IO_half_column_clock_enable_3
(row col) PLL config bit: CLOCK_T_0_0_IOLEFT_pll_cf_bit_1
```

`database.py` normalizes these into canonical forms. Key normalizations:

| Raw prefix | Normalized form |
|---|---|
| `Enable bit of Mux` | `MuxEn` → then reclassified as `buffer` |
| `IO control bit:` | `IoCtrl` |
| `Column buffer control bit:` | `ColBufCtrl` |
| `Negative Clock bit` | `NegClk` |
| `Cascade (buffer Enable )?bit:` | `Cascade` |
| `Ram config bit:` | `RamConfig` |
| `PLL config bit:` | `PLL` |
| `Icegate Enable bit:` | `Icegate` |
| `MAC16 functional bit:` / `Hard IP config bit:` | `IpConfig` |

The `wire_gbuf/in` internal name is globally renamed to `fabout`.

`MuxEn` entries that correspond to `routing` entries are converted to `buffer` records. The active/inactive bit polarity is resolved: if two bits always appear together with one high and one low, the low bit gets a `!` prefix in the output.

Sources: [icefuzz/database.py:1-167]()

### Output Files Produced

`database.py` writes:

| Output file | Tile type |
|---|---|
| `database_io.txt` | IO tiles |
| `database_logic.txt` | Logic tiles |
| `database_ramb.txt` | RAMB tiles (1k/lp) |
| `database_ramt.txt` | RAMT tiles (1k/lp) |
| `database_ramb_8k.txt` | RAMB tiles (8k) |
| `database_ramt_8k.txt` | RAMT tiles (8k) |
| `database_dsp0_5k.txt` through `database_dsp3_5k.txt` | DSP tiles (5k) |
| `database_ipcon_5k.txt` | IPConnect tiles (5k) |

Sources: [icefuzz/database.py:135-167]()

---

## Cached Database Files

The `icefuzz/` directory contains pre-computed `cached_*.txt` files:

- `cached_io.txt`, `cached_logic.txt`
- `cached_ramb.txt`, `cached_ramt.txt`
- `cached_ramb_8k.txt`, `cached_ramt_8k.txt`
- `cached_dsp0_5k.txt` through `cached_dsp3_5k.txt`
- `cached_ipcon_5k.txt`

These are used by the `data_cached.txt` Makefile target, which prefixes each line with its tile type and combines them. When the `database` make target runs, it diffs the newly generated `bitdata_*.txt` against the cached versions and updates the cache only if there are changes.

```makefile
diff -U0 cached_io.txt bitdata_io.txt || cp -v bitdata_io.txt cached_io.txt
```

This allows partial re-fuzzing: device classes not being re-fuzzed contribute their cached data unchanged.

Sources: [icefuzz/Makefile:63-89](), [icefuzz/cached_dsp3_5k.txt:1-50]()

---

## Export to `iceboxdb.py` (`export.py`)

`export.py` is the final step. It reads all `database_*.txt` files and writes them into `../icebox/iceboxdb.py` as Python triple-quoted string constants:

```python
database_io_txt = """
B1[9]	ColBufCtrl	glb_netwk_0
...
"""
database_logic_txt = """
...
"""
```

The variable naming pattern is `<filename without extension>_txt`. `icebox.py`'s `tile_db()` method selects the appropriate constant based on tile type and parses it at runtime.

Sources: [icefuzz/export.py:1-19](), [icebox/iceboxdb.py:1-30]()

**Diagram: export.py Output Variables in iceboxdb.py**

```mermaid
flowchart LR
    subgraph "icefuzz"
        F1["database_io.txt"] --> E["export.py"]
        F2["database_logic.txt"] --> E
        F3["database_ramb.txt"] --> E
        F4["database_ramt.txt"] --> E
        F5["database_ramb_8k.txt"] --> E
        F6["database_ramt_8k.txt"] --> E
        F7["database_dsp0_5k.txt"] --> E
        F8["database_dsp1_5k.txt"] --> E
        F9["database_dsp2_5k.txt"] --> E
        F10["database_dsp3_5k.txt"] --> E
        F11["database_ipcon_5k.txt"] --> E
    end
    subgraph "icebox/iceboxdb.py"
        V1["database_io_txt"]
        V2["database_logic_txt"]
        V3["database_ramb_txt"]
        V4["database_ramt_txt"]
        V5["database_ramb_8k_txt"]
        V6["database_ramt_8k_txt"]
        V7["database_dsp0_5k_txt"]
        V8["database_dsp1_5k_txt"]
        V9["database_dsp2_5k_txt"]
        V10["database_dsp3_5k_txt"]
        V11["database_ipcon_5k_txt"]
    end
    E --> V1 & V2 & V3 & V4 & V5 & V6 & V7 & V8 & V9 & V10 & V11
```

Sources: [icefuzz/export.py:1-19](), [icebox/iceboxdb.py:1-10]()

---

## Running the Pipeline

The `database` make target in `icefuzz/Makefile` coordinates the full pipeline for a chosen device class:

```bash
# Fuzz for 1k (default)
make DEVICECLASS=1k database

# Fuzz for 8k
make DEVICECLASS=8k database

# Fuzz for up5k (includes DSP and IPCON tiles)
make DEVICECLASS=5k database
```

The `timings` make target runs the separate timing extraction pipeline using the `.sdf` and `.vsb` files produced by `icecube.sh`. See [Timing Data Extraction](#4.4) for details.

Sources: [icefuzz/Makefile:1-216]()

---

