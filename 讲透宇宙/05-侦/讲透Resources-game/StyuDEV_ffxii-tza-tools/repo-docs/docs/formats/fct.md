# `@FCT` — CLUT (palette) upload table

**In plain words:** the colour palettes of the PS2 textures, four per texture (the normal one plus three battle-status tints).

> Status: **solved** — the chunk is the emulated-GS palette table; 1972
> records parsed across 1044 files, 0 structural errors. The old "compiled
> material definitions / collision primitives" hypothesis is dead.
>
> Validated on: 1044/1044 carrier `.cm` files (1972 records).

Present in 1044/1066 `.cm` (~12 KB typical), `sub_count` = CLUT count. One
16-byte record per palette at `0x30`, payload after. Each palette holds
**four rows**: row 0 = normal colors, rows 1-3 = the battle-status flash
tints. Paired 1:1 with `@FTE` descriptors through the shared texture UID.

## Record (16 bytes)

| Offset | Type | Name | Description |
|--------|------|------|-------------|
| `0x00` | u16 | `gs_footprint` | GS VRAM bytes reserved for the palette stage (`0x2000` game-wide) |
| `0x02` | u16 | `row_stride` | bytes per palette row: `0x400` (256 × RGBA32) for PSMT8, `0x40` (16 × RGBA32) for PSMT4. **The field can lie**: 10/1972 records (16-color cluts of HD hair parts) store `0x400` for a real `4 × 0x40` geometry — derive the true stride from the `data_offset` deltas between records (corroborated by `transfer_rrw`), never trust this field alone |
| `0x04` | u8 | `transfer_rrw` | CLUT transfer-rect width in PSMCT32 texels (`16` for a 256-color row, `8` for 16-color) |
| `0x05` | u8 | `row_count` | `4` in all 1972 records |
| `0x06` | u16 | `transfer_rrh` | transfer-rect height (`16` / `2`) |
| `0x08` | u32 | `texture_uid` | same UID as the paired `@FTE` descriptor |
| `0x0C` | u32 | `data_offset` | palette payload, relative to the chunk start; the uploaded row is `data_offset + row_stride · row` |

## Row selection

The uploaded row is a per-entity byte set by the battle-status / screen-effect
handlers and propagated to the whole entity subtree (values 0/2/3 observed;
row 3 forces a per-frame re-upload while a flash is active).

## Palette encoding

256-entry palettes are stored in **CSM1 order** (swap bits 3 and 4 of the
index when reading); 16-entry palettes are linear. Alpha `0x80` = opaque.

## Cross-chunk references

- Pairs with `@FTE` through `texture_uid` ([`fte.md`](fte.md)).
- `@FOR` table-B `clut` values index these records ([`for.md`](for.md)).

## Tools

`dump_cm_textures.py --png OUTDIR --row N` decodes any status row.
