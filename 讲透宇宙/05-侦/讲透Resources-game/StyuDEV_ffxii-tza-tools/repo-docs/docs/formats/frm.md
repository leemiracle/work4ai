# `@FRM` — file manifest

**In plain words:** a short manifest at the end of every `.ca`. Most of it is data the PC version never reads. Copy it as is when you rebuild a file.

> Status: **solved** — all five payload dwords and the blocks they point at
> are decoded; the per-slot blend-curve bank is decoded on disk and proven to
> have no reader on the PC build.
>
> Validated on: 3164/3164 `.ca` files.

Exactly **one `@FRM` per `.ca` file**, always the **last chunk** in the offset
table. Never observed in any `.cm` (even the 45 models that embed motion
chunks).

## Chunk header

| Field | Value |
|-------|-------|
| `version_or_flags` | always `0` |
| `sub_count` | always `1` |
| `chunk_name` | the asset name — always equals the root header's `asset_name` |

## Payload header (offsets from the payload, `chunk + 0x30`; `0` = block absent)

| Offset | Type | Description |
|--------|------|-------------|
| `+0x0` | u32 | bind record: byte `+0x1` = channel count (default 4), byte `+0x2 & 0x3F` = keyframe-slot mode word (default 25) — read at bind time and by the animation state machine |
| `+0x4` | u32 | offset of the **extended-motion table**: `u16[9]`, maps motion ids ≥ `0x100` (low 12 bits) onto fixed slots `62`-`70`; `0xFFFF` = empty |
| `+0x8` | u32 | offset of **table 2** — the per-slot blend-curve bank (layout below). Cached per animation track at bind time, **but the cache has zero readers in the PC executable** (dead data carried over from the PS2 build; the PC blends transitions with runtime damping instead) |
| `+0xC` | u32 | offset of the **aux block**: fixed `0x80` bytes = `{float3 anchor/spring-target position; 116 bytes of zero reserve}` — only the anchor is read. Carried by FIELD sets, zero in battle/fragment sets |
| `+0x10` | u32 | offset of the **spatial block**: fixed `0xC0` bytes. Runtime-read floats: `+0x3C` float3 = spring saved position · `+0x54` float3 = bounding-box half-extents · `+0x60` float3 = spring target position (each one falls back to the model's `@FCP` spatial defaults when the block is absent). The remaining floats (`+0x00..+0x3B`, `+0x48..+0x53`, `+0x6C..+0x77`; zero from `+0x78`) look like per-set min/max motion extents and are **unread by the PC**. Carried by BATTLE/fragment sets, zero in field sets |

Survey of all 3164 `.ca`: 24 distinct payload sizes; aux and spatial blocks
are complementary per set family.

## Table 2 (blend-curve bank) — file-format knowledge only

Present in 2847 files (absent in 317, mostly single-motion fragments); only
106 distinct contents across the whole game (stock data):

- **Battle sets** (`_10`..`_60`, `_t1`): index of 23 u32 slot offsets (`0` =
  empty; slots 0-18 and 21 populated) + constant dword `0x125` at `+0x5C` +
  one curve record per populated slot. 438 battle sets share one
  byte-identical 1824-byte table.
- **Field sets** (`_00`, `_e*`): a single 96-byte slot — one bare record or
  all zeros (588 all-zero tables); 35 story characters carry the full indexed
  form.
- **Fragments**: a single bare record, 64-208 bytes.

Curve record: `{u32 sample_count, u16 a, u16 b, float scale, u32 data_size}`
(`0x10` bytes) + `data_size` bytes of quantized samples, padded to `0x10`.
Decoded shapes are symmetric bells `0 → 0xFFFE → 0` over `sample_count`
steps (blend envelopes); `b == sample_count` in 61 % of records (the
envelope's end index), `a` = the ramp-in start index. No runtime consumer
exists, so nothing in the game depends on these values.

## Practical guidance

- When building or rebuilding a `.ca`, **copy the `@FRM` verbatim** and keep
  it as the last chunk — every shipped file follows that invariant.
- Renaming a `.ca` asset requires patching the name in three places: the root
  header, the `@FRM` chunk name, and (for v0 single-motion files) the `@FMC`
  chunk name.
