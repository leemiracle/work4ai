# Troubleshooting & Known Limitations

## Troubleshooting

### `car_to_glb.py` reports `skip` or `not-on-disk` assemblies

Not every assembly listed in `Manifest.xml` has a corresponding `.modelbin` on disk. Some are defined in the manifest but stored in compiled containers (`.carbin`) that are not yet decoded. A small skip count is normal.

### `car_to_glb.py` reports `missing` textures

Shared textures could not be found. First, check you are using the right `Textures.zip`: the game ships two, and the car library is at `media\Cars\_library\Textures.zip`, not `media\_library\Textures.zip` (which is environment textures). Then pass it with `--lib-zip` or place it at `<car_dir>/../_library/Textures.zip`.

### `modelbin_to_glb.py` prints "Skipping: no VerB chunk"

The file is not a mesh. It is likely a skeleton-only `.modelbin` (e.g. `<carid>_skeleton.modelbin`), a material definition, or another non-mesh burG container. This is expected and harmless.

### BC7 textures only appear in `textures_sidecar.json`, not as PNG

BC7 is a complex block-compressed format with 8 encoding modes. The tools do not include a pure-Python BC7 decoder. Convert the DDS files manually with [DirectXTex](https://github.com/microsoft/DirectXTex) (`texconv`) or [AMD Compressonator](https://github.com/GPUOpen-Tools/Compressonator), then hook up the resulting PNGs using the paths in `textures_sidecar.json`.

### GLB looks inside-out in Blender

The face orientation may appear inverted depending on Blender's viewport settings. Enable **Viewport Overlays → Face Orientation** ; exterior faces should be blue. If faces are consistently red, file a bug.

### Floating shapes above the mesh (bone display)

Skinned GLBs include an armature (skeleton). Blender renders each bone as an octahedral shape at its pivot point. These float above the mesh because they mark mechanical hinges and articulation axes, not surface vertices. To clean up the viewport: select the armature in the outliner, go to **Object Data Properties** (green stick-figure icon) → **Viewport Display** → change **Display As** from Octahedral to **Stick**, or hide the armature via the eye icon.

### Multiple overlapping meshes (all LODs visible)

The GLB contains all 6 LOD meshes as separate objects. They all render at once in Blender. Hide lower-LOD objects via the outliner eye icons (look for `hood_a_LOD1` through `hood_a_LOD5`) to see only the full-detail LODS0.

### Mesh is tiny, at the origin, or stretched across the scene

This usually means the position bounding box was not applied correctly. Each LOD has its own BBox for SNORM16 decode; if the converter picked the wrong one, coordinates will be off. Verify you are using the latest version of the tools.

## Known limitations

### No tangent data in GLBs

Tangents must be recalculated in Blender: select the mesh, then **Mesh → Normals → Recalculate Outside**. The source data carries world-space anisotropy vectors for the car paint shader, not UV-space tangents.

### BC7 textures are not decoded

Base-colour and RoughMetalAO textures in BC7 format are listed in `textures_sidecar.json` rather than converted to PNG. Use [DirectXTex](https://github.com/microsoft/DirectXTex) or [AMD Compressonator](https://github.com/GPUOpen-Tools/Compressonator) to convert the DDS files manually.

### PBR roughness/metalness are heuristic

Values are inferred from materialbin filenames (`_met_` → metallic, `_solid_` → non-metallic) rather than read from shader parameters. The per-colour PBR scalars in the materialbin MTPR chunk are decoded but not yet wired to glTF exports.

### No animation export

Skeleton bones are exported in bind pose only. Animation clips (`.skeld` / `.clipd`) remain undecoded.

### One UV channel only

UV0 (primary surface UVs) is exported. UV1-UV3 are present in the source but their semantics are not decoded.
