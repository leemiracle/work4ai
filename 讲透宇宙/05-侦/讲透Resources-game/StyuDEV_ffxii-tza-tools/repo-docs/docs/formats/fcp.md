# `@FCP` — entity parameter block

**In plain words:** the character's settings sheet: how fast it walks, how tall it is, where its weapon hangs, how its hair sways, how its eyes blink. Not geometry, not animation: numbers the engine reads.

> Status: **solved** — the full 0x40-byte header and all ten subsections are
> mapped (census over all 1066 `.cm`); the stat table's every float has a
> runtime meaning or a proven "no PC reader" verdict. Two subsections (sway
> physics, bone-trail units) carry large records whose internals are
> summarized rather than fully tabulated here.
>
> Validated on: 1066/1066 `.cm` files (header census; texture-animation table
> 1066/1066, 0 errors).

Present in **all 1066 `.cm`**, usually the first chunk (~13 KB). The
per-model parameter block the game binds to the entity at load time. The
payload starts at `chunk + 0x30`; everything below is relative to that
payload base.

## Header (0x40 bytes)

The payload opens with a u16 **subsection offset array** (offsets from the
payload base, `0` = subsection absent), followed by parameter words. The first
subsection always starts at `+0x40`.

| Word | Offset | Meaning | Status |
|------|--------|---------|--------|
| 0 | `+0x00` | byte 0 = format version (`4` in all 1066; the reference-bone readers gate on `≥ 3`) · byte 1 = per-model boss/large-creature flag (set on 127 models: all espers + 81 large monsters + 20 giant humanoids; readable through the packed-key stat API, key `0x40000000` / stat type 28 — **no PC consumer requests it**) | solved |
| 1 | `+0x02` | → **spatial defaults** subsection (always `0x40`): dynamic-light definition + engage distances + camera framing boxes + `@FRM` spatial fallbacks + visual bounds (below) | solved |
| 2 | `+0x04` | → **channel-group state template / sway physics** (265/1066 models) — below | solved (layout) / summarized (record internals) |
| 3 | `+0x06` | → **attach table** (603/1066) — below | solved |
| 4 | `+0x08` | → **weapon effect-trail table** (216/1066: 202 weapons, 9 gadgets, 4 espers, 1 monster; always the last subsection) — below | solved |
| 5 | `+0x0A` | → **effect-group table** (7/1066 bosses with persistent scripted effects): u16 group offsets → per group a 0-terminated u16 entry-offset array → 48-byte effect descriptors, applied from animation events (`0xFFFF` = whole group). Descriptor internals = effect system, out of scope here | solved (table) / not reversed (descriptor) |
| 6 | `+0x0C` | → **anchor-point table** (1066/1066): 16-byte records `{u16 bone_id; u16 pad; float3 local_offset}`, `bone_id == 0xFFFF` = slot absent. The model's named attachment points, exposed by the engine as virtual bone channels `768+N`; slots 3-6 are the face anchors used by the `@FMC` expression ops `0x20`/`0x21`. Samples: Vaan anchor 0 = bone 28 + `(0.15, −0.05, 0)`, wolf = bone 15 + `(0.45, −0.15, 0)` | solved |
| 7 | `+0x0E` | → **texture-animation table** (eye blinks / facial patches) — below | solved |
| 8 | `+0x10` | → **bone-trail config** (28/1066: 25 monsters, 1 npc, 2 props): bone-anchored glow ribbons (monster eye glows). `{u16 unit_count (1-2); u16 units_off = 0x10; u16 0x12; u8 enable; u8 pause; u16 entity_id (stamped at bind); float global_factor}` + `0x1D0`-byte units `{history fill; 2 params; u32 bone_id; accumulators; 2 × float[8] color blocks; 16 packed dwords of primitive params; 16 × float4 world-position history ring (zero on disk); float4 anchor_point (bone-local, mirrored L/R pairs negate one component); float4 anchor_dir; float render_scale; u32 toggle}`. Copied verbatim into the entity's work buffer at bind | solved (layout) / summarized (unit internals) |
| 9 | `+0x12` | → **per-model stat table** (723/1066) — below | solved |
| 10 | `+0x14` | → **lens-effect block** (613/1066): 48 bytes — intensity floats `+0x0/+0x4`, distance `+0x8` (75/60/50/120), `+0xC` (4.0), bytes `+0x10..+0x13`, float `+0x14`, cos/sin angle pair `+0x18/+0x1C` (45°), signed float `+0x28`. The PC's 32-slot lens system that consumes it is **write-only** (nothing reads the slots back) — PS2-era data, editing it does nothing on PC | solved (vestigial on PC) |
| 18-19 | `+0x24` | u32 = **size of subsection 2** (`word2 + word18 == next subsection offset` on all 1066) | solved |
| 20 | `+0x28` | `0` (padding) | solved |
| 21 | `+0x2A` | build stamp (924 distinct values; no reader — copy verbatim or zero) | solved (no reader) |
| 22-24 | `+0x2C` | PS2-era weapon-handling metadata: three signed-byte pairs — `(0x7F,0x7F)×3` on standard weapons, aim-limit-shaped pairs on guns/measures/hand-bombs, zero on non-held models. **No PC reader** | partial (values characterized, no PC reader) |
| 25 | `+0x32` | subsection-count/version **gate byte `10`** compared by the packed-key stat readers | solved |
| 26 | `+0x34` | `0xFFFF` (sentinel) | solved |
| 27 | `+0x36` | grip/hold class (`2` everywhere; `3` = the 53 shields; `14` = the 19 bows/crossbows). On a WEAPON's own `.cm` this word is also its **drawn attach point** as a canonical attach-point id (`2` = right-hand weapon bone, `3` = left hand). **No other PC reader** | solved |
| 28 | `+0x38` | weapon-family id (26 values, one per `w##` series); on a weapon's own `.cm` this is the **attach-table row** the owner uses to sheathe it (dagger 2, 1H sword 3, katana 5, off-hand weapon 22). No other PC reader | solved |
| 29-31 | `+0x3A` | **reference-bone priority list** — the model's origin bone: first non-`0xFFFF` u16 of words 29 → 30 → 31 (creatures ship `1` in 29, held props `1` in 30, HD parts fall to word 31 = `0` = root). Read by the engine's world-position getters, camera bone constraint and visual bounds | solved |

