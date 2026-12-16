# Research Status

This project is the result of systematic reverse-engineering across three reference cars (BMW M3 E92, Ferrari 512 S, Peel P50) and validated against the full 638-car Forza Horizon 6 roster.

## Decoded and verified

- Swatchbin textures (8 format IDs, 200+ files verified)
- Modelbin geometry (positions, normals, UV0, index buffers, 6 LODs)
- Skeleton hierarchy (61 bones, bind-pose matrices)
- Skinning weights (2-bone influence, direct bone index encoding)
- Materialbin carpaint parameters (5 groups, primary + glancing-flop RGB)
- ManufacturerColors.bin (v1 and v2+ formats, 638-car corpus)
- LightPresets.bin_debug (98 named presets, TLV property stream)
- Autovista POI XML (`.avpins`)
- AO volume textures (TVOA format, BC4-encoded 3D grid)

## Open research (contributions welcome)

- `.skeld` / `.clipd` skeleton animation formats
- LDFB hash function (known pair: `"Amber_Halogen"` → `0xBCA76F37`)
- `.carbin` compiled car container
- `physicsdefinition.bin`
- Non-carpaint materialbin MTPR structure
- UV1/UV2/UV3 channel semantics
