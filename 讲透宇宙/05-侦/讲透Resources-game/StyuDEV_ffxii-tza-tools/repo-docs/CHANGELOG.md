# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/) and the
project adheres to [Semantic Versioning](https://semver.org/).

## [0.2.0] - 2026-09-02

The `.cm` model container is now decoded end to end (mesh, textures,
palettes, every parameter block), the last unknown region of `.ca` (the
`@FMN` trailing block) is resolved, and three new `.cm` tools ship. Every
spec sheet in `docs/formats/` was rewritten from the current internal notes.

### Added

- `dump_cm_mesh.py` — full `@FDM` PS2 mesh decoding: the chunk holds the
  complete PS2-era model (positions, normals, UVs, vertex colors, skin
  weights, triangle strips) as VIF display lists. Decodes, validates and
  exports it (`--glb`/`--obj` per LOD, with the X-mirror pass baked). Verified
  on all 1045 carrier files with 0 errors. `--glb` writes COMPLETE PS2 models:
  bind skeleton + skinning, vertex colors, and per-segment PS2 textures
  embedded as PNG, with the game's pair-swap rule applied (render types 2/5
  bind their alternate texture pair as diffuse). `--no-skin` / `--no-tex` to
  opt out; `--action N` selects the outfit.
- `dump_cm_textures.py` — PS2 texture extraction: decodes the `@FTE` pixel
  sheets (GS PSMT8 and PSMT4 deswizzles, every sheet shape under one unified
  model) with their `@FCT` palettes (CSM1 order for 256-color, linear
  16-color, 4 status rows) to PNG, and maps each mesh segment to its
  (texture, clut) pair through the `@FOR` draw streams. Full-corpus sweep:
  2126/2126 texture slots decode clean.
- `dump_cm_texanim.py` — decoder for the `.cm` `@FCP` texture-animation table
  (eye blink / facial patches): which strip texture patches which face
  texture, the destination rectangle, the cells and the frame sequences.
  Whole-game validated: 1066/1066 `.cm` files, 0 errors.
- `dump_cm_for_table.py` — decodes the `@FOR` action table: header, texture
  variant table per variant, selector → slot resolution, and every action's
  draw streams (match keys + per-draw texture variant).
- `decode_ca.py --commands` / `--validate-commands` — full `@FMC`
  command-script decoder (per-track streams, frame-stamped groups, every
  opcode labeled with its runtime handler, known operands decoded).
  Whole-game validated: 3164 files, 31 942 chunks, 1 712 307 commands,
  0 errors, 0 unaccounted bytes.
- `decode_ca.py` — `@FMN` constant-channel pool decoding: each track now
  reports a `constants` dict (channel → float) resolved from the trailing
  pool, alongside the curve indices.
- `dump_cm_bindpose.py` now decodes the per-bone bind scale component
  (`@FTR` flags bit 29).
- `decode_dds_phyre.py` reads cube maps (`PTextureCubeMap`) and writes a
  6-face cube DDS; exposes `read_header()`, `read_texture()` and
  `level_sizes()` for other tools.
- `decode_fx_phyre.py` — extracts named render passes and their serialized
  D3D11 blend / depth / rasterizer states from the game's `.fx.phyre`
  effects (character and map technique tables).
- `export_glb.py`: vertex colors (`COLOR_0`), `TANGENT` attribute (the
  character shader rebuilds its normal from tangent + binormal), HD close-up
  part models (`chr/high`, `h<id>_XY`) with their own skeleton and textures
  (134/134 parts), root extras `ffxii_texanim` (the model's blink table with
  pixel rectangles) and `ffxii_channel_bones` (the claimed secondary bones).
- `docs/formats/`: `@FMN` spec — `+0x54` is the 4-aligned end offset of the
  track table and the start of the CONSTANT-CHANNEL VALUE POOL (dense
  track-table words with bit 15 set reference it); every shipped file uses
  the dense layout; the pool holds absolute local channel values applied at
  clip entry — which is NOT always the bind pose; `add_*` motions are deltas.
- `docs/formats/`: `@FMW` spec — every remaining unknown field resolved
  (curve-entry flags and block first byte = motion duration in frames;
  reserved zeros; the 28-byte extension records are authoring anchors skipped
  by the runtime, safe to strip).
- `docs/formats/`: `@FMC` spec — the full opcode map (track begin `0x00`,
  locomotion selector `0x0B`, channel-group command `0x13`, weapon attach
  request `0x15`, entity fade `0x23`, and every registered effect callback),
  the finalize whitelists, and the per-tick group semantics.
