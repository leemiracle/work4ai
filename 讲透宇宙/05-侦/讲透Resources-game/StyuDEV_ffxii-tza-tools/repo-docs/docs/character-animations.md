# FFXII The Zodiac Age — Character Animations, Explained

> **Status: reading and exporting animations is fully solved and verified on every file in the game,
> and the model container (`.cm`) is decoded end to end — skeleton, PS2 mesh, PS2 textures, stats,
> attach points. Editing existing animations works. Creating brand-new animations from scratch is
> unblocked but the workflow is still being polished.** This guide is a living document.

This guide explains how character animations work in *FINAL FANTASY XII The Zodiac Age* (PC/Steam),
in plain language, and how to use the open-source tools from this project to view, export, and modify
them. No reverse-engineering background required.

---

## 1. The big picture

Every character in FFXII — party members, NPCs, monsters, Espers — is built from a small set of files
that always travel together:

| File | Role | Analogy |
|------|------|---------|
| `cXXXX.cm` | **Character Model** — skeleton, the PS2-era mesh and textures, stats, attach points, draw tables | The puppet |
| `cXXXX_NN.ca` | **Character Animation** — one *animation set* (dozens of motions) | The puppet's choreography book |
| `cXXXX_d3d11.ah` | **Asset Header** — plain-text list of the HD mesh + textures to load | The packing list |
| `cXXXX.dae.phyre` | The HD (DirectX 11) mesh the remaster renders — built on the very same vertices as the PS2 mesh in the `.cm` | The puppet's skin |

![The chunks of a .cm and of a .ca](img/ca-vs-cm.svg)

Numbers, so you know the scale: the game ships **3,164 `.ca` animation files** containing
**18,302 motions** and about **58 million keyframes**, and **1,066 `.cm` models**. Our decoders read
100% of them with zero errors, and our re-encoder rebuilds the `.ca` files **bit-for-bit identical**
— that's how we know the format documentation is right, not just plausible.

Character IDs follow one convention across the families:

- `c….` — playable characters (e.g. `c1004` = Vaan)
- `n….` — NPCs
- `m….` — monsters
- `s….` — Espers/summons
- `w….`, `t….`, `g….`, `b….` — weapons, treasure chests, gadgets, background objects
- `h<id>_XY` — HD close-up parts (faces, hands) rendered on top of a body during close-ups

---

## 2. Where the files live

Everything sits inside the game's single 30 GB archive, `FFXII_TZA.vbf`. Extract it once with any
community VBF extractor. Animations and models are under:

```
ps2data/obj_finish/in/<family>/<group>/<id>/     ← .cm + .ca  (logic + animation data)
gamedata/d3d11/artdata/chr/<family>/…/<id>/      ← .ah + .phyre (HD mesh + textures)
```

A typical character folder looks like this (Vaan):

```
c1004.cm            the model container
c1004_00.ca         field animation set (walk, run, idle… — "rlx_*" motions)
c1004_10.ca         battle animation set
c1004_10_3000.ca    small fragment files (combo/finisher variants)
c1004_e1.ca         event/cutscene variant
```

Good to know: party characters keep their field motions in `_00.ca`; **monsters ship an empty
`_00.ca`** and keep everything in `_10.ca`; Espers use `_30.ca` for their battle set. Treasure
chests and firearms have no `.ca` at all: their few motions are embedded inside the `.cm`.

---

## 3. Inside a `.ca` file

A `.ca` file is a container (magic bytes `@FRP`) holding a list of typed chunks. Only four chunk
types ever appear, and they form a clean division of labor — **one motion = one trio of chunks**:

| Chunk | Contains | Analogy |
|-------|----------|---------|
| `@FMC` | **The script**: frame-stamped commands — play this motion, trigger this footstep sound, spawn this effect, chain into that motion | The stage directions |
| `@FMN` | **The cast list**: which bones this motion animates, which channels (position/rotation/scale), where to find each curve, and the value of every channel it does *not* animate | The table of contents |
| `@FMW` | **The movement itself**: compressed keyframe curves (times + values) for every animated bone channel | The actual dance steps |
| `@FRM` | A single end-of-file manifest (one per file) | The back cover |

![Inside an @FRP file](img/frp-container.svg)

Two container versions exist: small "fragment" files store data loosely (version 0), while the big
main sets (version 1) are always padded to exactly **1,064,960 bytes** — the game memory-maps them
into a fixed-size slot, which is why every main set is the same size on disk no matter how much
animation it holds.

### The curves (`@FMW`) — how 58 million keyframes fit in a few hundred KB

![A curve: keyframes, straight lines, one bone channel](img/anim-curve.svg)

Each animated bone channel (rotation X/Y/Z, position X/Y/Z, rarely scale) is a **curve**: a list of
`(time, value)` keyframes. The game compresses them aggressively:

- times are stored as small integer **deltas** ("next key is 3 frames later"),
- values are quantized to 8- or 16-bit integers and rebuilt as `seed + sample × scale`,
- repeated values collapse into run-length "constant runs".

