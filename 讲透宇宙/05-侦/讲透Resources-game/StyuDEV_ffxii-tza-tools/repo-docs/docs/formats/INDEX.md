# FFXII TZA file formats — chunk spec sheets

One spec sheet per chunk format, with every known field: name, offset, type,
description and a status per field or section (`solved` / `partial` /
`not reversed`). Written to be referenced directly by tools (and by AI
assistants helping modders) — if a field is not listed here, it has not been
reversed yet. Unconfirmed interpretations are explicitly marked.

**New here?** Read [`../character-animations.md`](../character-animations.md)
first: it explains the same things in plain language. Each sheet below also
opens with an "In plain words" paragraph before the tables.

Everything below was reverse-engineered from the PC binary and validated
offline against **every** matching file in the game archive (3164 `.ca` +
1066 `.cm`), plus in-game tests for the runtime claims. Each sheet carries a
`Validated on:` line with the exact file count behind its claims. Where the
PS2 behaviour is stated, it was read in the 2005 demo-disc PS2 executable.

## The container

`.ca` (character animation) and `.cm` (character model) files share one
container format:

![The @FRP container](../img/frp-container.svg)

- [`frp-container.md`](frp-container.md) — the `@FRP` root header, chunk
  offset table, and the common 48-byte sub-chunk header.

## Which chunk lives where

![The chunks of a .cm and of a .ca](../img/ca-vs-cm.svg)

Memory aid: chunks whose name starts with `@FM` (M for Motion) are animation
data and live in `.ca`; everything else is model data and lives in `.cm`.

### Chunks found in `.ca` files (animations)

| Spec | Chunk | Role | Status |
|------|-------|------|--------|
| [`fmc.md`](fmc.md) | `@FMC` | motion command script (sounds, VFX triggers, motion chaining, transitions, locomotion selector) | solved |
| [`fmn.md`](fmn.md) | `@FMN` | motion record (length, track table, constant-channel pool) | solved |
| [`fmw.md`](fmw.md) | `@FMW` | quantized keyframe curves (the actual animation data) | solved |
| [`frm.md`](frm.md) | `@FRM` | per-file manifest, always the last chunk | solved (blend-curve bank = dead data on PC) |

Every `.ca` is a set of `{@FMC, @FMN, @FMW}` triples (one per motion) plus
exactly one `@FRM`.

### Chunks found in `.cm` files (models)

| Spec | Chunk | Role | Status |
|------|-------|------|--------|
| [`fcp.md`](fcp.md) | `@FCP` | entity parameter block (stats, attach points, sway physics, texture animations, weapon trails, camera framing boxes) | solved |
| [`ftr.md`](ftr.md) | `@FTR` | the skeleton (bones, bind pose) | solved |
| [`fdm.md`](fdm.md) | `@FDM` | the complete PS2 mesh + the material/effect record tables the PC still reads (per-segment alpha reference, GS blend equation, draw order) | solved (one PS2-era culling question open) |
| [`for.md`](for.md) | `@FOR` | action table: which submeshes are drawn, in which order, with which texture variant | solved |
| [`fte.md`](fte.md) | `@FTE` | PS2 texture upload table + swizzled pixels (slots are positional) | solved |
| [`fct.md`](fct.md) | `@FCT` | palette (CLUT) upload table, 4 status rows | solved |
| [`fef.md`](fef.md) | `@FEF` | embedded effect image (gadgets); on PC a converted companion file is bound instead | container solved, `.efx` internals out of scope |

45 prop models (16 treasure chests, 29 firearms) also embed
`@FMC`/`@FMN`/`@FMW` motion chunks inside the `.cm` — the same specs apply.

## How to read a sheet

- Offsets are counted from the **start of the chunk** (the `@Fxx` magic)
  unless the sheet says otherwise. `+0x30` is therefore the first payload
  byte, right after the 48-byte chunk header.
