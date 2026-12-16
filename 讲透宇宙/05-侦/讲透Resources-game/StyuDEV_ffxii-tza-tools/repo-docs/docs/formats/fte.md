# `@FTE` — texture upload table (PS2 textures)

**In plain words:** the PS2 textures, stored the way the PS2 graphics chip wanted them. On PC the HD `.dds.phyre` textures are what you see; this chunk is still the authority on texture slots.

> Status: **solved** — descriptor layout, preload list and the swizzled pixel
> payload all decoded. 1044/1044 carrier files parse clean (2127
> descriptors); 2126/2126 texture slots decode to images.
>
> Validated on: 1044/1044 carrier `.cm` files (2127 descriptors, 2126/2126
> slots decoded).

Present in 1044/1066 `.cm` (up to ~94 KB), `sub_count` = texture count.
Together with `@FCT` ([`fct.md`](fct.md)) this is the **emulated-GS texture
pipeline**: `@FTE` carries the PS2-era swizzled pixel data and per-texture GS
upload descriptors, `@FCT` the matching palettes. The game uploads, per
entity per frame, only the `(slot, clut)` pairs the active `@FOR` action
draws, into a 256-entry texture cache keyed by texture UID.

On PC the textures that render are the HD `.dds.phyre` files
(`tex_<slot>_clut_<clut>_<model>_<part>`); this chunk is the legacy source
and the authoritative slot table.

## Layout (offsets from chunk start)

| Offset | Type | Name | Description | Status |
|--------|------|------|-------------|--------|
| `0x30` | byte | `preload_count` | slots uploaded on every build even if the action's streams don't reference them (0 for 977/1044 files, up to 4 — e.g. Vaan preloads slot 4, the eye-blink strip patched by the `@FCP` texanim system) | solved |
| `0x31` | byte[] | `preload_slot_ids` | the preloaded slot numbers | solved |
| `0x40` | 32 B × sub_count | `descriptors` | one GS upload descriptor per texture slot. **Slot `s` is the descriptor at index `s`** (`0x40 + 0x20·s`): the game resolves a `@FOR` slot selector positionally, never through the UID | solved |

## Descriptor (32 bytes)

| Offset | Type | Name | Description | Status |
|--------|------|------|-------------|--------|
| `0x00` | u32 | `gs_footprint` | GS VRAM bytes reserved for the texture (page-rounded) | solved |
| `0x04` | u16 | `width` | texels (power of two) | solved |
| `0x06` | u16 | `height` | texels | solved |
| `0x08` | u16 | `tex_psm` | GS pixel format: `19` = PSMT8 (8-bit paletted, 2081 slots), `20` = PSMT4 (4-bit, 45 slots) — the only two values | solved |
| `0x0A` | u16 | `transfer_rrw` | TRXREG transfer-rect width in PSMCT32 units (`width/2` for PSMT8) | solved |
| `0x0C` | u16 | `transfer_rrh` | transfer-rect height | solved |
| `0x0E` | u16 | `transfer_psm` | always `0` = PSMCT32 | solved |
| `0x10` | u32 | `reserved` | `0` in all 2127 descriptors | solved |
| `0x14` | u32 | `dma_len` | source byte count (`width·height·bpp/8`) | solved |
| `0x18` | u32 | `data_offset` | swizzled pixel payload, relative to the chunk start | solved |
| `0x1C` | u32 | `texture_uid` | `(category_char << 24) \| (model_number << 4) \| slot` — `0x63003EC0` = `'c'`, 1004, slot 0. HD head parts carry `'f'` ids into the shared face library. The full value is the **texture-cache sharing key** (two entities naming the same UID upload the sheet once). The low 4 bits repeat the slot number by naming convention only; on `b0006` (17 descriptors) the nibble wraps and descriptor 16 repeats the UID of descriptor 0 | solved |

## Pixel payload

The bytes are the **PSMCT32-space raster** of the sheet as the GS stores it
(the PS2 wrote indexed textures through a 32-bit transfer):

- **PSMT8**: classic GS PSMT8-from-PSMCT32 deswizzle; 256-color palettes are
  read in CSM1 order (bit 3 / bit 4 index swap). Validated 0.956 greyscale
  correlation against the V-flipped, downscaled PC HD redraw of Vaan's body.
- **PSMT4**: row stride = `max(w,128)/2` CT32 pixels (`max(w,128)·2` bytes); a
  128×128-texel page occupies a 64×32 CT32 tile; pages tile left-to-right
  (+256 bytes) and top-to-bottom (+32 CT32 rows). Texel `(x,y)` → CT32 row
  `pageY·32 + (locX>>5)·8 + posY(y)`, column
  `pageX·64 + (locY>>4)·8 + ((x+swap)&7)`, byte `(x>>3)&3`, nibble
  `(y>>1)&1`. 16-color palettes are stored linearly (no CSM1 swap). One
  exception: partial-page sheets (`w≤128, h<128`) pack tight with `h`-based
  strides. Validated 0.87-0.998 against the PC redraws.
- PS2 alpha `0x80` = opaque (scale ×2 to 8-bit).
- The PC textures are **V-flipped** relative to the PS2 sheets (consistent
  with the `@FDM` bottom-origin UV convention of the era files; the few
  TZA-rewritten meshes are the exception, [`fdm.md`](fdm.md)).

`b0006`'s duplicated UID is a cache-key collision, not a slot collision: all
17 sheets are addressable by slot, and the PC port ships 17 matching
`tex_0..tex_16` files. In the game both descriptors would share one
texture-cache entry (a static reading of the cache code, not observed live).

## Cross-chunk references

- `@FOR` `slot_selector` → descriptor index ([`for.md`](for.md)).
- `@FCT` records pair with descriptors through `texture_uid`.
- `@FCP` texanim records name source/target slots and the sheets' PS2
  buffer widths ([`fcp.md`](fcp.md)).

## Tools

`dump_cm_textures.py` — `--list` descriptors, `--png OUTDIR [--row N]`
(one RGBA PNG per `(slot, clut)` used by the model's draw streams),
`--segmap` (per-segment `(slot, clut)` map of an `@FOR` action).
