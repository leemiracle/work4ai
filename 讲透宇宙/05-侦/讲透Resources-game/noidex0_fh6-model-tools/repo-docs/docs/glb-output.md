# GLB Output Reference

When you open a converted `.glb` in Blender or another viewer, here is what to expect.

## Scene structure

**Bone nodes:** named by their in-game bone name (`boneHood`, `boneDoorLF`, `root`, etc.). 61 bones total for a full skeleton, arranged in the original parent-child hierarchy. Static meshes (no skeleton) omit bone nodes entirely.

Bone display shapes (octahedrons) float above the mesh surface. This is correct: they mark mechanical pivot points (hinges, wheel hubs, pedal anchors), not surface vertices. Hide the armature or switch to **Object Data → Viewport Display → Display As: Stick** to reduce visual clutter.

**Mesh nodes:** one per LOD, named by the LOD label (`hood_a_LODS0`, `hood_a_LOD1`, ... `hood_a_LOD5`). Lower numbers = higher detail. All LOD meshes are visible simultaneously. Hide lower LODs via the outliner eye icons to see only the full-detail LODS0.

## Geometry

- Positions, normals, and UV0 (primary texture coordinates) on every mesh.
- Triangle indices (winding order already reversed) for glTF's right-handed coordinate system.
- Bounding box metadata: `min`/`max` arrays on all POSITION accessors.

## Skinning

On assemblies with moving parts (doors, hood, trunk, wipers):

- `JOINTS_0` accessor: 2 bone indices per vertex (remaining 2 zero-padded).
- `WEIGHTS_0` accessor: 2 blend weights per vertex, normalised to sum to 1.0.
- Mesh nodes reference a shared `skin` that links to the skeleton and inverse bind matrices.
- Inverse bind matrices are computed from world-space bone positions (parent chain accumulated).

Rigid single-bone meshes (e.g. `boneHood` only) use a single root bone; multi-bone assemblies (e.g. doors with hinge anchors) use the full 2-bone influence.

## Materials

- PBR metallic-roughness workflow (`pbrMetallicRoughness`).
- `baseColorFactor` from the car's paint palette where available; otherwise white.
- `metallicFactor` and `roughnessFactor` inferred from material name (see limitations below).
- Texture URIs point to `textures/*.png` for converted AO and normal maps.
- `doubleSided: true` on all materials (car panels are often single-faced but viewed from both sides in engine).

## glTF metadata

- `asset.generator`: `"modelbin_to_glb.py"`.
- `asset.version`: `"2.0"`.
