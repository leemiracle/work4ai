# Tools

All tools require Python 3 standard library only: `struct`, `math`, `pathlib`, `json`, `zlib`. No pip installs, no dependencies.

## Mesh converters

### modelbin_to_glb.py

Converts a `.modelbin` mesh to glTF 2.0 binary (GLB), import in Blender, Unity, Unreal, Godot, or any glTF viewer.

```
python tools/modelbin_to_glb.py <file.modelbin> [output_dir]
```

Outputs one `.glb` per assembly with all LODs as named meshes, a 61-bone skeleton (for skinned assemblies), skinning weights (JOINTS_0 + WEIGHTS_0), normals, and UV0. Accepts an optional `material` dict from `car_to_glb.py` to embed PBR material and texture URIs.

### modelbin_to_obj.py

Converts a `.modelbin` mesh to Wavefront OBJ.

```
python tools/modelbin_to_obj.py <file.modelbin> [output_dir]
```

Each LOD becomes a separate `.obj` / `.mtl` pair plus a `_info.txt` summary. Per-LOD bounding boxes are printed to the summary. A `_weights.json` sidecar exports skinning data (bone indices and weights per vertex) for assemblies that have an MBuf chunk.

### car_to_glb.py

Batch-exports a full car from `Manifest.xml`.

```
python tools/car_to_glb.py <car_dir> [output_dir]
```

Reads `Manifest.xml` and exports every assembly in the car as a GLB with PBR materials. Converts BC4/R8 AO maps and BC5 normal maps to PNG (stdlib only). BC7 base-colour textures are listed in a `textures_sidecar.json` for manual hookup. Default output: `out/<CarID>/`.

Uses `ManufacturerColors.bin` (when present) for `baseColorFactor`. Roughness and metalness are heuristically set from material filenames.

Options:

| Flag | Purpose |
|------|---------|
| `--lib-zip <path>` | Path to `_library/Textures.zip` (default: `<car_dir>/../_library/Textures.zip`) |
| `--quiet`, `-q` | Suppress per-file status lines |

## Texture converter

### swatchbin_to_dds.py

Converts a `.swatchbin` texture to DDS.

```
python tools/swatchbin_to_dds.py <file.swatchbin> [output_dir]
```

Format auto-detected from the TXCH metadata header. Supported formats: BC4_UNORM (AO/splatter), BC5_UNORM (normal maps), BC7_UNORM (base colour), R8_UNORM (AO), R8G8B8A8_UNORM (wiper masks), R16G16B16A16_UNORM (ProxyLOD). Also writes a `.pgm` sidecar for R8_UNORM and BC4_UNORM textures so you can inspect them without a DDS viewer.

## Analysis and dumping tools

### dump_colors.py

```
python tools/dump_colors.py <ManufacturerColors.bin> [--csv]
```

Decodes paint palette colours as sRGB hex, linear RGB, and materialbin path. `--csv` for machine-readable output. Handles v1 and v2+ formats across all 638-car variants.

### dump_lightpresets.py

```
python tools/dump_lightpresets.py <LightPresets.bin_debug> [--verbose]

Dumps all 98 named light presets with decoded TLV properties (RGB colour, intensity, cone angles, flags). `--verbose` prints raw TLV tags.

### dump_materialbin.py

```
python tools/dump_materialbin.py <file.materialbin> [--hex]
```

Decodes carpaint shader parameters: primary RGB, glancing-flop RGB, and PBR scalars (5 parameter groups). `--hex` prints the raw MTPR payload bytes.

### extract_ao_volume.py

```
python tools/extract_ao_volume.py <aovolumetexture.bin> [--slices]
```

Extracts the BC4-encoded 3D ambient occlusion volume (128×64×128 voxels) as a DDS volume texture. `--slices` writes debug PGM files for each Z-slice.
