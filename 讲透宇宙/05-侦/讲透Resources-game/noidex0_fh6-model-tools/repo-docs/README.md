# FH6 Model Tools

[![License](https://img.shields.io/badge/license-PolyForm--Noncommercial-blue)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8%2B-3776AB)](https://python.org)

Convert Playground Games' proprietary **burG** binary format, used in **Forza Horizon 6**, into standard interchange formats: glTF 2.0 (GLB), Wavefront OBJ, and DDS textures. Standard library Python 3 only, no pip installs, no dependencies.

## Quick start

```bash
# Single mesh to GLB (Blender, Unity, Unreal, etc.)
python tools/modelbin_to_glb.py <path/to/file.modelbin>

# Single mesh to OBJ
python tools/modelbin_to_obj.py <path/to/file.modelbin>

# Entire car (all assemblies, GLBs + PNG textures)
python tools/car_to_glb.py <path/to/car_directory> --lib-zip <path/to/Textures.zip>

# Texture to DDS
python tools/swatchbin_to_dds.py <path/to/file.swatchbin>
```

Output lands beside the source file by default; pass a second argument for an output directory. `car_to_glb.py` defaults to `out/<CarID>/`. `--lib-zip` points at `Textures.zip` from the game's `media\Cars\_library\`.

## Tools

| Tool | What it does |
|------|-------------|
| `modelbin_to_glb.py` | `.modelbin` → `.glb` (all LODs, skeleton, skinning, normals, UV0) |
| `modelbin_to_obj.py` | `.modelbin` → `.obj` + `.mtl` per LOD |
| `car_to_glb.py` | Car directory → GLBs + PNG textures (reads `Manifest.xml`) |
| `swatchbin_to_dds.py` | `.swatchbin` → `.dds` (BC4, BC5, BC7, R8, R8G8B8A8) |
| `dump_colors.py` | `ManufacturerColors.bin` → sRGB hex + materialbin paths |
| `dump_lightpresets.py` | `LightPresets.bin_debug` → 98 named presets |
| `dump_materialbin.py` | `.materialbin` → carpaint shader parameters |
| `extract_ao_volume.py` | `aovolumetexture.bin` → 3D AO volume as DDS |

Full descriptions, options, and analysis tools: **[docs/tools.md](docs/tools.md)**

## Documentation

| Guide | Content |
|-------|---------|
| [docs/format.md](docs/format.md) | Binary format specification, burG container, chunk types, vertex layout |
| [docs/input-layout.md](docs/input-layout.md) | Expected directory structure and library textures |
| [docs/glb-output.md](docs/glb-output.md) | GLB reference, scene structure, geometry, skinning, materials |
| [docs/tools.md](docs/tools.md) | Full tool descriptions, options, and analysis tools |
| [docs/troubleshooting.md](docs/troubleshooting.md) | FAQ, common issues, and known limitations |
| [docs/research-status.md](docs/research-status.md) | What is decoded and what remains |

## Contributing

Bug fixes and small improvements are welcome, open an issue to discuss before putting time into anything large.

## License

[PolyForm Noncommercial License 1.0.0](LICENSE), free for non-commercial use with attribution. Personal research, hobby projects, education, and charitable use are explicitly permitted. Commercial use requires a separate license.

No game files are included in this repository. You must supply your own assets.

## Disclaimer

This project is an independent reverse-engineering effort for interoperability purposes. It is not affiliated with, endorsed by, or connected to Playground Games, Turn 10 Studios, Microsoft, or any associated entities. All trademarks and copyrights are the property of their respective owners.