- `docs/formats/`: `@FRM` spec — all five payload dwords decoded (bind
  record, extended-motion table, blend-curve bank, aux and spatial blocks
  with their runtime-read offsets), and proof that the blend-curve bank cache
  is dead code on the PC build (safe to ignore when authoring `.ca` files).
- `docs/formats/`: `@FCP` spec — the full 0x40-byte header (subsection words
  0-10, size word 18, version gate 25, reference-bone priority list 29-31,
  PS2-era weapon metadata), the per-model stat table (walk/threshold/run
  speeds with their script getter names, turn speed and thresholds, model
  height, hitbox extents, flight hover height, attack-reach pairs,
  camera-proximity fade, turn-duration scales, and the fields with no PC
  reader), the spatial-defaults block with the dynamic-light definition, the
  channel-group state template and sway-physics layout, the anchor-point
  table, the effect-group table, the bone-trail config, the weapon
  effect-trail table (byte-patching its 64 color bytes re-colors a weapon's
  swing trail in game), the lens block (vestigial on PC), and the full
  texture-animation table with its bottom-left PS2 coordinate convention and
  the PC palette-variant rule.
- `docs/formats/`: `@FTR` spec — bone-block flags fully mapped: bits 9-19 =
  the chain-successor bone id, bit 29 = per-bone uniform bind scale, the
  `+0x38` aux word; the bone-count copy at `+0x30` the runtime iterates.
- `docs/formats/`: `@FDM` spec — the complete PS2 mesh tree (LOD sections,
  16-byte level-1 entries with the mirror flag and material alpha, the
  byte-exact level-2 effect-record header, the 0x1C sub-records with
  `render_type << 4 | influences−1`, the VIF block layout, 12.4 fixed-point
  UVs on a virtual 256-unit grid), and the proof that TZA's PC meshes reuse
  the PS2 vertex positions bit-identically.
