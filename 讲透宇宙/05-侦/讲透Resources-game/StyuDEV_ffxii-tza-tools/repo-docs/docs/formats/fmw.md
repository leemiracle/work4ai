# `@FMW` — quantized keyframe curves

**In plain words:** the actual animation data: compressed lists of (time, value) points for every animated bone channel. The game draws straight lines between the points.

> Status: **solved** — decoder validated on the entire game (3164 files,
> 18 302 motions, 1 516 892 curves, 58.1 M keyframes, 0 errors), the
> re-encoder round-trips bit-exact on every file, and every remaining header
> field is resolved (whole-game sweep).
>
> Validated on: 3164/3164 `.ca` files (18 302 motions, 1 516 892 curves).

One `@FMW` per motion, paired with the `@FMC`/`@FMN` of the same name. This
chunk holds the actual animation data: quantized, run-length-encoded keyframe
curves. Curves are addressed by index from the sibling `@FMN`'s track table
([`fmn.md`](fmn.md)), which also says which bone/channel each curve drives.

Interpolation between keyframes is **linear** (piecewise-linear curves).

![A curve: keyframes, straight lines, one bone channel](../img/anim-curve.svg)

## Chunk header (beyond the common 48 bytes)

| Offset | Type | Description |
|--------|------|-------------|
| `0x0C` | uint32 | curve count (`sub_count`) |
| `0x30` | uint32 | **sample pool base** — chunk-relative offset of the quantized sample bytes |
| `0x34` | uint32 | **format selector**: `1` = block format (compact), anything else = curve format |
| `0x40` | u32[] / u16[] | **curve offset table** — one entry per curve: dwords (curve format) or words (block format); `chunk + table[i]` = curve entry `i` |

Game-wide: 17 575 motions use the block format, 727 the curve format.

## The two streams of every curve

Each curve stores two parallel streams, both split into *components*
(segments) with their own descriptors:

1. **Keyframe times** — integer deltas, cumulative:
   `t[k] = t[k-1] + delta[k]`, with `t[0] = 0` (the first stored delta is
   always 0 on disk and skipped by the game).
2. **Keyframe values** — quantized floats: first sample of a component
   decodes as `seed + sample × scale`; every following sample is a cumulative
   delta `v[k] = v[k-1] + sample × scale`. Component boundaries reset the
   base to the new component's `seed`.

Time components and value components sum to the same total keyframe count.

## Curve entry — curve format (selector ≠ 1)

| Offset | Type | Description |
|--------|------|-------------|
| `0x0` | uint32 | high bit = extended layout · **low 31 bits = motion duration in frames** (= last keyframe time + 1, exact on all 70 435 entries) |
| `0x4` | uint32 | `n_time` — number of 8-byte time descriptors |
| `0x8` | uint32 | `n_val` — number of 16-byte value descriptors |
| `0xC` | uint32 | `n_ext` — only if extended: count of 28-byte extension records at `+0x10` (always `1` in game data) |
| — | — | time table at `+0xC` (plain) or `+0x10 + 0x1C·n_ext` (extended); value table immediately after (`+ 8·n_time`) |

- time descriptor (8 bytes): `{u32 pool_offset, u16 reserved (0 game-wide, never read), u16 keyframe_count}`
- value descriptor (16 bytes): `{u32 pool_offset, u16 reserved (0 game-wide), u16 keyframe_count, float seed, float scale}`
- extension record (28 bytes, 19 673 occurrences, only on single-component
  curves): `{u32 anchor_frame; float anchor_value = the curve linearly
  sampled at that frame (exact 19 673/19 673); u32 ×2 duplicated dword
  (high u16 ≈ index of the keyframe after the anchor); u32 small count;
  2 × packed u16-pair dwords, unmapped}`. **The runtime skips the whole
  table** — authoring metadata, safe to strip or ignore when writing `.ca`
  files.

## Curve entry — block format (selector == 1)

| Offset | Type | Description |
|--------|------|-------------|
| `0x0` | uint8 | **motion duration in frames** (= last keyframe time + 1, exact on all 1 446 457 entries; the block format is only used when the duration fits a byte) |
| `0x1` | uint8 | `n_time` — number of 4-byte time descriptors |
| `0x2` | uint8 | `n_val` — number of 12-byte value descriptors |
| `0x3` | uint8 | padding, `0` game-wide |
| `0x4` | — | time table (4-byte descriptors), then value table (12-byte descriptors) |

- time descriptor (4 bytes): one dword — bits 0-16 = pool offset · bits 17-23
  reserved (`0` game-wide, masked out by the runtime) · bits 24-31 = keyframe count
- value descriptor (12 bytes): `{dword (bits 0-16 pool offset · bits 17-23 reserved · bits 24-31 keyframe count), float seed, float scale}`

## Sample pool — run-length encoding

Pool offsets are relative to `chunk + sample_pool_base`. Each component's
samples are a sequence of runs; each run = **1 header byte** + its stored
samples:

| Header bits | Meaning |
|-------------|---------|
| 0-5 | run length |
| 6 | constant run — one stored sample repeated `length` times |
| 7 | samples are int16 little-endian (else signed int8) |

## Channel semantics (validated in Blender)

Channels 0-2 = rotation XYZ (euler radians, `R = Rz·Ry·Rx`), 3-5 = position
XYZ, 6-8 = scale XYZ. Values are the absolute local pose in the same
convention as the `.cm` bind pose. A channel that is not animated takes its
value from the `@FMN` constant pool — usually, not always, the bind pose
([`fmn.md`](fmn.md)).

**Locomotion motions are stored as chainable half-cycles**: `..._lN` /
`..._rN` name pairs (`rlx_walk_l1`/`rlx_walk_r2`, `rlx_run_l3`/`rlx_run_r4`,
`rlx_escape_l7`/`rlx_escape_r8`) each hold one stride (left / right foot); a
full gait cycle is `l` then `r` concatenated. Looping a single half gives a
limp. **Exception: `trn` pairs are not half-cycles** — `rlx_trn_l5` /
`rlx_trn_r6` are a left turn and a right turn, two opposite independent clips
(the root carries no rotation curves in either; the actual yaw is applied by
the engine at the model's turn rate from the `@FCP` stat table).

When the game switches between the two halves it applies a fixed 6-frame
crossfade (captured-pose slerp/lerp with linear alpha); merged-cycle exports
bake the same crossfade at both junctions to avoid a pop on hair/ponytails.

## Quick editing tip

`seed` and `scale` in the value descriptors are plain IEEE floats — you can
shift or amplify a whole curve by patching 4 bytes, without touching the
quantized samples (`patch_ca_curve.py` does exactly that). Zeroing `scale`
and setting `seed` to the final value freezes a curve at that value.

## Tools

- `decode_ca.py --curves [--motion NAME]` / `--validate-curves`
- `encode_ca.py` — bit-exact re-encoder (both entry formats, RLE writer,
  keyframe overrides for custom animations)
- `export_ca_gltf.py` — `.ca` → `.glb`, one animation per motion
- `patch_ca_curve.py` — in-place `seed`/`scale` patcher
