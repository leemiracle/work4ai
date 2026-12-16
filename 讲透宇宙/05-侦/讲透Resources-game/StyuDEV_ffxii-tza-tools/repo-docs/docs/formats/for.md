# `@FOR` — action table (draw dispatch + texture variants)

**In plain words:** the outfit table. For each outfit ("action") it lists which pieces of the mesh to draw, in which order, and with which texture and palette. Recolours and outfit variants live here.

> Status: **solved** — every header byte, the three tables, the 224-byte
> action entries and the three draw-stream record formats are decoded;
> validated offline on all 1066 `.cm` (every stream chains exactly) and
> in-game (variant / recolor / close-up selection, draw order).
>
> Validated on: 1066/1066 `.cm` files.

Present in **all 1066 `.cm`** (~450 bytes typical). For each *action* (an
outfit/appearance state of the model), this chunk lists **which submeshes are
drawn, in which order** and **which texture (slot, palette) each one uses**.
It is the key to NPC recolors and outfit variants: one mesh pool + N actions
× M color variants = many distinct-looking characters (`n1044`: 4 outfits ×
3 cluts = 12 villagers from one mesh).

![One mesh, several outfits and colours](../img/anim-outfit.svg)

## Header (offsets from chunk start)

| Offset | Type | Description | Status |
|--------|------|-------------|--------|
| `0x30` | uint8 | action entry count | solved |
| `0x31` | uint8 | effect item count = number of 3-byte rows in table A (`(tableB − tableA) / 3` on 1066/1066). Authoring-side redundant: the runtime indexes table A directly and never reads this byte | solved |
| `0x32` | uint8 | **table B row stride** — number of `(slot, clut)` pairs per variant row | solved |
| `0x33` | uint8 | **variant count** — rows in table B (= color variants) | solved |
| `0x34` | uint16 | offset → **table A**: 3 bytes per effect item — per-LOD-row base pair index | solved |
| `0x36` | uint16 | offset → **table B**: `(slot_selector, clut)` byte pairs, `variant_count` rows × `stride` pairs | solved |
| `0x38` | uint16 | offset → first 224-byte action entry | solved |
| `0x3A` | uint8 | global loop count | solved |

## Table B — the texture variant table

`pair = tableB[active_variant × stride + pair_idx]`.

- `pair.slot_selector` is the **texture slot number**, resolved positionally
  against the `@FTE` descriptor array (descriptor `s` at `@FTE + 0x40 +
  0x20·s`, [`fte.md`](fte.md)). The low 4 bits of the descriptor's texture
  UID usually repeat this number, but that is a naming convention, not the
  key the game uses (it wraps on the one model with 17 sheets).
- `pair.clut` is the palette (CLUT) number verbatim ([`fct.md`](fct.md)).

Together they name the texture the game binds: `tex_<slot>_clut_<clut>_…` —
verified 1:1 against the on-disk `.dds.phyre` filenames (`c1044`: pairs
`(0,0)(1,1)(2,2)(3,0)(4,2)(5,0)` = `tex_0_clut_0_c1044_face`,
`tex_1_clut_1_c1044_hair`, …; `n1044`: 3 rows → cluts all-0 / all-1 / all-2 =
the 3 villager recolors).

## Action entry (224 bytes, matched by action id)

| Offset | Type | Description | Status |
|--------|------|-------------|--------|
| `0x00` | uint8 | action id | solved |
| `0x01` | uint8 | draw stream format code, flags bank | solved |
| `0x02..0x04` | uint8×3 | draw stream format code per LOD row 0-2 (`1` = 2 B/record, `2` = 3 B, `3` = 4 B) | solved |
| `0x05..0x07` | uint8×3 | effect item count per LOD row | solved |
| `0x08` | uint16×3 | draw stream offset per LOD row — **relative to the entry table base** (header `+0x38`); all streams are packed after the last 224-byte entry | solved |
| `0x0E` | uint16 | draw stream offset, flags bank | solved |
| `0x10` | uint16×3 | **draw request count per LOD row** (= rendered submeshes at that LOD) | solved |
| `0x16` | uint16 | draw request count, flags bank | solved |
| `0x18` | float | **per-action uniform model scale**, copied into the entity's scale at spawn. `1.0` in 1061/1066 models; real users: `n1168` (0.5/2.0/3.0), `n1021`/`n1209` (0.91/1.21), `n1195`, `m1069` — a size variant is an ACTION of the model, not a spawn parameter | solved |
| `0x1C` | uint8 | effect item count, flags bank | solved |
| `0x20` | uint8[32]×3 | effect item index lists per LOD row (`0xFF`-padded) | solved |
| `0x80` | uint8[32] | effect item index list, flags bank | solved |

