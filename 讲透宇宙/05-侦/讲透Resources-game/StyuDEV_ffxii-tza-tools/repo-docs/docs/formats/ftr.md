# `@FTR` — skeleton (transform tree)

**In plain words:** the skeleton: the list of bones, who is the parent of whom, and the rest pose of each bone.

> Status: **solved** — tree, bind pose (including the per-bone scale slot)
> and every flag bit decoded; validated in Blender and against the game
> (humanoid rigs rebuild correctly, chain-bone injection tested live).
>
> Validated on: 1066/1066 `.cm` files (headers and packed index tables);
> 11 243/11 243 bone flag fields (chain-successor bits).

Present in **all 1066 `.cm`**. The character's skeleton: one *bone block* per
bone (id, parent, flags, bind pose), a shared float pool for the bind-pose
values, and a packed index table to address the variable-size blocks.

## Chunk header

| Field | Value | Status |
|-------|-------|--------|
| `version_or_flags` | `2` in every observed `.cm` | solved |
| `sub_count` | **bone count** (41 for Vaan, 44 Penelo, 32 wolf, 13 flan). When `version_or_flags == 2` the count is ALSO stored as a word at `chunk + 0x30`, equal in every retail model — **the runtime bind/FK path iterates that copy**: write both when adding bones, or the extra bones never get world matrices | solved |

## Data region (offsets from chunk start)

| Offset | Type | Description | Status |
|--------|------|-------------|--------|
| `0x30` | uint16 | bone count (version-2 form) | solved |
| `0x34` | uint32 | offset → **shared float pool** (chunk-relative) | solved |
| `0x38` | uint16 | spare capacity of the runtime's tail-packed bindable-bone index list (0..896 shipped) — the runtime reserves `2 × (329 × bone_count + this)` bytes per frame | solved |
| `0x40` | uint32[bone_count] | **packed index table**: each dword = `{block_byte_offset:20 (bits 12-31), self_index:12 (bits 0-11)}` — block offset is chunk-relative; the self-index is redundant (always `0..count-1`) | solved |

## Bone block (variable size, addressed via the packed table)

| Offset | Type | Description | Status |
|--------|------|-------------|--------|
| `0x00` | uint32 | `id_parent_packed` — bits 0-11 = inline bone id (used when flags bit 30 clear) · bits 12-23 = **parent block index** (`0xFFF` = root) · bits 24-31 = always `0xFF` | solved |
| `0x04` | uint32 | `flags` — see table below | solved |
| `0x08` | uint16 | explicit bone id (used when flags bit 30 set — the dominant form in character files) | solved |
| tail | uint16[] | **bind pose as indices into the shared float pool**: 32 bytes = 16 indices (a full 4×4 bind matrix, read on the battle-frame path, identity fallback), then optional single indices gated by the presence bits below, in this order: position scalar, translation X/Y/Z, rotation X/Y/Z, uniform scale | solved |

### Flag bits

| Bit | Meaning | Status |
|-----|---------|--------|
| `0x100` | bindable (participates in bone-by-id binding; every block of every character file has it) | solved |
| bits 9-19 | **chain-successor bone id** (low 11 bits of a direct child's id — the next link of a hair strand or tail; `0x7FF` = none). Exact on all 11 243 fields game-wide; authored chain metadata, no runtime reader | solved (no reader) |
| bit 20 | never set | solved |
| `0x200000` | bind matrix present (the 32-byte / 16-index area) | solved |
| `0x400000` | position scalar present (≈ bone length) | solved |
| `0x800000` / `0x1000000` / `0x2000000` | translation X / Y / Z index present | solved |
| `0x4000000` / `0x8000000` / `0x10000000` | rotation X / Y / Z index present (euler radians, `Rz·Ry·Rx` order) | solved |
| `0x20000000` | **uniform bind SCALE present** (the 8th slot of the presence ladder; neutral `1.0`; real deviations e.g. m1265 Phoenix bone 9 = `1.371`; 1953 bones / 222 models) | solved |
| `0x40000000` | use explicit bone id at `+0x08` | solved |
| `0x80000000` | extra 2-byte skip in the tail layout | solved |

Missing components default to `0` (scale to `1`). The float pool is a flat
array of IEEE-754 floats (`pool_base + 4 × index`); shared values are
deduplicated (e.g. `pool[0] = 1.0`).

## Semantics

- The skeleton tree is walked by following `parent_block_idx` upward — it is
  a **block index**, not a bone id.
- Bind-pose translation + euler rotation are in the same convention as the
  animation curves ([`fmw.md`](fmw.md)); a curve channel that is not animated
  takes the `@FMN` constant instead ([`fmn.md`](fmn.md)).
- **A bone's scale does not propagate to its children** in the game's FK
  (rotation + translation only) — set `inherit_scale = 'NONE'` when
  rebuilding the rig in Blender.
- Bone *names* are not in this chunk — they come from the model's
  `.dae.phyre` scene nodes (`sNN_<name>`, where `NN` = the bone index).
- Skin weights in the `@FDM` mesh and `JOINTS_0` of the PC mesh both index
  bones by **block order** in this chunk.
- The TZA build **rewrote the `@FTR` (with the `@FDM`) of a few models**
  while keeping their era `@FTE` sheet — proven on m1053 by a diff against
  the 2005 demo disc. Same layout, different content; the list of affected
  models is in [`fdm.md`](fdm.md) (UV V convention).

## Cross-chunk references

- `@FMN` track entries reference these bones; animations built for a bigger
  rig must be masked down when applied to a smaller one.
- The `@FCP` attach, anchor and sway tables store indexes into this skeleton.

## Tools

`dump_cm_skeleton.py` (tree), `dump_cm_bindpose.py` (rest pose, including the
scale slot) — both implement this spec end-to-end. Community reports and the
`@FDM` decode both confirm the PS2-era `.cm` files share this layout.
