# `@FMC` — motion command script

**In plain words:** the script of one motion. Frame by frame it says "play this sound", "start this effect", "now switch to that motion". The bones themselves are moved by `@FMW`; this chunk is the stage directions.

> Status: **solved** — stream layout validated offline on all 31 942 `@FMC`
> chunks of the game's 3164 `.ca` files (112 005 streams, 438 561 groups,
> 1 712 307 commands, 0 errors, 0 unaccounted bytes). Every registered opcode
> is identified; operands are decoded for the ops listed below.
>
> Validated on: 3164/3164 `.ca` files (31 942 chunks).

One `@FMC` per motion/action. This is the *scripting* side of an animation:
frame-stamped commands that trigger footstep sounds, voice grunts, visual
effects, light animation, motion chaining and blend parameters while the
keyframe curves ([`fmw.md`](fmw.md)) drive the bones.

## Where `@FMC` chunks sit in a `.ca`

In full v1 animation sets, `@FMC` chunks occupy **semantic slot indexes
0..79** of the chunk table — the slot *is* the action id (`start_pose`,
`ready`, `attack`, `magic`, `knockback_s`, `steal`, `avoid`, …), and the slot
layout is shared between party characters and enemies. Unused slots are empty
(offset 0). Single-motion v0 files carry one `@FMC` named after the file.

## Chunk header

Common 48-byte header (see [`frp-container.md`](frp-container.md)) with:

| Field | Value | Status |
|-------|-------|--------|
| `version_or_flags` | usually `1`; some chunks use `0x00010001` (packed `{version, subtype}`). Bits 0-1 gate packed-index motion addressing at runtime | solved (bits 0-1) / partial (subtype word) |
| `sub_count` | **number of command streams** in the payload | solved |
| `chunk_name` | the action name (or the file name for v0 single-motion files) | solved |

## Payload layout

The payload (`chunk + 0x30`) is an **array of per-track command streams**,
stored back to back with no prelude. A track selects its stream by index
(skipping the previous streams by their sizes).

### Stream header (6 bytes)

| Offset | Type | Description |
|--------|------|-------------|
| `+0x0` | uint8 | `kind` — `1` = primary track stream (**exactly one per chunk, always the first stream**), `0` = sub-track stream |
| `+0x1` | uint8 | pad, always 0 |
| `+0x2` | uint8 | pad, always 0 |
| `+0x3` | uint8 | `group_count` |
| `+0x4` | uint16 | `stream_size` — bytes, covering this header + all groups |

Sub-track streams typically start with an op `0x09` command ("play motion") —
e.g. the 31 motion-variation streams of `rlx_ready`.

### Command group

| Offset | Type | Description |
|--------|------|-------------|
| `+0x0` | uint16 | `frame` — when this group fires. **`0xFFFF` = per-tick group** (40 425 game-wide): runs on every update instead of once; when present it is always the stream's first group. The timed event sweep starts and loops at the group after it |
| `+0x2` | uint16 | packed: bits 0-5 = command count · bits 6-15 = group size in bytes |
| `+0x4` | — | the commands |

Timed groups are sorted by ascending frame.

### Command

| Offset | Type | Description |
|--------|------|-------------|
| `+0x0` | uint16 | packed: bits 0-6 = **opcode** · bits 7-15 = **total command size in bytes** (header included) |
| `+0x2` | — | operands (opcode-specific) |

The interpreter advances with `ptr += packed >> 7`, so unknown opcodes can be
skipped safely. Examples from disk: `09 02 a1 00` = op `0x09` size 4;
`0d 06 xx 00` + 2 floats = op `0x0D` size 12; `0b 11` + 32 bytes = op `0x0B`
size 34.

## Opcode map (76-slot handler table; unassigned slots are no-ops)

