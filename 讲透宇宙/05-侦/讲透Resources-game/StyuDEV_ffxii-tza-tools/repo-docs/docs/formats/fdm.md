# `@FDM` — the PS2 mesh (VIF display lists) + material/effect record tables

**In plain words:** the 3D mesh exactly as the PS2 stored it, plus a few small tables the PC version still reads to draw the model. The PC's HD mesh reuses these very vertices.

> Status: **solved** — the chunk is the complete PS2-era mesh (positions,
> normals, UVs, vertex colors, skin weights, triangle strips). Decoded and
> validated on all 1045 carrier files with 0 errors (26 373 blocks, 927 081
> vertices, 809 521 triangles), and proven numerically against the PC data.
> Every field the PC still reads is identified; the one remaining open
> question is a PS2-era rendering detail (see "Winding and faces").
>
> Validated on: 1045/1045 carrier `.cm` files (whole-corpus sweep, 0 errors).

Present in 1045/1066 `.cm` (up to ~92 KB). Two facts that matter:

1. **TZA's DX11 meshes reuse these PS2 vertices.** The PC `.dae.phyre`
   positions are the bit-identical floats carried over from this payload
   (Vaan: nearest-neighbour distance 0.0; 940/944 LOD0 triangles verbatim;
   UVs at the 12.4 fixed-point quantum; 99.5 % identical skin pairs;
   1743/1743 vertex colors). The remaster retouched a handful of segments.
2. **The PC still reads the level-1/level-2 metadata** of this tree as its
   "material / effect record tables" — that is what makes `@FDM`
   load-bearing, and what crashes the game when mixed with a foreign `@FOR`.

## Header (offsets from chunk start)

| Offset | Type | Description | Status |
|--------|------|-------------|--------|
| `0x30` | u16 | `lod_count` — 1..3 (census: 730 / 179 / 136). Characters carry 3; LOD0 = full detail | solved |
| `0x32` | u16 | `section_data_offset` — always `0x50` | solved |
| `0x34` | u32[lod_count] | **byte offset** of each LOD's section | solved |
| `0x50` | u32 | `id_table_count` | solved |
| `0x54` | u32[count] | `id_table` — build-time global sequential resource ids, chained across files (Vaan ends at 109, the next model starts at 110). Nothing in the mesh indexes it, no PC reader; not needed for extraction | solved (no reader) |

**LOD section**: `u32 segment_count` + `u16 level1_off[segment_count]`
(Vaan: 24 LOD0 / 23 LOD1 / 2 LOD2 segments).

## Level-1 entry (16 bytes) — one per draw segment (the "material record")

| Offset | Type | Description | Status |
|--------|------|-------------|--------|
| `+0x0` | u16 | level-2 record count | solved |
| `+0x2` | u16 | flags (0, 1, `0xFF`, `0xFFFF`, `0x101` observed) | partial (values observed, bits not decomposed) |
| `+0x4` | u32 | packed: **bit 0 = draw the segment a second time mirrored in X** (symmetric models ship only their +X half + center geometry) · **bits 1-7 = material alpha on the GS 0..128 scale** = the PS2 alpha-test reference (AREF), recycled on PC as the material's `AlphaThreshold = value/128` (96 = 0.75 on 99.6 % of segments; 16 on m1027/m1053/m1086; 115 on t0018/t0019 — the familiar low byte `0xC1` = mirror + alpha 96) · bits 8-17 = `bone_a`, bits 18-27 = `bone_b` (`0x3FF` = none) — the bone pair the PC reads for bone blend weights · bits 28/29 = flags copied into the render command | solved |
| `+0x8` | u32 | 0 | solved |
| `+0xC` | u16[count] | pointers to the segment's level-2 record(s). **The index into this table is the `key_b` of the `@FOR` draw-stream record** ([`for.md`](for.md)): one draw request per pointer, so a segment with two level-2 records can bind two different texture sheets (g0036 binds chain 0 to sheet 0 and chain 1 to sheet 1 on 6 segments). Verified against the PC export on 7 531/7 533 primitives | solved |