- `docs/formats/`: `@FOR` spec — the effect item count byte, the per-action
  uniform model scale, the outfit/color selection chain (authored per spawn
  in the area file), the flags bank = the HD close-up draw bank (bijective
  with the part's mesh segments), the alternate pair used by reflective
  segments, and the unreferenced "+2000" detail sheets (free texture slots
  for retextures).
- `docs/formats/`: `@FTE` spec — full 32-byte descriptor layout (GS
  footprint, size, PSMT8/PSMT4 format, transfer rect, DMA length, payload
  offset, texture UID whose low 4 bits are the slot), the preload-slot list,
  and the swizzled payload layouts.
- `docs/formats/`: `@FCT` spec — fully decoded: one 16-byte record per
  palette with FOUR tint rows (normal + 3 battle-status flashes), paired with
  its texture through a shared UID. The old "compiled material / collision"
  hypothesis is dead.
- `docs/formats/`: 45 self-animated prop models documented (16 treasure
  chests + 29 firearms embed their motion chunks inside the `.cm`; a `.cm`
  can be fully self-animated).
- `CONTRIBUTING.md` and an issue template; the repository now publishes
  tagged releases (retroactive v0.1.0, this v0.2.0).
- `dump_cm_mesh.py` reads the per-segment alpha-test threshold from the
  `@FDM` flag byte instead of assuming 0.75, and follows the PS2 alpha
  pipeline (`AFAIL = FB_ONLY`): segments with authored mid alpha ship as
  BLEND with the depth threshold in extras `ffxii_aref` instead of a hard
  MASK that painted translucent veils opaque (m1015, m1027, m1053); vertex
  alpha is carried as `COLOR_0.w`.
- `dump_cm_mesh.py` embeds the reflection-layer spheremap of render types
  2/5 (the file's primary pair, extras `ffxii_ref_tex`) so renderers can
  replay the reflection pass, and detects the nine TZA-rewritten meshes
  whose UV V axis is top-origin (`--pc-ref`).
- `dump_cm_mesh.py --glb` embeds the animations of the sibling `.ca` files
  (`--no-anims` to skip) and applies the resting eye-blink cell to the
  decoded face sheets.
- `dump_cm_mesh.py` pairs mirror-side bones structurally (through the
  parent's or child's twin) when both sides bind at the mirror plane, and
  keeps the chain-mirror skin on ambiguous superposed vertices (the Demon
  Wall's mirrored hands were skinned to a mix of both arms).
- Both exporters ship twin-face sheets (coincident duplicated triangles with
  opposite normals, one art per side) on single-sided primitives, splitting
  off single-sided rims: the two stacked faces z-fought in any depth-tested
  renderer.
- `export_glb.py` sets the cull state per segment from the segment's own
  shader variant (clip segments are culled like in game) and carries the
  segment's GS blend equation in the material extras.
- `export_glb.py` restores continuous tiling UVs from the sibling `.cm`; the
  `.dae` stores per-vertex UVs wrapped into [0,1], which smeared tiled
  surfaces across tile seams.
- `docs/formats/fdm.md`: the per-segment alpha reference and the PS2 alpha
  test (`GREATER AREF`, `AFAIL = FB_ONLY`); the level-2 parameter pair
  confirmed as the GS `ALPHA` register payload, a PS2-only fact (the PC
  blend is its fixed technique); `key_b` of a `@FOR` draw record indexes the
  segment's level-2 pointer table; reflection types draw two colour layers;
  nine TZA-rewritten meshes store their UV V axis top-origin; twin-face
  sheets and per-segment clip culling; draw order = stream order.
- `docs/formats/for.md`: the draw-stream order is the submission order and
  the last-submitted segment wins depth ties; the request builder swaps the
  two texture pairs on reflection draws.
- `docs/formats/fef.md`: on PC the engine binds a pre-converted companion
  `effect_finish/jp/chara/h<NNNN>.efx` appended after the `.cm`, not the
  chunk itself; full model-to-companion table (144 models, 125 files).
- `docs/formats/fcp.md`: two camera framing boxes in the spatial-defaults
  subsection; stat fields f49/f50 are the enemy orbit-sidestep parameters;
  refined sway-physics record summary.
- `docs/formats/fmc.md`: operands of op `0x01` (transition control) and op
  `0x2C` (blend with priority).
- `docs/formats/`: every sheet opens with a plain-words paragraph and carries
  a per-field status column and a `Validated on: N/N files` line; the index
  gains a glossary of PS2 terms; nine diagrams (six animated SVG) illustrate
  the container, the tools, the curves, the outfit table and the eye blinks.
- `phyre_materials.py` and `phyre_reflection.py` ship with the repository
  (`export_glb.py` needs them for per-segment materials).

### Changed

- README title is now the repository name, and the description states the
  real scope (animations, models, HD `.phyre` assets; more formats to come)
  instead of `.ca`/`.cm` only.
- `decode_ca.py` — `@FMC` opcode `0x23` relabeled `entity_fade` (was
  `blend_callback`): it ramps the entity's opacity toward a target at a given
  rate. Opcode `0x15` relabeled `weapon_attach_request` (was
  `set_render_flags`): it re-seats the attached weapons during the
  draw/sheathe scripts.
- `export_glb.py` / `dump_cm_mesh.py` — alpha classification is now exact
  per the engine's serialized render states: Clip render types export MASK
  0.5, sheets with authored mid alpha export BLEND, binary sheets keep MASK;
  materials are double-sided when the referenced shader variant rasterizes
  with CullMode NONE; the verdict is per segment from the texels its UV
  footprint covers.
- `export_ca_gltf.py` / `export_glb.py` — channel-claimed secondary bones
  (e.g. Fran's ponytail and ears) are held at bind like the game does instead
  of playing their authored curves; merged l/r locomotion cycles bake the
  engine's exact 6-frame crossfade at both junctions.
- `docs/formats/fef.md` — the `@FEF` payload is a complete embedded EFX
  effect container (magic `EFX0010`, byte-exact size on every chunk); the
  earlier "binds a BGM/ambient audio channel" wording is withdrawn to
  unverified.
- Every tool answers `-h` / `--help` (the hand-parsed ones opened the flag as
  a file name).
- README rewritten around three entry points (learn, view, build a tool),
  with a diagram of the pipeline.

### Fixed

- `export_glb.py` shipped without its `phyre_links.py` dependency in 0.1.0,
  so the public copy could never skin a model — it silently fell back to an
  unskinned, unanimated mesh. The module is now included; skinned + animated
  exports work out of the box.
- `export_ca_gltf.py` — `trn_l`/`trn_r` pairs are no longer merged as gait
  half-cycles: they are two independent opposite turn clips (the root yaw is
  applied by the engine at the model's turn rate, not stored in the curves).
- `export_ca_gltf.py` — the claimed-bone walk is an exact mirror of the
  engine's (single-node groups claim nothing, the last node never): the
  previous version over-claimed and froze some spines at bind.
- `export_glb.py` — per-segment texture assignment follows the `.cm` `@FOR`
  draw streams; reflective segments use the draw's alternate pair as diffuse
  and are no longer alpha-masked; the reflection overlay is kept on the 21
  reflective monsters whose spheremaps ship `_n`/`_spec` siblings; HD
  close-up parts take their textures from the `@FOR` flags bank; fur/hair
  atlases export as MASK double-sided; vertex-color alpha is part of the
  alpha verdict (hair strand-tip fades); multi-outfit NPC models export only
  the selected action's segments (`--action N`); standalone exports of
  pooled-texture families pick the model's own texture through its `.ah`;
  GLB assembly is no longer O(n²) (~28× faster, ~40 % smaller).
- `dump_cm_mesh.py` — sub-record ownership follows each effect-record
  header's explicit offset list (14 models had segments textured with the
  wrong sheet); the mirror flag is tested on bit 0 (39 segments with a
  non-default material alpha missed their mirror pass); reflective segments
  with the clip render type keep the engine's alpha-test cutoff; only the
  segments referenced by the action's draw stream are exported (53 models
  rendered every outfit stacked); the `--pc-ref` mirror-skin join
  disambiguates coincident vertices by normal.
- `dump_cm_textures.py` — the `@FCT` stride field can lie on 16-color cluts
  (the stride is derived from the record offsets); tall (128×256) and wide
  (256×128) PSMT4 sheets unswizzle correctly; 256-color CLUTs recorded as 4
  rows of 0x200 bytes are really 2 rows of 0x400.
- `docs/formats/fdm.md` — sub-record byte `+0x19` low nibble is
  (bone influences − 1), not a GS blend-equation index; high nibble 1 means
  alpha-test (Clip), not alpha-blend.
- `docs/formats/fmw.md` — the motion-naming note no longer lists `trn` pairs
  as chainable half-cycles.
- `dump_cm_textures.py` / `dump_cm_for_table.py`: a `@FOR` slot selector
  resolves the `@FTE` descriptor by position; the previous key (low 4 bits of
  the texture UID) wraps on the one model with 17 sheets.
- `dump_cm_textures.py` deswizzles PSMT8 sheets at the 32-px buffer pitch
  and crops to the declared size; narrow sheets (blink strips) came out
  scrambled.
- `docs/formats/fte.md` / `for.md`: texture slots are positional, the UID
  nibble is a naming convention (it wraps on b0006: a UID collision, not a
  slot collision).
- `docs/formats/fcp.md`: f49 and f50 do have a PC reader (the approach AI);
  only f38/f39/f47 remain unread.
- `docs/formats/fdm.md`: the blanket "13/17 shader variants are double-sided"
  export advice is replaced by the per-segment rule.

## [0.1.0] - 2026-08-12

### Added

- Format spec sheets (`docs/formats/`): the `@FRP` container and every chunk
  of `.ca` (`@FMC`, `@FMN`, `@FMW`, `@FRM`) and `.cm` (`@FCP`, `@FTR`,
  `@FDM`, `@FOR`, `@FTE`, `@FCT`, `@FEF`), with cross-reference hazard map.
- `decode_ca.py` — full `.ca` decoder (validated: 3164/3164 files,
  58.1M keyframes, 0 errors); chunk lister for `.cm`.
- `encode_ca.py` — `.ca` re-encoder with custom keyframe overrides
  (bit-exact round-trip on every game file).
- `patch_ca_curve.py` — in-place curve shift/amplify.
- `export_ca_gltf.py` — `.ca` → `.glb` (skeleton + one animation per motion).
- `frp_tool.py` — split/pack any `.ca`/`.cm` section by section with
  cross-chunk safety warnings (byte-identical round-trip proven on all
  3164 `.ca` + 1066 `.cm`).
- `dump_cm_skeleton.py` / `dump_cm_bindpose.py` — skeleton tree and rest pose.
- `export_glb.py`, `decode_phyre_mesh.py`, `decode_dds_phyre.py` — model and
  texture exporters for the DX11 `.dae.phyre` / `.dds.phyre` files.
- `model_names.json` — model id → official display name (471 models).
- `docs/character-animations.md` — beginner-friendly guide to FFXII TZA
  character animations.
