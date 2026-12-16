# `@FRP` container — root format of `.ca` and `.cm`

**In plain words:** a `.ca` or `.cm` file is a box. The box starts with a label (the root header), then a list of where each item sits (the offset table), then the items themselves (the chunks). Every chunk starts with the same 48-byte label that says what it is and how big it is.

> Status: **solved** — validated on all 3164 `.ca` + 1066 `.cm` files.
>
> Validated on: 3164/3164 `.ca` + 1066/1066 `.cm` (header parse and byte-identical split/pack round-trip).

Both `.ca` (animations) and `.cm` (models) are `@FRP` containers: a root
header, an offset table, then a sequence of `@Fxx` sub-chunks. Only the *set*
of sub-chunks differs between the two file types.

## File versions

| Version | Used by | Behavior |
|---------|---------|----------|
| 0 | all `.cm`, small `.ca` fragments (~30 KB spell/combo files) | loose format — file size = header + data, no padding |
| 1 | main `.ca` animation sets | fixed-slot format — the file is padded to a fixed size (typically `0x104000` = 260 × 4 KB pages) regardless of content; the game memory-maps it into a fixed slot |

## Root header

| Offset | Type | Name | Description |
|--------|------|------|-------------|
| `0x00` | char[4] | `magic` | `"@FRP"` = `0x50524640` little-endian |
| `0x04` | uint32 | `version` | `0` or `1` (see above) |
| `0x08` | uint32 | `data_size` | real data size in bytes, measured from the offset table base (in v1, smaller than the file — the rest is padding) |
| `0x0C` | uint32 | `chunk_count` | number of entries in the offset table |
| `0x10` | char[32] | `asset_name` | ASCII asset name without extension (e.g. `"c1004_10_3000"`), zero-padded |
| `0x30` | uint32[`chunk_count`] | offset table (**version 0**) | each entry is relative to `file + 0x30` |
| `0x40` | uint32[`chunk_count`] | offset table (**version 1**) | each entry is relative to `file + 0x40` |

Key details:

- **Offsets are relative to the table base** (`0x30` or `0x40` depending on
  version), *not* to the start of the file.
- **An offset of `0` means an empty slot.** v1 animation sets are sparse:
  action scripts sit at fixed semantic indexes (see [`fmc.md`](fmc.md)) and
  unused indexes stay empty.
- The loader walks only this table; chunk *contents* are parsed lazily later,
  when a subsystem requests a chunk by magic.

## Chunk layout of a `.ca`

In v1 sets the chunk table is laid out as: `@FMC` action scripts at slot
indexes 0..79 (sparse), then one `@FMN` per motion at `80 + i`, then one
`@FMW` per motion at `80 + n_motions + i`, then exactly one `@FRM` manifest
last. The motion count is the `@FMN` count. Single-motion v0 files collapse to
`{@FMC, @FMN, @FMW, @FRM}` at indexes 0..3.

A `.cm` carries `@FCP`, `@FTR`, `@FOR` (always), `@FDM`, `@FTE`, `@FCT`
(almost always), optionally `@FEF`, and — on 45 self-animated props (16
treasure chests, 29 firearms) — embedded `@FMC`/`@FMN`/`@FMW` motion chunks
with no separate `.ca`. `@FRM` never appears in a `.cm`.

## Sub-chunk header (common to every `@Fxx` chunk)

Every sub-chunk starts with the same 48-byte header:

| Offset | Type | Name | Description |
|--------|------|------|-------------|
| `0x00` | char[4] | `magic` | fourcc, e.g. `"@FMC"`, `"@FTR"` |
| `0x04` | uint32 | `version_or_flags` | chunk-format version **or packed flags**, chunk-specific (see each chunk's sheet) |
| `0x08` | uint32 | `chunk_size` | total chunk size in bytes, **including** this header — authoritative chunk end (never find it by scanning for the next `@F` magic: float payloads can fake one) |
| `0x0C` | uint32 | `sub_count` | number of sub-entries — meaning is chunk-specific (motions, bones, curves, streams…) |
| `0x10` | char[32] | `chunk_name` | ASCII name — **on disk, bytes after the first NUL may contain garbage**; the game zero-pads it at load time. Any reader must truncate at the first NUL. |
| `0x30` | — | `data` | chunk-specific payload (each sheet documents offsets **from the chunk start**, i.e. from the `@Fxx` magic) |

## Version-2 packed index table (used by some chunks)

Chunks whose `version_or_flags == 2` (e.g. every `@FTR`) store a block offset
table at `chunk + 0x40`, one uint32 per entry, entry count = `sub_count`.
Each dword is packed:

- bits 12-31 (`entry >> 12`) — block byte offset relative to the chunk start
- bits 0-11 (`entry & 0xFFF`) — the entry's own index (`0..sub_count-1`;
  ignored by the game at runtime, looks like an integrity check)

## Search wildcard

The runtime accepts the magic `'@ALL'` (`0x4C4C4140`) as a **wildcard** when
searching chunks — it matches any fourcc. It never appears on disk.

![frp_tool.py: split, change one chunk, pack](../img/anim-split-pack.svg)

## Tools

- `frp_tool.py list / split / pack` — inspect, explode and rebuild any `@FRP`
  container section by section (byte-identical round-trip).
- `decode_ca.py` — full decoder for `.ca` content, chunk lister for `.cm`.