Dual-wield recipe for a weapon `.cm`: `+0x36 = 3`, `+0x38 = 22`.

## Stat table (word 9) — packed field keys

All stat reads go through two readers (float / int) keyed by
`{byte3: class + subsection word, byte2: version gate vs +0x32, byte1:
default-table index, byte0: element index}` with global default tables.
Speeds are stored as units per frame at a 30 fps baseline. Field census
(Vaan / wolf / flan samples):

| Field | Meaning | Evidence | Status |
|-------|---------|----------|--------|
| f0 / f1 / f2 | **walk / walk↔run threshold / run speed** (party units) — script-visible as `getdefaultwalkspeed`, `getdefaultwalkthresholdspeed`, `getdefaultrunspeed` | defaults 2/4/6 u/s; Vaan 2/3/5 | solved |
| f3 / f4 | turn rates (rad/frame, party units) | default 6°/frame; flan 4° | solved |
| f5 | **flight hover height** — randomized `0..0.49` at combat init for flyers; also the vertical aim component when targeting a flyer | — | solved |
| f6 / f7 / f8 | the ENEMY-side gait triple (walk / threshold / run), loaded instead of f0-f2 for enemy units | same defaults | solved |
| f9 | **turn speed** (rad/frame) — all scripted turns; not scaled by model scale | default 6°/frame | solved |
| f10, f12, f13 | **no PC reader** (rates `0.448`, `1/90`) — editing does nothing | exhaustive reader audit | solved (no reader) |
| f14-f25 | six **attack-reach pairs** `(reach, mid-increment)` selected by the attack's range class (0/1/3/4/5) from its battlepack row; close/mid/full range = `reach` / `+increment` / `+base range` | — | solved |
| f30 | **model height (m)** — sound origin at ×0.5, visual bounds, VFX | Vaan 1.79, flan 1.54, wolf 1.55, default 1.7 | solved |
| f31 | period-like, divided by model scale | 200-300, default 60 | partial |
| f32 / f33 | **scripted-turn duration scales** (`|angle| ÷ turn_rate × f32` in locomotion mode 1, else `× f33`, min 1 frame) | Vaan 0.7/0.9, monsters 0.5/0.67 | solved |
| f34 / f35 / f36 | **battle hitbox extents** (×50 into bytes) | defaults 37/37/50 raw | solved |
| f38 / f39 / f47 | loaded once into combat mirrors that **nothing on PC reads** | exhaustive audit | solved (no reader) |
| f49 / f50 | **enemy orbit sidestep parameters**, read by the approach AI of an enemy already within reach: f50 = step budget numerator (the enemy sidesteps `f50 / approach distance` steps per orbit), f49 = orbit chance divisor (`-1` = never, `0` = always, `n` = one frame in `n`) | read from the approach-behavior code; earlier listed as "no reader" | solved |
| f42 | **turn-animation angular threshold** (rad) | Vaan 0.1833, flan 0.1134 | solved |
| f46 | **camera-proximity fade distance** (× model scale; fallback 1.75): camera inside the model (XZ distance < f46, height within ± half of `f30 × scale`) → the model fades out (0.15 m reappear hysteresis) | Vaan 0.7, monsters 1.0 | solved |
| dword40 | class/category id | Vaan 1, wolf 2, flan 7 | partial (values only) |
| dword41 | **turn-animation capable flag** | Vaan 0, monsters 1 | solved |
| dword49 | period in frames | 60 / 120 | partial |

