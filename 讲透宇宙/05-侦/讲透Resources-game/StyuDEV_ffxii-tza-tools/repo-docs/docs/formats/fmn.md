# `@FMN` — motion record

**In plain words:** the table of contents of one motion. For each bone it says which channels move (and where their curves are in `@FMW`) and, for the channels that do not move, the fixed value to hold.

> Status: **solved** — every field the game reads is mapped, and the trailing
> block (the last unknown region of the `.ca` format) is decoded: it is the
> constant-channel value pool. Verified on all 18 303 `@FMN` chunks game-wide
> (0 violations).
>
> Validated on: 3164/3164 `.ca` files (18 303 chunks).

One `@FMN` per motion, paired with the `@FMC` and `@FMW` of the same name.
The game consumes this chunk *whole* as the runtime "motion record": motion
length, per-motion parameters, the **track table** that maps each bone to
its animation curves in the sibling `@FMW`, and the **constant pool** that
holds the value of every channel the motion does not animate.

## Chunk header

| Field | Value |
|-------|-------|
| `version_or_flags` | packed flags, not a version. Two values game-wide: `0x02001111` (13 966 chunks) and `0x02001011` (4 337). Bits 0-1 = record mode (`1` = motion record), bits 4-5 = setup kind (`1` = full channel setup), bit 12 = track table at `+0xF0`, bits 24-25 = target-apply gate (`2` = apply channel targets). Bit 8 (the difference between the two values) has no runtime reader — an authoring-tool flag |
| `sub_count` | number of track entries (≈ the skeleton's animated bone count, typically 38-40 for humanoids) |
| `chunk_name` | the motion name (same as the sibling `@FMC`/`@FMW`) |

## Payload fields (offsets from chunk start)

| Offset | Type | Description |
|--------|------|-------------|
| `0x50` | uint16 | **motion length in frames** — drives end-of-animation / loop-restart logic; also the loop modulus `phase = time mod length` of the curve sampler |
| `0x54` | uint32 | **chunk-relative end offset of the track table, rounded up to 4** = the start of the constant pool below. Every shipped file is non-zero here, i.e. the track table is always DENSE (the sparse branch of the engine never runs on game data) |
| `0x5C` | uint8 | bit 0 mirrored into a runtime scene flag |
| `0x60`/`0x64` | float | UV target (U, V) |
| `0x68`/`0x6C` | float | position target pair |
| `0x70` | array | parameter array copied verbatim to the animation channel |
| `0xA0`/`0xA4` | float | light position |
| `0xA8` | uint32 | light parameter |
| `0xEE` | uint8 | bit 7 = mirror flag · bits 0-2 = blend channel index |
| `0xF0` | — | **track table** (for the standard flag values; the engine derives the start from the flags) |
| `[0x54]` | float[] | **constant-channel value pool**, to the chunk end |

A twin field block exists at `0x30`-`0x40` + `0xBE` for "mode 0" records
(bare assets rather than `@FMN` chunks) — it never occurs in game data.

## Track table

`sub_count` variable-stride entries, one per animated bone:

| Offset | Type | Description |
|--------|------|-------------|
| `0x0` | uint16 | **bone reference** (resolved against the skeleton) |
| `0x2` | uint16 | bits 0-8 = **channel mask** — which of the 9 channels are animated · bits 9-14 = entry stride in bytes |
| `0x4` | uint16[9] | one word per channel (dense, all 9): **bit 15 clear → curve index into the sibling `@FMW`** (channel animated); **bit 15 set → low 15 bits index the constant pool** (channel constant for the whole motion). Masked channels always carry a curve index, unmasked channels always carry a pool reference — exact on all 18 303 chunks |

### The 9 channels (validated in Blender)

| Channels | Meaning |
|----------|---------|
| 0-2 | rotation X, Y, Z — euler radians, applied as `R = Rz·Ry·Rx` |
| 3-5 | translation X, Y, Z |
| 6-8 | scale X, Y, Z (rarely animated) |

## The constant pool

The region `[+0x54 value .. chunk end]` is a flat `f32[]` pool. The dense
track-table words with bit 15 set reference it (`pool[word & 0x7FFF]`). The
pool is exactly sized on every chunk (every float is referenced, nothing else
lives there). The leading `{0.0, 1.0}` is not a header: entries 0 and 1 are
the two most common constants (rest rotation/translation, unit scale),
deduplicated first by the authoring tool — do not assume fixed leading values.

**Semantics.** Curve samples and pool constants are the same thing: **absolute
local channel values** (euler radians / local translation / per-axis scale),
written through the same per-channel path. At clip entry the engine writes the
pool value of every non-animated channel as the motion's start pose. That pose
is **usually, but not always, the bind pose**: on Vaan's field set 6679/6884
constant channels match the `.cm` bind pose, the other 205 are deliberate
per-motion offsets (relaxed arms in `rlx_idle`, dormant squash on flans,
weapons raised from the ground on m1078). A viewer that falls back to the bind
pose for unanimated channels loses them.

Two consequences for tools:

- **Scale does not inherit.** The game's FK composes only rotation +
  translation down the hierarchy; a bone's scale never propagates to its
  children. Blender's default full inheritance lets a face-bone `scale 0.36`
  constant squash a whole child chain: set `inherit_scale = 'NONE'` on every
  bone (or compensate child offsets) when building a hierarchy that inherits.
- **`add_*` motions are DELTAS, not poses.** Their curves and constants are
  offsets over whatever base motion is playing (`add_h_dmg_f5` carries `0.0`
  everywhere, including bone-length translation channels). At runtime they
  play on an overlay track composed per bone as: rotation = base ∘ delta,
  translation = base + delta, scale = base × delta. Previewing an `add_*`
  standalone shows a collapsed pose by construction; the per-channel
  composition above is the faithful preview (not a transform-space blend).

The `CreateStartPoseDammyActFile*` motions (0 curves, all channels constant)
are pure pool poses — the authoring tool's baked start-pose snapshots.

## Cross-chunk references

- Curve indexes at track entry `+0x4` point into the **sibling `@FMW`** of
  the same motion — never valid against another motion's `@FMW`.
- Bone references must exist in the target skeleton (`@FTR` of the `.cm`);
  transplanting animations to a smaller rig requires masking missing bones.

## Tools

`decode_ca.py --curves` reports, per track, both the curve indexes and a
`constants` dict (channel → float) resolved from the pool.