**The alpha reference is per segment.** A tool that converts the mesh must
read the threshold from bits 1-7 of each segment's packed dword; a single
hardcoded value (0.75) is wrong on the low-threshold monsters (m1027, m1053,
m1086) and on the two treasure props.

**How the PS2 applied it (read in the demo-disc PS2 executable).** The
per-draw GS register builder writes `TEST = ATE=1, ATST=GREATER, AREF=alpha,
AFAIL=FB_ONLY`. A texel that fails the alpha test is therefore **still drawn,
blended, into the frame buffer — it only loses its depth write**. This is the
rule behind the correct offline rendering of this mesh: a segment whose sheet
holds authored mid alpha must be blended (with the threshold used for the
depth pre-pass only), never hard-masked at the threshold. A hard mask at AREF
paints the translucent veils opaque (wolf fur at AREF 96, fin veils at
AREF 16). Footprints that are all-opaque or strictly binary render the same
either way.

## Level-2 record — the "effect record" header (byte-exact on 16 002/16 002 headers)

One header per level-1 pointer; it owns `sub_count` level-3 sub-records (one
per VIF submesh block). The PC's draw loop reads exactly
`sub = fdm + u16[fdm + u16[hdr+4] + 2·i]`, `i < u16[hdr+6]`.

| Offset | Type | Description | Status |
|--------|------|-------------|--------|
| `+0x0` | u8 | flags — bit 0: parameter pairs present at `+0xC` (always set); bits 1-2: one optional u16 field each after the pairs (small ints 0-9) | partial (optional u16 semantics open) |
| `+0x1` | u8 | 0 | solved |
| `+0x2` | u8 | parameter-pair count — `1` game-wide (garbage here = the model-swap crash below) | solved |
| `+0x3` | u8 | 1 or 0 | partial (meaning open) |
| `+0x4` | u16 | chunk-relative offset of the **sub-record offset list** | solved |
| `+0x6` | u16 | `sub_count` — number of sub-records (= the segment's VIF block count; `0` = segment not drawn) | solved |
| `+0x8` | u32 | 0 (runtime pointer slot) | solved |
| `+0xC` | (u8,u8) × count | **the GS `ALPHA` register payload of the segment**: byte 0 = blend-equation byte, byte 1 = FIX value. `(0x44, 0)` on 9932/9936 first records = the standard `(Cs − Cd) × As + Cd`. The four exceptions are all in n1020: `(0x42, 0x80)` = subtractive `Cd − Cs × As` (keys 7 / 25), `(0x48, 0x80)` = additive `Cs × As + Cd` (keys 9 / 27); 25 and 27 are drawn by no action. **PS2-only fact:** the PC copies the pair verbatim into a VIF1/GIF packet that lands in an emulated PS2 scratchpad which nothing reads back; the PC blend of a character draw is the fixed `ChrOpaque*` technique chosen from the render type (no additive variant exists on PC). Confirmed by reading the PC packet builder end to end and by zeroing the emulated page live | solved |
| `[+0x4]` | u16 × `sub_count` | sub-record offsets; the sub-records pack consecutively at a fixed `0x1C` spacing | solved |

**Use the explicit offset list** (`+0x4` / `+0x6`) to assign sub-records to
segments — a positional heuristic mis-owned 14 models (b0004-b0007, several
monsters and espers).

## Level-3 sub-record (0x1C bytes) — one per VIF submesh block

| Offset | Type | Description | Status |
|--------|------|-------------|--------|
| `+0x00` | u32 | `vif_off` — byte offset of the submesh VIF block | solved |
| `+0x04` | u32 | `bone_list_off` — `u16[bone_count]`, values = **`@FTR` skeleton block-order indices** | solved |
| `+0x08` | u32 | `qwc` — block size in quadwords: block = `[vif_off, vif_off + 16·qwc)`. The blocks of all LODs tile the mesh region exactly | solved |
| `+0x0C` | u8 | `vu_base` — low byte of the VU quadword address the vertex streams unpack to (truncated ≥ `0x100`; anchor on the first UNPACK's address instead) | solved |
| `+0x0D` | u8 | `0xE0` | solved (constant) |
| `+0x0E`..`+0x13` | — | not decoded (VU sub-table addresses by the look of them; not needed for extraction) | not reversed |
| `+0x14` | u16, u16 | `color_count`, `uv_count` | solved |
| `+0x18` | u8 | `bone_count` | solved |
| `+0x19` | u8 | **`render_type << 4 \| (influences − 1)`**. High nibble = the segment's render type, what the PC uses to pick its technique: `0` plain opaque (22 760 blocks), `1` alpha-test clip (3126 — e.g. eyes/lashes), `2` reflection/env shells (484 — flans, shells, miasma), `5` clip + refract (3). Every color pass of the character shader family blends behind a depth-prime pass; Clip types add the alpha-threshold discard | solved |
| `+0x1A` | u8 × 2 | `vert_count`, `corner_count` | solved |

**Reflection types (2 and 5) draw two color layers.** The PC technique
(`ChrOpaqueReflection`) stacks a second blended color pass that samples a
sphere map. In `@FOR` terms ([`for.md`](for.md)): the draw's **alternate**
`(slot, clut)` pair is the visible diffuse, the draw's **primary** pair is the
sphere map of the reflection layer. Where the layer's texel footprint is
fully opaque the surface is opaque whatever the diffuse sheet's alpha says. A
zero-alpha texel on such a diffuse is the layer's punch-through, not a hole
in the world (Orthros/Foobar sparkle spots): the sphere map already on screen
shows through.

## VIF block layout (one vertex batch per block)

Plain VIFcode (`[IMM:16][NUM:8][CMD:8]` little-endian dwords). Interleaved
vertex streams under `STCYCL CL=4 WL=1` (each vertex owns 4 consecutive VU
quadwords), then per-corner tables under `STCYCL CL=1 WL=1`:

| VU slot / table | UNPACK | Content |
|---|---|---|
| base+0 (stride 4) | `V3-32` × verts | positions, float3, **model space** (bind pose) |
| base+1 | `V4-16` × verts | unit normals, s16/32768, w = 0 |
| base+2 | `S-8`/`V2-8`/`V3-8`/`V4-8` × verts (unsigned) | bone refs, one per influence; value = VU matrix quadword offset = **4 × slot**, slot indexes `bone_list` |
| base+3 | `S-32`/`V2-32`/`V3-32`/`V4-32` × verts | skin weights, float, sum = 1.0 |
| colors | `S-8` × color_count (+ overlapping `S-8` m=1 pass, alpha `0x80`) **or** `V4-8` × color_count | vertex colors: greyscale (+ alpha overlay) or RGBA; 128 ≈ 1.0 (the PC stores byte/255 and multiplies ×2 in the shader). The alpha byte is a real per-vertex alpha (`0x80` = opaque); a few models author fades below it (c1004: 24 of 1166 vertices) |
| UVs | `V2-16` × uv_count (unsigned) | **12.4 fixed point on a virtual 256-unit grid** — normalized UV = `raw / 4096` whatever the texture's pixel size. V origin: see "UV V convention" below |
| strip | `V3-8` × corner_count + overlapping `S-16` m=1 pass | the tristrip corner table: `(vert_index × 2, color_index, uv_index)` per corner; the s16 overlay's bit 15 = **ADC flag** (vertex kicks but draws no triangle — set on the first 2 corners of each strip and on stitch jumps) |

Triangle unroll: every ADC-clear corner `k ≥ 2` emits `(k−2, k−1, k)`.

No `STMASK`/`STROW`/`STCOL`/`MSCAL` ships in the files (the game's static VU
setup provides mask state).

### UV V convention

The PS2-era files author V with the origin at the **bottom** (PC glTF
`v = 1 − raw/4096`; the PC textures are V-flipped relative to the PS2
sheets). **Exception: the TZA build rewrote the `@FDM` (and `@FTR`) of a few
models while keeping the era `@FTE` sheet**, and those rewritten meshes store
V with the origin at the **top** (the PC convention). Proven on m1053 by a
diff against the 2005 demo disc (`@FTE` byte-identical, `@FDM`/`@FTR`
rewritten). Exactly 9 models are affected: m1027, m1053, m1086, n1034, t0018,
t0019, hn1085_01, hn1085_02, hn1085_03. Decoding them under the era
convention lands every UV island on the wrong sheet row (patchwork bodies).
Detection, when a PC export of the same model is available: join vertices by
position (they are bit-identical), count the vertices whose fractional UVs
agree with a V flip versus without — the two populations separate completely.
`dump_cm_mesh.py --pc-ref` does this and samples the era sheet with `1 − v`
on the affected models.

### Winding and faces

The strip winding carries no face information: raw parity agrees with the
authored normals on only 31-62 % of the triangles of every segment (the GS
cannot cull). Two authored patterns matter for any renderer that culls:

- **Twin-face sheets**: a flat surface stored as two primitives whose
  triangles sit at identical positions with exactly opposite normals, one
  texture art per side (g0079 fallen petals, m1070 canopy sheets, m1015 belly
  fringes, n1185 fur). Drawn double-sided, both arts stack and the composite
  flips when the camera crosses the plane. Detection is measurable: a
  primitive with more than 0.3 of its triangles having a same-position,
  opposite-normal twin in another primitive must render single-sided.
- **Clip segments on PC** are culled FRONT through the `ChrOpaqueClip`
  technique (on all 17 character shader variants), while plain segments are
  double-sided on 13 of the 17 variants and single-sided on 4; the variant is
  chosen per material, so one model mixes both. An exporter that wants PC
  parity has to take the face per segment from the PC data.

Whether the original PS2 VU1 program culled these cards is an **open
question** (a PCSX2 capture would settle it); the exporter's choice is a named
approximation of the PC behaviour.

## Draw order

The `@FOR` draw stream order is the submission order, and the PC color
passes write no depth (the depth pre-pass does), so the **last-submitted
segment wins depth ties**. Models are authored around this (close-up teeth
drawn before lips). A renderer that sorts opaques by distance breaks it;
replay the stream order ([`for.md`](for.md)).

## ⚠️ The model-swap crash

The draw stream keys of a model's `@FOR` index **this specific `@FDM`**. If
one model's `@FOR` keys index another model's `@FDM`, the lookups land on
arbitrary bytes and produce garbage records (pair counts of 68-255, loop
bounds up to 65535) → **access violation in the renderer**. Statically proven
and reproduced in-game.

Rule: **`@FOR` and `@FDM` travel together.** Replace both from the same donor
model, never just one.

## Cross-chunk references

- `@FOR` stream `key_a` = LOD segment index here, `key_b` = index into the
  segment's level-2 pointer table ([`for.md`](for.md)).
- `bone_list` values are `@FTR` block-order indices ([`ftr.md`](ftr.md)).
- The alpha reference (bits 1-7) and the render type (sub-record `+0x19`)
  decide how the `@FTE`/`@FCT` sheets of the draw are composited
  ([`fte.md`](fte.md), [`fct.md`](fct.md)).

## Tools

`dump_cm_mesh.py` — `--stats`, `--check` (full validations), `--sweep` (a
whole directory), `--obj` / `--glb` per LOD with the mirror pass baked,
triangles re-oriented, bind skeleton + skinning, vertex colors and the PS2
textures of the active `@FOR` action embedded (`--no-mirror`, `--no-skin`,
`--no-tex`, `--action N`, `--pc-ref` to borrow exact material names, the UV
V convention and the clip-segment faces from a PC export).
