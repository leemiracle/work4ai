<!-- source: DeepWiki mcp.deepwiki.com · repo YosysHQ/icestorm · page 3 Bitstream Format · fetched 2026-11-16 -->

# Bitstream Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README](README)
- [docs/source/format.rst](docs/source/format.rst)
- [docs/source/io_tile.rst](docs/source/io_tile.rst)
- [docs/source/logic_tile.rst](docs/source/logic_tile.rst)
- [docs/source/ultraplus.rst](docs/source/ultraplus.rst)
- [icebram/icebram.cc](icebram/icebram.cc)
- [icepack/icepack.cc](icepack/icepack.cc)
- [icepll/icepll.cc](icepll/icepll.cc)

</details>



## Purpose and Scope

This page introduces the iCE40 FPGA bitstream format as implemented by Project IceStorm. It covers the two file representations (binary `.bin` and ASCII `.asc`), the role of CRAM and BRAM memory banks, how tile types map to configuration memory, and the central data structures that bridge the two formats.

For the binary `.bin` command encoding, see [Binary Bitstream Format](#3.1). For the full `.asc` syntax reference, see [ASCII Bitstream Format](#3.2). Tile-type-specific configuration is documented in [Logic Tile](#3.3), [IO Tile and PLL](#3.4), [RAM Tile](#3.5), and [UltraPlus Tiles](#3.6). For the tool that converts between formats, see [icepack and iceunpack](#2.1).

---

## Overview

An iCE40 bitstream describes the complete static configuration of the FPGA: routing, logic cell function, IO settings, BRAM initialization data, and global flags. Project IceStorm works with two representations:

- **`.bin`** — the binary format programmed into flash and loaded directly by the FPGA. Consumed by `iceprog`.
- **`.asc`** — a plain-text ASCII format used as the shared interchange format by all IceStorm tools. `icepack` converts between the two.

The central in-memory structure for both conversions is `FpgaConfig`, defined in `icepack/icepack.cc`. Tools such as `icetime`, `icebram`, and the `icebox_*` scripts all operate on `.asc` files.

**FpgaConfig I/O methods**

```mermaid
graph LR
    BIN[".bin binary"]
    ASC[".asc ASCII"]
    FC["FpgaConfig"]
    PBM[".pbm visualization"]

    BIN -->|"read_bits()"| FC
    FC -->|"write_bits()"| BIN
    ASC -->|"read_ascii()"| FC
    FC -->|"write_ascii()"| ASC
    FC -->|"write_cram_pbm() / write_bram_pbm()"| PBM
```

Sources: [icepack/icepack.cc:101-145]()

---

## FpgaConfig Data Structure

`FpgaConfig` in [icepack/icepack.cc:101-145]() holds the complete in-memory representation of a bitstream.

| Field | Type | Description |
|-------|------|-------------|
| `device` | `string` | Device identifier: `"384"`, `"1k"`, `"5k"`, `"u4k"`, `"lm4k"`, `"8k"` |
| `freqrange` | `string` | Internal oscillator range: `"low"`, `"medium"`, `"high"` |
| `warmboot` | `string` | `"enabled"` or `"disabled"` |
| `nosleep` | `string` | `"enabled"` or `"disabled"` |
| `cram` | `vector<vector<vector<bool>>>` | Configuration RAM, indexed `cram[bank][x][y]` |
| `bram` | `vector<vector<vector<bool>>>` | Block RAM initialization data, indexed `bram[bank][x][y]` |
| `initblop` | `vector<uint8_t>` | Pre-preamble bytes (comment block) |
| `skip_bram_initialization` | `bool` | If true, omit BRAM data blocks when writing `.bin` |

Two converter helper classes handle address translation between tile-local bit positions and global memory bank addresses:

- `CramIndexConverter` — maps `(tile_x, tile_y, bit_x, bit_y)` to `(cram_bank, cram_x, cram_y)`. Defined in [icepack/icepack.cc:147-168]().
- `BramIndexConverter` — maps `(tile_x, tile_y, bit_x, bit_y)` to `(bram_bank, bram_x, bram_y)`. Defined in [icepack/icepack.cc:170-180]().

Sources: [icepack/icepack.cc:101-180]()

---

## CRAM Banks

The Configuration RAM (CRAM) holds all routing multiplexer selections, LUT truth tables, flip-flop settings, IO configuration, and hard IP parameters. There are **four CRAM banks**, one per chip quadrant.

The chip is split into quadrants at the horizontal and vertical midpoints. `CramIndexConverter` determines the bank number from two flags:

```
bank_num = (top_half ? 1 : 0) | (right_half ? 2 : 0)
```

| Bank | Quadrant | `top_half` | `right_half` |
|------|----------|-----------|-------------|
| 0 | Bottom-left | 0 | 0 |
| 1 | Top-left | 1 | 0 |
| 2 | Bottom-right | 0 | 1 |
| 3 | Top-right | 1 | 1 |

Within each bank, address `(0, 0)` is the outermost corner of the quadrant; addresses increase toward the chip center. CRAM dimensions (which also identify the device type in `read_bits()`) are:

| Device | Tile Grid (W×H) | CRAM Width | CRAM Height |
|--------|-----------------|------------|-------------|
| `384` | 6×8 | 182 | 80 |
| `1k` | 12×16 | 332 | 144 |
| `5k` | 24×30 | 692 | 336 |
| `u4k` | 24×20 | 692 | 176 |
| `lm4k` | 24×20 | 656 | 176 |
| `8k` | 32×32 | 872 | 272 |

> **Note (5k):** The `5k` device uses a 2/3 split point rather than a midpoint for the vertical axis, so odd-numbered CRAM banks are shorter. This is handled separately in `write_bits()` and `read_ascii()`. See [icepack/icepack.cc:505-517]().

Sources: [icepack/icepack.cc:248-430](), [icepack/icepack.cc:664-741](), [docs/source/format.rst:111-150]()

---

## BRAM Banks

The Block RAM (BRAM) banks store initialization data for `SB_RAM40_4K` primitives. There are **four BRAM banks**. The `384` device has no BRAM.

| Device | BRAM Width | BRAM Total Height |
|--------|------------|-------------------|
| `384` | 0 | 0 |
| `1k` | 64 | 256 |
| `5k` | 160 | 256 |
| `u4k` | 80 | 256 |
| `lm4k` | 80 | 256 |
| `8k` | 128 | 256 |

In the binary format, BRAM data is written in chunks of 128 rows (`bram_chunk_size` in `write_bits()`). For the `5k` device, odd-numbered BRAM banks have half the width of even banks. The `BramIndexConverter` handles coordinate translation for `.ram_data` sections in the `.asc` file.

Sources: [icepack/icepack.cc:537-599](), [icepack/icepack.cc:694-736]()

---

## Tile Types and CRAM Width

The FPGA fabric is a rectangular grid of tiles. Every tile occupies exactly **16 rows** in the CRAM. The number of CRAM columns is tile-type-dependent. `FpgaConfig::tile_type()` classifies any `(x, y)` coordinate, and `FpgaConfig::tile_width()` returns its configuration width.

| Tile Type | CRAM Width (bits) | Notes |
|-----------|--------------------|-------|
| `corner` | 0 | Four chip corners; no configuration |
| `io` | 18 | All perimeter positions |
| `logic` | 54 | All interior non-RAM positions |
| `ramb` | 42 | Bottom tile of each RAM column pair (odd y) |
| `ramt` | 42 | Top tile of each RAM column pair (even y) |
| `dsp0`–`dsp3` | 54 | UltraPlus DSP tiles (left/right edge) |
| `ipcon` | 54 | UltraPlus IP connect tiles (left/right edge) |

**RAM column x-coordinates by device:**

| Device | RAM column positions |
|--------|----------------------|
| `1k` | `x = 3, 10` |
| `5k`, `u4k`, `lm4k` | `x = 6, 19` |
| `8k` | `x = 8, 25` |

On the `5k` and `u4k` devices, positions at `x = 0` and `x = chip_width()+1` that would normally be IO tiles are instead DSP or IPConnect tiles at specific y-coordinates.

Sources: [icepack/icepack.cc:1100-1161]()

---

## Tile Grid Layout and CRAM Addressing

**CRAM address calculation via CramIndexConverter**

```mermaid
flowchart TD
    TXY["tile (tile_x, tile_y)"]
    BITXY["bit position (bit_x, bit_y)"]
    CIC["CramIndexConverter(fpga, tile_x, tile_y)"]
    BN["bank_num = (top_half ? 1 : 0) OR (right_half ? 2 : 0)"]
    TX["bank_tx = distance from quadrant edge"]
    XOFF["bank_xoff = sum of chip_cols() widths up to bank_tx"]
    GCI["get_cram_index(bit_x, bit_y, cram_bank, cram_x, cram_y)"]
    OUT["cram[cram_bank][cram_x][cram_y]"]

    TXY --> CIC
    CIC --> BN
    CIC --> TX
    TX --> XOFF
    BN --> GCI
    XOFF --> GCI
    BITXY --> GCI
    GCI --> OUT
```

The `chip_cols()` method returns the sequence of CRAM column widths for one quadrant (e.g., for the `1k` device: `{18, 54, 54, 42, 54, 54, 54}`). The cumulative sum of these widths gives the `bank_xoff` — the horizontal CRAM offset for a tile in a given column.

Top and bottom IO tiles use a non-trivial bit column permutation in the CRAM, handled by the `left_right_io` flag inside `CramIndexConverter`. Left and right IO tiles use the same linear mapping as interior tiles. See [icepack/icepack.cc:1206-1320]() for the full conversion logic.

The `chip_cols()` values and the interleaving pattern for top/bottom IO tiles are the source of the checkerboard-like structure visible when the CRAM is rendered as a bitmap via `write_cram_pbm()`.

Sources: [icepack/icepack.cc:1088-1098](), [icepack/icepack.cc:1206-1320](), [docs/source/format.rst:112-165]()

---

## ASCII (.asc) Format Overview

The `.asc` format is a line-oriented text file. Each section begins with a directive starting with `.`, followed by data lines. `FpgaConfig::read_ascii()` and `FpgaConfig::write_ascii()` implement the full read/write cycle.

| Directive | Data Rows | Format |
|-----------|-----------|--------|
| `.comment` | variable | Free text; becomes `initblop` in binary |
| `.device <name>` | 0 | Required; must precede all tile sections |
| `.warmboot <enabled\|disabled>` | 0 | Omitted from output when value is `"enabled"` |
| `.io_tile X Y` | 16 | 18 characters of `0`/`1` per row |
| `.logic_tile X Y` | 16 | 54 characters of `0`/`1` per row |
| `.ramb_tile X Y` | 16 | 42 characters of `0`/`1` per row |
| `.ramt_tile X Y` | 16 | 42 characters of `0`/`1` per row |
| `.ram_data X Y` | 16 | 64 hex characters per row (256 bits, MSN first) |
| `.extra_bit BANK X Y` | 0 | Single CRAM bit outside any tile block |
| `.dsp0_tile` … `.dsp3_tile X Y` | 16 | 54 characters of `0`/`1` per row |
| `.ipcon_tile X Y` | 16 | 54 characters of `0`/`1` per row |
| `.sym` | 0 | Symbol annotation; silently ignored by `icepack` |

Each tile data row lists bits for `bit_x = 0` to `tile_width - 1`, for `bit_y = 0` to `15`. The `.ram_data` section encodes 256 bits per row as 64 hex nibbles, written from the most-significant nibble to the least-significant.

`.extra_bit` lines represent CRAM bits that are set but not associated with any tile's configuration block. These encode global net routing, PLL parameters, and other chip-level features. See [docs/source/io_tile.rst:236-273]() for the global net extra-bit addresses.

Sources: [icepack/icepack.cc:615-961](), [docs/source/format.rst:1-80]()

---

## Binary (.bin) Format Overview

The binary file begins with optional pre-preamble bytes (stored in `initblop`, enclosed by `0xFF 0x00` … `0x00 0xFF`), followed by the 4-byte preamble `0x7EAA997E`, and then a sequence of commands. Each command byte encodes the opcode in its high nibble and the payload length in bytes in its low nibble.

| High Nibble (opcode) | Payload / Low Nibble | Meaning |
|---------------------|----------------------|---------|
| `0x0` (1-byte payload) | `0x01` | Write CRAM data block |
| `0x0` (1-byte payload) | `0x03` | Write BRAM data block |
| `0x0` (1-byte payload) | `0x05` | Reset CRC to `0xFFFF` |
| `0x0` (1-byte payload) | `0x06` | Wakeup (end of bitstream) |
| `0x1` (1-byte payload) | bank number | Set current bank number |
| `0x2` (2-byte payload) | CRC value | CRC check |
| `0x5` (1-byte payload) | `0`/`1`/`2` | Set frequency range (low/medium/high) |
| `0x6` (2-byte payload) | width − 1 | Set bank width |
| `0x7` (2-byte payload) | height | Set bank height |
| `0x8` (2-byte payload) | offset | Set bank offset |
| `0x9` (2-byte payload) | flags | Set warmboot/nosleep (`0x00`/`0x01`/`0x20`/`0x21`) |

A CRAM or BRAM data block is written as: set bank width → set bank height → set bank offset → set bank number → data command → `(width × height / 8)` data bytes (MSB-first row-major) → two zero bytes.

The CRC algorithm is CRC-16-CCITT (polynomial `0x1021`), initialized to `0xFFFF` after the Reset CRC command. The per-byte update is in `update_crc16()` at [icepack/icepack.cc:182-189]().

Sources: [icepack/icepack.cc:211-430](), [docs/source/format.rst:1-165]()

---

## Relationship to Other IceStorm Tools

**Bitstream formats in the IceStorm tool flow**

```mermaid
flowchart LR
    nextpnr["nextpnr-ice40"] -->|".asc"| icepack_tool["icepack"]
    icepack_tool -->|".bin"| iceprog_tool["iceprog"]
    iceprog_tool -->|"SPI flash"| FPGA["iCE40 FPGA"]

    bin_file[".bin file"] -->|"iceunpack"| asc_file[".asc file"]
    asc_file --> icetime_tool["icetime"]
    asc_file --> icebram_tool["icebram\n(AscFile / EBRData)"]
    asc_file --> icebox_tools["icebox_*\n(iceconfig)"]
```

All tools operating on `.asc` files parse the same set of directives processed by `FpgaConfig::read_ascii()`. The one exception is `icebram`, which uses its own `AscFile` and `EBRData` classes in `icebram/icebram.cc` to perform line-level substitution without constructing a full `FpgaConfig`.

Sources: [icepack/icepack.cc:615-856](), [icebram/icebram.cc:240-441]()

---

