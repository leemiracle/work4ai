# Expected Input Layout

The tools expect assets in the game's internal directory structure.

## Car directory layout

```
car_directory/
├── Manifest.xml              required for car_to_glb.py; maps assemblies to textures & materials
├── ManufacturerColors.bin    optional; paint palette (used for base colour in GLB materials)
├── Scene/                    .modelbin mesh files (any nesting depth; found recursively)
│   ├── Exterior/
│   │   ├── Hood/hood_a.modelbin
│   │   ├── Doors/doorLF_a.modelbin
│   │   └── ...
│   └── animations/Mojo/      skeleton & animation files (not yet decoded)
├── Textures/                 car-specific .swatchbin texture files
│   ├── AO/
│   ├── BaseColorAlpha/
│   ├── Normal/
│   └── ...
└── _library/                 (adjacent to car directory, not inside it)
    └── Textures.zip          shared texture library, referenced by most cars
```

The single-file tools (`modelbin_to_glb.py`, `modelbin_to_obj.py`, `swatchbin_to_dds.py`) work on any `.modelbin` or `.swatchbin` file regardless of directory layout. Only `car_to_glb.py` requires the full structure above.

## Library textures

Most car textures live in a shared library rather than in the car's own `Textures/` directory.

> **Important:** The game ships two different `_library` directories. You need the **car** library:
> ```
> media\Cars\_library\Textures.zip    ← this one (17,000+ entries, car textures)
> media\_library\Textures.zip          ← NOT this one (environment textures, not cars)
> ```
> Grabbing the wrong one produces `missing` texture warnings with no converted PNGs. `car_to_glb.py` looks for this ZIP at `<car_dir>/../_library/Textures.zip` by default. If your layout differs, use `--lib-zip` to point at it:

```
python tools/car_to_glb.py cars/BMW_M3E92_08 --lib-zip /path/to/Textures.zip
```

Without the library ZIP, shared textures will be reported as `missing` and skipped; the GLBs will still convert, just without those textures.