| Op | Meaning | Operands |
|----|---------|----------|
| `0x00` | **track begin** — mandatory first command of the primary stream's frame-0 group (exactly one per chunk, all 31 942 verified). Re-arms the end-of-animation state | s16 duration: `>= 0` → fixed length, `operand − 1` = last frame (only the stun scripts use this, always 30); `< 0` (always `0xCA00` on disk) → open-ended, the motion played by op `0x09` sets the length |
| `0x01` | **transition control** — switches the track to another stream of the same chunk. This is how a script chains its sub-tracks as successive states (`magic_ready`: `0x1000` then `0x2100` = `mgc_1`, then `mgc_2` held) | u16 `(target_stream << 4) \| mode` — mode `0` = switch now; `1` = when the current motion has finished (placed in the per-tick group, it is a wait); `2` = only once the track's event flag is raised (otherwise the transition stays pending) |
| `0x02` | *unassigned* — a safe no-op, useful to neutralize a command in place (keep the size bits) | — |
| `0x03` | jump to frame | — |
| `0x04` | generic sub-dispatch | — |
| `0x05` | **sound event** (voice grunts / foley) | word: bits 12-15 = mode, bits 0-11 = event id (party files use mode 0, events `0x2`-`0xC`) |
| `0x06` | action-script sync point — **do not strip**: action scripts (item use etc.) wait on it | none |
| `0x08` | fade in/out parameters | — |
| `0x09` | **play motion** | word: `id >> 1` = chunk offset added to the file's first-`@FMC` index · bit 0 = loop flag |
| `0x0A` | set animation query id (which locomotion query the track runs) | byte 2 = query id (0/10/11) |
| `0x0B` | **locomotion stream selector** — runs the query every tick, picks `motion = table[state] + forward` from the embedded u16 table and fires a synthetic op `0x01` transition when it changes. This is how `rlx_ready` binds its idle/walk/run/turn sub-streams (state 1 = walk, 2 = run) | 32-byte block, table count at `+0x4` |
| `0x0D`-`0x10` | light animation (position / intensity / UV / UV-intensity lerp) — the treasure-chest glow lives here | byte = light slot + target floats |
| `0x11` | parameter latch | varies |
| `0x12` | channel-4 mode | varies |
| `0x13` | **channel-group command** — claims/releases groups of secondary bones (hair, capes) between the track executor and the procedural sway system; controls which bones play their curves vs hold the bind pose | `{u8 mode, u8 param, u16 group}` — mode 0/1 = group off/on, 8/9 = indirect, `0x10`/`0x11` = all off/on, `0x20` = channel speed, `0x80` = keyframe re-apply |
| `0x14` | overlay release | — |
| `0x15` | **weapon attach request** — re-seats the attached weapons during the draw/sheathe scripts; found in exactly the 607 `active` + 607 `deact` scripts game-wide | `{u8 draw_state, u8 also_refresh_offhand}` |
| `0x16` | event parameters | varies |
| `0x18` | fog | varies |
| `0x19` | footstep sound | — |
| `0x1A` / `0x34` | lens-flare alloc / lerp | varies |
| `0x1D` | misc switch (incl. the eye-texture variant driver) | varies |
| `0x1E` | bone-map clear | — |
| `0x1F` | resource mode | varies |
| `0x20` / `0x21` | face expressions (anchor slots 3-6 of the `@FCP` anchor table) | varies |
| `0x23` | **entity fade** — ramps the entity's opacity channel toward a target at a rate; 261 uses in the self-animated chests (fade on open) | `{u16 resolve_mode, f32 target, u16 rate}` |
| `0x24` / `0x25` | movement starters | varies |
| `0x26` | zone movement-done | — |
| `0x28` | BGM state | — |
| `0x29` | footstep with volume — **operand is a volume, not a sound id** | byte |
| `0x2A` | positioned 3D sound | varies |
| `0x2C` | **blend with priority** — sets the crossfade of the next motion switch. Damage scripts arm a hard cut, so the hit pose snaps in at frame 0 | `+2` u16 scene id (`0xFFFF` = always) · `+4` u8 crossfade frame count (`0` or `0xFF` = hard cut) · `+5` u8 ease selector (low 7 bits, `0x10` = linear) + flag in bit 7 · `+6` u8 aux |
| `0x2F` | attachment broadcast | varies |
| `0x3F` / `0x48` | keyframe-update broadcasts | varies |

When an animation ends or is cut short, only "stateful" opcodes are flushed:
ops `0x04`, `0x10`, `0x11`, `0x15`, `0x1F` on the frame `−1` path; ops
`0x06`, `0x10`, `0x11`, `0x15`, `0x1F` on the track-finished sweep.

## Behavior worth knowing (in-game proven)

- **Op `0x09` on a transition motion blocks until the motion finishes.**
  Pointing a transition at a *looping* motion soft-locks the animation state
  machine (the character freezes in a glide). Keep transitions finite; to
  neutralize unwanted root movement, freeze the root bone's curves at their
  final value instead ([`fmw.md`](fmw.md), quick editing tip).
- The sound ops (`0x05`, `0x19`, `0x29`) resolve their sounds on the entity
  side, so they are safe to keep when transplanting animations between
  models. Effect-trigger ops (`0x11`+) index model-specific tables — those
  are *not* safe across models.

## Cross-chunk references

- Op `0x09` addresses motions **by chunk index** relative to the file's first
  `@FMC` — renumber when moving motions between files.
- Op `0x01` addresses **streams of the same chunk** by index.
- Each `@FMC` is paired with the `@FMN`/`@FMW` of the same name.

## Tools

`decode_ca.py --commands [--motion NAME]` dumps every stream, group and
command with its handler name and decoded operands (including the `0x01`
target stream / mode and the `0x2C` crossfade parameters);
`--validate-commands` sweeps a whole directory with strict byte accounting
and an opcode histogram.