- `u8` / `u16` / `u32` = unsigned integers of 1 / 2 / 4 bytes, little-endian.
  `s16` = signed 16-bit. `float` = 32-bit IEEE.
- Status per field: **solved** = layout and meaning read in the game code and
  checked on the whole corpus; **partial** = layout known, meaning not
  pinned; **not reversed** = bytes exist, nothing more is claimed.
- "No PC reader" means the PC executable never reads the field (it is
  PS2-era data). Editing such a field does nothing in the PC game.

## Glossary (PS2 words you will meet in the `.cm` sheets)

| Term | Meaning |
|------|---------|
| **GS** | the PlayStation 2 graphics chip ("Graphics Synthesizer"). Textures and palettes in the `.cm` are stored the way the GS wanted them in its video memory |
| **VIF / VU1** | the PS2 units that unpack and transform vertices. The `@FDM` mesh is stored as the packets the PS2 fed them |
| **swizzle** | the GS stored texture pixels in a scrambled block order for speed. "Deswizzle" = put them back in row order |
| **PSMT8 / PSMT4** | GS pixel formats: 8-bit or 4-bit indices into a palette (256 or 16 colours) |
| **PSMCT32** | the GS 32-bit RGBA format; indexed textures were uploaded through it, which is why their raw bytes look "2× wide, ½ high" |
| **CLUT** | a colour palette ("colour look-up table"). One `.cm` texture can have several palettes = several colour variants of the same art |
| **AREF / alpha test** | the alpha threshold a pixel must pass. On PS2 a failing pixel was still drawn, only without depth; this matters for translucent fur and veils |
| **slot** | the number of a texture inside one model (`tex_0`, `tex_1`…). The `@FOR` outfit table names textures by slot |
| **LOD** | level of detail: up to three versions of the mesh, from full detail to far away |
| **12.4 fixed point** | UV coordinates stored as integers with 4 fractional bits (divide by 16), on a 256-unit grid (so divide by 4096 for 0..1) |
| **quadword (qwc)** | 16 bytes, the PS2's DMA unit; sizes in the `@FDM` are counted in quadwords |

## Cross-chunk hazards (read before swapping sections between models)

| If you replace… | …you must also replace | Why |
|-----------------|------------------------|-----|
| `@FOR` | `@FDM` (same donor) | `@FOR` draw-stream keys index the donor's `@FDM` record tables (`key_a` = segment, `key_b` = record pointer) — mismatch = renderer crash |
| one motion's `@FMC` | its `@FMN` and `@FMW` | curve indexes and bone references are per-motion and per-skeleton |
| `@FTR` (skeleton) | every `@FMN`/`@FMW` + `@FCP` attach/anchor/sway tables | all of them store bone references into that skeleton |
| `@FTE` | `@FCT` and the `@FOR` table B | slots (positional descriptor index), UIDs and cluts are one system |
| `@FEF` (on PC) | the companion `effect_finish/jp/chara/h<NNNN>.efx` | the PC binds the companion, not the chunk |

`frp_tool.py pack` warns about the first two.

## Rendering facts that tools must honour

- The alpha-test reference is **per segment** (`@FDM` level-1 bits 1-7), and
  the PS2 test was `GREATER AREF` with `AFAIL = FB_ONLY`: failing texels
  still draw blended, they only lose their depth write ([`fdm.md`](fdm.md)).
- The `@FOR` draw-stream order is the submission order, and the last
  submitted segment wins depth ties ([`for.md`](for.md)).
- Reflection segments (render types 2/5) draw two colour layers: the
  alternate `(slot, clut)` pair is the visible diffuse, the primary pair is
  the sphere map of the reflection layer ([`for.md`](for.md)).
- Nine models carry a TZA-rewritten `@FDM` whose UV V axis follows the PC
  (top-origin) convention instead of the era (bottom-origin) one
  ([`fdm.md`](fdm.md)).