The **LOD row** (0-2) is selected by the entity's LOD byte; the **flags bank**
is the 4th bank, used only for HD close-up parts (below).

## Who selects the action and the color variant

Authored **per spawn**, never picked by runtime logic: the area file's Units
row carries "Model Variation" (→ action id, defaults to `1`; every party
character ships a single action id 1) and "Model Color Variation" (→ table-B
row). Both are re-applied at every animation rebind. Hero outfit changes are
separate model ids, not `@FOR` variants; the multi-outfit mechanism belongs to
the NPC/villager class of models. Adding outfits = adding actions.

## Flags bank = the HD close-up draw bank

Populated in **exactly the 132 HD close-up part models** (`h<id>_XY`) and in
no other model. During close-ups the engine renders the parent body through
the normal LOD rows, then the part through its flags bank. The bank stream is
the full close-up composition (e.g. `hc1004_01`: 51 bank draws vs 10 LOD-0
draws) and its `(key_a, key_b)` keys are **bijective with the part's mesh
segments** — the authoritative per-segment texture binding for HD parts.

## Draw stream record (one per rendered submesh)

| Format | Size | Layout |
|--------|------|--------|
| 1 | 2 bytes | `byte0 = key_a (5 bits) \| key_b << 5` · `byte1 = pair_idx (4 bits) \| pair_idx2 << 4` |
| 2 | 3 bytes | `key_a` byte · `key_b` byte · `pair_idx \| pair_idx2 << 4` |
| 3 | 4 bytes | `key_a` · `key_b` · `pair_idx` · `pair_idx2` (full bytes) |

- **`(key_a, key_b)` = the `(m_shapeIndex, m_gatherIndex)` fields of the
  PC mesh's `PMeshSegment` records** — exact bijection verified on models of
  every category. On the PS2 side `key_a` = the `@FDM` LOD segment index and
  `key_b` = the index into that segment's level-2 pointer table
  ([`fdm.md`](fdm.md)): one draw request per pointer, which is how one
  segment binds two different sheets (g0036, 6 segments) and how a duplicated
  outfit copy repeats a `key_a` with `key_b = 1` (c1044).
- `pair_idx` resolves through table B into the `(slot, clut)` of the draw.
  `pair_idx2` is the alternate pair, used only by **render types 2/5**
  (reflection / refraction segments, [`fdm.md`](fdm.md)): on those draws the
  game's request builder **swaps the two pairs**, so the file's alternate
  pair becomes the visible diffuse and the file's primary pair becomes the
  sphere map of the reflection layer. On every other draw both pairs are
  equal and only `pair_idx` matters.
- A submesh not listed in the active action's stream is **not drawn** — an
  action is a full outfit assembly (subset of segments + their textures).

## The stream order is the draw order

The game emits one draw request per stream record in stream order and
submits them in that order; the PC's character color passes are depth-tested
`LESS_EQUAL` **without depth write** (the depth pre-pass carries the write),
so the **last-submitted segment wins depth ties**. Files are authored around
this: `hc1004_02`'s flags bank draws the teeth before the jaw and lips, and the
lips repaint over the teeth along the near-coplanar seam — a closed close-up
mouth stays clean because of the order, not because of depth. A renderer that
sorts opaque segments by distance inverts it (teeth drawn last = dotted
artifacts on closed mouths, flicker on models that paint one surface twice
such as n1213). Parity = replay the stream order as the submission order.

## Unreferenced "+2000" detail sheets

34 models (the 12 party members/guests and 22 story NPCs) ship 1-7 extra
high-detail texture sheets whose `@FTE` UID is stamped with a phantom model
number = host + 2000 (`c1004` → `c3004`). No draw stream, LOD row, flags
bank, texanim or preload list references them (identical in the 2005 demo) —
leftovers of a cut close-up system. The table-B pairs exist, so repointing a
draw record's `pair_idx` to them re-activates free texture slots for
retextures.

## Cross-chunk references

- `key_a`/`key_b` index the material/effect record tables of **this model's
  `@FDM`** ([`fdm.md`](fdm.md)) — mixing models crashes the renderer.
- `slot_selector` resolves through **this model's `@FTE`** (positional
  descriptor index); `clut` through its `@FCT`.

## Tools

`dump_cm_for_table.py` — header, table B per variant, selector → slot
resolution, every action's draw streams with match keys and per-draw
`(slot, clut)`.