## Spatial defaults (word 1, always `+0x40`)

| Offset (from subsection) | Meaning | Status |
|------|---------|--------|
| `+0x00..+0x3F` | **dynamic-light definition**: `+0x01` byte segments_far (2) · `+0x02` u16 segments_near (10/8/3) · `+0x04` u16 rings_far · `+0x06` u16 rings_near (6/4/2) · `+0x08` float passthrough · `+0x0C` float radius_factor (1.0; 0.0 = light authored off on 24 models) · `+0x10/+0x14` height_a/b · `+0x18/+0x1C` size_u/v · `+0x20` fade_near · `+0x24` fade_far · `+0x28` = far − near · `+0x2C` = 1/(far − near) · `+0x30/+0x34` 1.0 · `+0x38` span_base 0.66 · `+0x3C` span_delta −0.36. Tessellation LOD of the entity light (20 segments × 6 rings up close → 4 × 1 far) | solved |
| `+0xA4` | float[6] **camera framing box A** `[z_min, z_max, x_min, x_max, y_max, y_min]`, scaled per axis by the entity's world scale; used by the event-camera framing sub-modes to frame this actor (Vaan `[-0.8, 0.8, -0.8, 0.8, 1.7, 1.1]`) | solved |
| `+0xBC` | float[6] **camera framing box B**, same layout, used when the framed anchor is the action's target actor (Vaan `[-0.4, 0.4, -0.4, 0.4, 1.4, 0.6]`; equal to box A on 468/1066 models) | solved |
| `+0xD4` | float3 spring saved position (fallback when the bound `.ca` set has no `@FRM` spatial block) | solved |
| `+0xEC` | float3 spring target position (same fallback) | solved |
| `+0x114` | float3 **visual-bounds envelope** in metres (Vaan `1×2×1`; `m1002` `8×8×8`) — also the bbox-half-extents fallback (Y halved on that path). Culling bounds, **not** a render scale | solved |
| `+0x144` | uniform bounds factor (`1.0` on 991/1066) | solved |
| field 67/68, 79/80 | field / battle engage distances | solved |

## Channel-group state template + sway physics (word 2)

The per-model config of the "secondary" bones (hair, ears, capes, esper
appendages) — 265/1066 models (17 playable, 133 npc, 87 monsters, 24 espers,
4 weapons). At spawn the engine **claims** every bone listed here: their
authored `@FMW` curves and `@FMN` constants never play; the bind pose is
their per-frame base until an `@FMC` op `0x13` releases the group. They are
*not* frozen on screen: this same blob is the complete data model of the
**procedural sway simulation** that animates them on top of the bind base
every frame (wind oscillators → gravity → distance constraints → sphere /
cylinder / plane colliders → damped integration → world-matrix write-back).
That sway is stochastic (random wind phase per character) and cannot be
replayed exactly by an offline tool — exporters hold the claimed bones at
bind.

On-disk addressing (offsets relative to the STATE base; the layout on disk
equals the runtime layout after pointer relocation):