Playback between keyframes is **plain linear interpolation** — no splines. That's great news for
modding: a curve is just a polyline, easy to reason about and easy to generate.

Channel values are **absolute local pose values** in the same convention as the skeleton's bind pose
(rotations are Euler angles in radians, applied Z·Y·X).

### The constants — what a motion does with the bones it does not animate

A motion usually animates 38-40 bones but not all 9 channels of each. For every channel it leaves
alone, the `@FMN` chunk stores a **constant value** in a small pool at its end, and the game writes
that value when the motion starts. Most of the time the constant equals the bind pose, but **not
always**: the relaxed arms of an idle pose, the squashed face of a dormant flan, a weapon raised from
the ground on a monster are all constants, not curves. A viewer that simply "keeps the bind pose" for
unanimated channels gets those poses wrong. Two more things this taught us:

- the game's skeleton **never propagates a bone's scale to its children** (in Blender: set
  `inherit_scale` to NONE on every bone, or a single scaled face bone squashes the whole head);
- the `add_*` motions (damage flinches, overlays) are **deltas** added on top of whatever is
  playing, not poses — previewing one alone shows a collapsed figure by construction.

### The scripts (`@FMC`) — animations are programs

A motion isn't just curves. Each action slot ("attack", "ready", "knockback", …) has a small
**command script**: a list of commands stamped with the frame at which they fire. This is where
footstep sounds, visual effects, blend/fade parameters, weapon draw/sheathe moments and **motion
chaining** live. The game walks the script every tick and executes whatever is due. Every command
type is now identified (see `docs/formats/fmc.md`), and `decode_ca.py --commands` prints a script
with its commands named.

Two details every modder should know:

- The engine addresses actions by **slot index** (0–79), and the layout is shared between party
  characters and enemies — that's why cross-character animation transplants are possible at all.
- A script that plays a *transition* motion (e.g. an enemy rising out of the ground) **waits for that
  motion to finish** before the state machine moves on. Point a transition at a looping motion and the
  character freezes forever — a lesson learned the hard way (see §6).

### Locomotion is stored as half-cycles

Walk/run motions come in pairs: `rlx_run_l3` is the **left-foot stride**, `rlx_run_r4` the
right-foot stride. A full gait cycle is the two chained together; the game's locomotion state machine
alternates them with a short crossfade. If you loop a single half you get a lopsided gallop — the
export tools merge the pairs into full cycles for you, crossfade included. One exception: the
`rlx_trn_l5` / `rlx_trn_r6` pair is a *left turn* and a *right turn*, two independent clips, and the
actual rotation of the character is applied by the engine (at a per-model turn rate stored in the
`.cm`), not by the curves.

### Hair, ears and capes: the bones the game animates itself

Some bones listed in the `.cm` (a model's "secondary" bones — hair, ears, capes, esper appendages)
are **claimed by the engine** at spawn: their authored curves are ignored and a small physics
simulation (wind, gravity, springs, collisions) moves them every frame instead. That is why Fran's
ponytail sways slightly differently every time. The exporters hold those bones at their rest pose,
which is exactly what the game uses as their base.

---

## 4. Inside a `.cm` file

The model container uses the same `@FRP` wrapper with a different set of chunks:

| Chunk | Contains |
|-------|----------|
| `@FTR` | the **skeleton**: bones, parents, bind pose (position, rotation, scale) |
| `@FDM` | the **complete PS2 mesh** — positions, normals, UVs, vertex colors, skin weights, triangle strips. The remaster's HD mesh reuses these exact vertices |
| `@FTE` / `@FCT` | the **PS2 textures and palettes** (4 palette rows each: normal + 3 battle-status tints) |
| `@FOR` | the **action table**: for each outfit, which submeshes are drawn with which texture and palette — the key to NPC recolors and outfit variants |
| `@FCP` | the **parameter block**: walk/run speeds, turn rates, model height, hitbox, attach points for weapons and shields, the eye-blink texture animation, the hair-physics setup, the weapon swing-trail colors |
| `@FEF` | an embedded effect image (gadgets only) |

![One mesh, several outfits and colours](img/anim-outfit.svg)

![Eye blinks are a film strip pasted onto the face texture](img/anim-blink.svg)

Memory aid: chunks whose name starts with `@FM` (M for Motion) are animation data and live in
`.ca`; everything else is model data and lives in `.cm`. The 16 treasure chests and 29 firearms are
the one exception: their few motions are stored inside their `.cm`.

`dump_cm_mesh.py --glb` exports the PS2 model skinned and textured from the `.cm` alone;
`dump_cm_textures.py --png` extracts the PS2 textures; `dump_cm_skeleton.py` / `dump_cm_bindpose.py`
print the rig. Every chunk has its own spec sheet in `docs/formats/`.

---

## 5. Viewing animations — the proven pipeline

Everything below is validated: the full chain was replayed in Blender on real characters and the
result visually matches the game.

![decode_ca.py](img/anim-decode.svg)

**Inspect a file** (list motions, chunk layout, curve stats):

```
python tools/decode_ca.py extracted/ps2data/obj_finish/in/chara/c10/c1004/c1004_00.ca
python tools/decode_ca.py <file.ca> --curves                 # per-motion curve summary
python tools/decode_ca.py <file.ca> --curves --motion rlx_run_l3   # full keyframe dump
python tools/decode_ca.py <file.ca> --commands --motion attack     # the action script, decoded
```

**Export to glTF (.glb)** — skeleton from the sibling `.cm` (auto-detected) + one glTF animation per
motion, ready for Blender/Maya/three.js:

```
python tools/export_ca_gltf.py <file.ca>                # all motions, half-cycles merged
python tools/export_ca_gltf.py <file.ca> --motion ready # a single motion
```

**Full character models** (mesh + skinning + textures): the HD model exports through the `.phyre`
pipeline (`tools/export_glb.py`), the PS2 model through `tools/dump_cm_mesh.py --glb`. Combine either
with the animations and you can watch any motion of any character on its real skinned model.

---

## 6. Editing animations — what works today

**Tweak an existing curve without re-encoding anything.** Because dequantization is
`seed + sample × scale` and both `seed` and `scale` are plain floats in the file, you can shift or
amplify a whole curve by patching 4 bytes:

```
python tools/patch_ca_curve.py <file.ca> --motion <name> --bone <n> --channel <c> --add 0.4
python tools/patch_ca_curve.py <file.ca> --motion <name> --bone <n> --channel <c> --mul 1.5
```

(`--add` on a position channel = move the bone; `--mul` on a rotation channel = exaggerate the arc.)

![frp_tool.py: split, change one chunk, pack](img/anim-split-pack.svg)

**Rebuild a `.ca` with replaced keyframes.** `tools/encode_ca.py` re-encodes the compressed curve
chunks from scratch — RLE writer, quantizer, descriptor tables — and rebuilds the whole container.
Its round-trip mode (decode → rebuild → decode → compare) reproduces **every keyframe of every file
in the game bit-exact**, so the writer is trustworthy. It already accepts keyframe overrides per
curve, which is the low-level path for custom animations; a friendly "import from Blender/glTF"
front-end is the current work-in-progress.

![From the archive to Blender and back into the game](img/pipeline.svg)

**Load your modified files into the game** with the **FF12 External File Loader** (the mandatory,
standard mod loader for FFXII TZA) — place your rebuilt `.ca` at its VBF-mirrored path inside your
mod's `mods/deploy/ff12data/` folder, e.g.
`mods/deploy/ff12data/ps2data/obj_finish/in/chara/c10/c1004/c1004_00.ca`. The game never checksums
these files. The same goes for a `.cm`: a byte-patched model (recolored swing trail, filled attach
table) loads as-is.

---

## 7. Case study: full model swaps (and what they teach about animations)

Replacing a party member's model with any of ~436 other characters — including enemies with
**completely different skeletons** (34 bones vs Vaan's 41) — is possible, and getting it stable taught
us most of what's in this guide. A complete, crash-free swap needs four things:

1. the donor's **`.cm`** (model container, name-patched),
2. the donor's **`.ah` + HD mesh/texture files** (otherwise: broken textures),
3. an **attachment table** in the `.cm` so weapons snap to the right hand bone (NPC and monster
   models ship it empty),
4. — the crucial one — the donor's **`.ca` files, retargeted**: scripts + curves + motion table must
   all come from the *same* skeleton. Playing one character's animation data on another character's
   model makes the engine index the wrong tables and crash within seconds.

One subtlety worth repeating because it will bite anyone doing script edits: enemy "wake up"
transitions (`activ1`/`deact`) must **keep their original finite motion**. The safe way to neutralize
unwanted root movement is to freeze the root bone's curves at their final value (patch `seed`, zero
`scale`) — *never* redirect the transition to a looping motion (see §3).

---

## 8. What's solved, what's next

**Solved and verified game-wide:**

- `.ca` container + all four chunk types: curves, constants, command scripts (every opcode named),
  manifest
- `.cm` container + all seven chunk types: skeleton, PS2 mesh, PS2 textures and palettes, action
  table, parameter block (stats, attach points, hair physics, eye blinks, weapon trails)
- Euler convention pinned down (Z·Y·X, radians); scale does not inherit
- Offline decoders, glTF exporters (animations, HD model, PS2 model), in-place curve patcher,
  bit-exact re-encoder
- Full-model swaps including divergent skeletons

**In progress / open:**

- A polished glTF → `.ca` import path ("edit in Blender, press a button, play in game")
- The embedded `.efx` effect images of gadget models (a separate format)

Questions, corrections, or findings of your own? This documentation is distilled from a much larger
set of technical reverse-engineering notes; every claim above traces back to decompiled game code
and/or whole-game file validation. See `CONTRIBUTING.md`.