- root u32 `+0x0` = state offset from the subsection base
- state `+0x00` u32 → entries root (root header `0x60` bytes: parts pointer,
  part count, gating bytes, entity pool pointers, wind phase accumulators,
  basis vectors of the per-instance wind — authored zero on the party
  characters, which then use the zone's global wind only)
- entries at state `+0x90`, stride `0x60`, two `0x30` parts each
- PART (`0x30`): `+0x0` byte group count · `+0x8` u32 group-array offset ·
  counts and pointers for constraints, colliders, oscillators, emitters
- GROUP (`0x40`, one chain): `+0x0` u16 reference bone · `+0x3` byte node
  count · `+0x4` u32 node-list offset · segment lengths · terminal-impulse
  params · wind phase offset
- NODE (`0x50`, one simulated bone): `+0x0` u16 bone **pool index**
  (`0xFFFF` = virtual tail node) · position state · velocity state, whose
  `w` lane (`+0x2C`) is an authored gain with which the node follows its
  chain root's motion of the tick · `+0x30/+0x34` segment length clamp ·
  `+0x38` reference length · `+0x3C` gravity weight (`0.015`) · `+0x40`
  tangential velocity gain · `+0x44` damping (`0.8`) · `+0x48` wind gain,
  added into the velocity only (`0.04`) · `+0x4C` authored default of the
  tangential gain
- LINK constraint (`0x20`): `+0x08` flags — bit 1 enables the constraint
  when the link is too long, bit 0 when it is too short (a link with neither
  is inert) · `+0x0C` rest length · `+0x10` weight (node B moves by
  `weight × stretch`; the rest becomes a velocity impulse) · `+0x14`
  stiffness · `+0x18/+0x1C` impulse gains on nodes A / B
- COLLIDERS (`0x50` each; sphere, cylinder, plane banks): bone index, anchor
  in **model space at bind pose** (not bone-local), radius / axis / normal,
  and a list of `0x10` links `{node, friction, restitution}`; a pushed node
  is moved out along the normal and its velocity rebuilt from the tangential
  part × friction plus the collider's own motion

**Claimed-bone walk (exact runtime mirror):** a group claims nothing unless
its node count is > 1; the cursor starts at 1, so only nodes `0..count−2` are
claimed; `0xFFFF` words are skipped. `export_ca_gltf.py` implements it
(`channel_claimed_ids`, validated against the live claim set).

## Attach table (word 3)

`table = payload + u16 @ payload+0x06`. Defines where each of the **23
canonical attach-point categories** (rows 0-21: sheathed/drawn weapons,
shields, face props…; row 22: the off-hand-weapon class) sits on this
skeleton. Each array is sized for 23 entries:

| Offset (from table) | Type | Description | Status |
|--------|------|-------------|--------|
| `+0x00` | u16[23] | **bone index** per category — `0xFFFF` = undefined (runtime falls back to a descriptor bone, then bone 0). The index matches the `sNN` numbering of the model's node names | solved |
| `+0x40` | float[3][23] | position offset per category (scaled by the parent's scale) | solved |
| `+0x1C0` | float[23] | uniform scale applied to the attached child | solved |
| `+0x240` | float[3][23] | euler rotation offset — radians (x, y, z), applied as `Rz·Ry·Rx` in the attach bone's local frame before the bone matrix | solved |

The row an item uses is the item's own `@FCP` word 28 (`+0x38`); its drawn
attach point is its word 27 (`+0x36`). The re-seat instants during the
draw/sheathe scripts are the `@FMC` op `0x15` commands.

**Modding note (in-game proven):** playable characters ship this table fully
populated; NPC/monster models ship it **empty** (all `0xFFFF`). That is why a
model-swapped player carries their sheathed weapon at the entity origin —
filling the table with bones of the new skeleton re-seats the weapon.

## Weapon effect-trail table (word 4)

Root `{u32 record_count (1-4, capped at 4 by the engine); 12 zero bytes}`,
then `0x50`-byte records:

| Offset | Type | Description | Status |
|--------|------|-------------|--------|
| `0x00` | u16 | custom-texture flag — `0` in all 238 retail records (every trail uses the engine's default texture pair) | solved |
| `0x02` | u16 | **blade bone id** (2-4) — the ribbon's two edges are this bone's keyframe parts 0/1 | solved |
| `0x04` | u32 | owner entity id — zero on disk, **written at runtime** into the shared payload | solved |
| `0x08` | float | texture repeat count along the ribbon (`1.0`; GS REPEAT wrap) | solved |
| `0x0C` | float | **maximum drawn arc length** in world units (2.0-3.0, scales with blade length) — a hard cap on the history spline | solved |
| `0x10` | u32[4] × 4 | **four RGBA colors** in GS convention (`0x80` = neutral), one OWORD per ribbon corner: edge A/B at the blade, edge A/B at the tail; interpolated over 32 slices along the trail and across the width. Retail ships subtle low-alpha veils here | solved |

**Modding lever (file-only, verified in game):** editing the 64 color bytes of
a weapon's `.cm` re-colors its swing trail.

## Texture-animation table (word 7) — eye blinks, facial patches

![Eye blinks are a film strip pasted onto the face texture](../img/anim-blink.svg)

`table_base = payload + u16 @ payload+0x0E` (`0` = no texture animation).
Offsets from `table_base`:

| Level | Layout | Status |
|-------|--------|--------|
| Offset table | u16 offsets, one per sub-table, indexed by the sequence starter. No stored count: entry 0's offset *is* the table's byte length (`n_sub_tables = offset[0] / 2`) | solved |
| Sub-table | 6-byte records, row selected by the entity's model-variation byte − 1: `{u16 ?, u16 sub_off, u8 enabled, u8 ?}` — `sub_off == 0xFFFF` = sentinel | partial (two fields unnamed) |
| Record sub-block | at `record + sub_off + 2`: `u8[0]` source texture slot · `u8[1]` target texture slot · `u16 +0x2` GS pixel format (19 = PSMT8) · `u16 +0x4` **src buffer width = the source texture's PS2-space width** · `u16 +0x6` ? · `u16 +0x8` **dst buffer width = the target texture's PS2-space width** · `u16 +0x0C` cell-table offset · `u16 +0xE` sequence count · sequence offset table at `+0x10` | partial (`+0x6` unnamed) |
| Cell table | at `record_sub + 12 + u16 @ record_sub+0x0C`: `u16[0..1]` blit width/height · `u16[2..3]` dst x/y · `u16[4..5]` rest-pose src x/y · `u16[6]` cell count · `(src x, src y)` pairs per cell from word 7 | solved |
| Sequence | at `record_sub + 0x10 + 2·i + u16 @ (record_sub + 0x10 + 2·i)` — self-relative offsets. `u16[0]` = step count, then 4-byte steps `{u16 duration, u8 terminator, u8 uv_cell}`; terminator 0 = stop, 1 = hold last cell, 2 = loop | solved |

How it works: an animation strip texture (e.g. `tex_4_*_anim`, a film strip
of eye states) is blitted cell by cell onto a region of the face texture, both
in emulated GS memory and as a DX11 overlay. Sequence 255 = random re-roll
(the idle blink). Cell 0 (the rest cell) is the **open** eye; the blink
sequence reads `0 → 2 → 3 → 2 → 1 → 0`.

**Coordinates are PS2 texture space with a BOTTOM-left origin.** To place
them on a decoded PC texture (top-left origin):

```
scale = pc_texture_width / buffer_width      # 1, 2, 4 and 8 all occur
x_px  = x * scale
y_px  = pc_texture_height - (y + blit_height) * scale
```

On PC the strip exists in several palette variants (`tex_N_clut_0/1/2_…_anim`);
the game picks the variant matching the **destination draw's clut** (the
`@FOR` table-B pair of the active variant row), falling back to clut 0. The
decoded PC destination texture already carries the rest cell composited at
authoring time — an offline renderer that ignores the texanim shows the
correct eyes at rest and only loses the blink. The PS2 sheet does **not**:
on the era data the destination rectangle is bare skin until the blit runs,
so a PS2-side renderer must apply the rest cell itself.

Whole-game validation: 1066/1066 `.cm`, 591 records, every sequence step
names an existing cell; cell counts are 3 (513 records) or 4 (78).

## Cross-chunk references

- Attach bone indexes, anchor bones, trail bones and sway pool indexes refer
  to **this model's** skeleton ([`ftr.md`](ftr.md)); texture slots refer to
  its texture set ([`fte.md`](fte.md)).
- Spatial defaults are the fallbacks of the bound `.ca` set's `@FRM` blocks
  ([`frm.md`](frm.md)).

## Tools

- `dump_cm_texanim.py` — the texture-animation table (text / `--json` /
  `--summary`)
- `export_ca_gltf.py` / `export_glb.py` — apply the claimed-bone rule and
  write the texanim table into the `.glb` extras
- `dump_cm_mesh.py` — applies the rest cell of the texanim to the decoded
  PS2 sheets
