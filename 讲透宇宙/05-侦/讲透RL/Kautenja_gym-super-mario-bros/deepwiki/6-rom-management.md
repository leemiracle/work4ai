<!-- source: DeepWiki mcp.deepwiki.com · repo Kautenja/gym-super-mario-bros · page 6 ROM Management · fetched 2026-12-07 -->

# ROM Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_super_mario_bros/_roms/__init__.py](gym_super_mario_bros/_roms/__init__.py)
- [gym_super_mario_bros/_roms/decode_target.py](gym_super_mario_bros/_roms/decode_target.py)
- [gym_super_mario_bros/_roms/rom_path.py](gym_super_mario_bros/_roms/rom_path.py)
- [gym_super_mario_bros/_roms/super-mario-bros-2-downsample.nes](gym_super_mario_bros/_roms/super-mario-bros-2-downsample.nes)
- [gym_super_mario_bros/_roms/super-mario-bros-2.nes](gym_super_mario_bros/_roms/super-mario-bros-2.nes)
- [gym_super_mario_bros/_roms/super-mario-bros-downsample.nes](gym_super_mario_bros/_roms/super-mario-bros-downsample.nes)
- [gym_super_mario_bros/_roms/super-mario-bros-pixel.nes](gym_super_mario_bros/_roms/super-mario-bros-pixel.nes)
- [gym_super_mario_bros/_roms/super-mario-bros-rectangle.nes](gym_super_mario_bros/_roms/super-mario-bros-rectangle.nes)
- [gym_super_mario_bros/_roms/super-mario-bros.nes](gym_super_mario_bros/_roms/super-mario-bros.nes)

</details>



This document describes how the gym-super-mario-bros package manages Nintendo Entertainment System (NES) ROM files. This includes selecting the appropriate ROM file based on game type and visual mode, as well as translating world-stage specifications to internal game representations. For information about visual differences between ROM modes, see [ROM Modes](#5.2).

## ROM Files and Modes

The package includes several ROM files with different visual characteristics:

| ROM File | Description |
|----------|-------------|
| super-mario-bros.nes | Original Super Mario Bros game |
| super-mario-bros-pixel.nes | Modified version with pixelated graphics |
| super-mario-bros-rectangle.nes | Modified version with rectangular elements |
| super-mario-bros-downsample.nes | Downsampled version of the original |
| super-mario-bros-2.nes | Super Mario Bros 2: The Lost Levels |
| super-mario-bros-2-downsample.nes | Downsampled version of Lost Levels |

The available ROM modes differ between the original game and The Lost Levels:

| Mode | Description | Original SMB | Lost Levels |
|------|-------------|--------------|-------------|
| vanilla | Original graphics | ✓ | ✓ |
| pixel | Pixelated graphics | ✓ | ✗ |
| rectangle | Rectangular graphics | ✓ | ✗ |
| downsample | Reduced resolution | ✓ | ✓ |

Sources: [gym_super_mario_bros/_roms/rom_path.py]()

## ROM Path Resolution

### ROM Path Dictionary Structure

The system uses a dictionary mapping in `rom_path.py` to associate game type and visual mode with specific ROM files:

```python
_ROM_PATHS = {
    # the dictionary of lost level ROM paths
    True: {
        'vanilla': 'super-mario-bros-2.nes',
        'downsample': 'super-mario-bros-2-downsample.nes',
    },
    # the dictionary of Super Mario Bros. 1 ROM paths
    False: {
        'vanilla': 'super-mario-bros.nes',
        'pixel': 'super-mario-bros-pixel.nes',
        'rectangle': 'super-mario-bros-rectangle.nes',
        'downsample': 'super-mario-bros-downsample.nes',
    }
}
```

### ROM Path Selection Process

The `rom_path` function determines the absolute path to the appropriate ROM file:

```mermaid
flowchart TD
    A["rom_path(lost_levels, rom_mode)"] --> B{"lost_levels type check"}
    B -->|"not bool"| C["TypeError: 'lost_levels must be of type: bool'"]
    B -->|"is bool"| D{"ROM lookup"}
    
    D -->|"Try _ROM_PATHS[lost_levels][rom_mode]"| E{"Lookup result"}
    E -->|"KeyError"| F["ValueError: 'rom_mode not supported!'"]
    E -->|"Success"| G["Get ROM filename"]
    
    G --> H["Build absolute path with os.path.join"]
    H --> I["Return ROM path"]
```

Sources: [gym_super_mario_bros/_roms/rom_path.py:22-49]()

## Level Targeting System

The `decode_target` function translates world-stage specifications (e.g., World 1-1) to the internal area representation used by the game.

### Target Decoding Process

```mermaid
flowchart TD
    A["decode_target(target, lost_levels)"] --> B{"Parameter validation"}
    B -->|"target is None"| C["Return None, None, None"]
    B -->|"target not tuple"| D["TypeError"]
    B -->|"target is tuple"| E["Extract target_world, target_stage"]
    
    E --> F{"Validate world and stage"}
    F -->|"Invalid type/value"| G["Raise TypeError/ValueError"]
    F -->|"Valid parameters"| H["target_area = target_stage"]
    
    H --> I{"Game-specific adjustments"}
    I -->|"Original SMB"| J{"World in {1,2,4,7} and stage ≥ 2?"}
    I -->|"Lost Levels"| K{"World in {1,3} and stage ≥ 2?"}
    
    J -->|"Yes"| L["target_area += 1"]
    J -->|"No"| M["No adjustment"]
    
    K -->|"Yes"| N["target_area += 1"]
    K -->|"No"| O["No adjustment"]
    K -->|"World ≥ 5"| P["ValueError - not supported"]
    
    L --> Q["Return world, stage, area"]
    M --> Q
    N --> Q
    O --> Q
```

### Area Mapping Rules

The mapping from world-stage to area follows specific rules:

**For the original Super Mario Bros:**
- If the world is 1, 2, 4, or 7 and the stage is ≥ 2, then area = stage + 1
- Otherwise, area = stage

**For The Lost Levels:**
- If the world is 1 or 3 and the stage is ≥ 2, then area = stage + 1
- Otherwise, area = stage
- Note: Worlds 5 and above are currently not supported

Sources: [gym_super_mario_bros/_roms/decode_target.py:4-67]()

## ROM Integration with Environment

The ROM management system integrates with the environment creation process as follows:

```mermaid
flowchart TD
    A["Environment Creation"] --> B["SuperMarioBrosEnv.__init__"]
    B -->|"lost_levels, rom_mode"| C["rom_path()"]
    C -->|"ROM Path"| D["NES-py Emulator"]
    
    B -->|"target (world, stage)"| E["decode_target()"]
    E -->|"world, stage, area"| F["Environment State"]
    
    D --> G["Load ROM"]
    G --> H["Environment Ready"]
```

When a Super Mario Bros environment is created:
1. The `rom_path` function determines which ROM file to load based on the `lost_levels` and `rom_mode` parameters
2. The `decode_target` function determines which level to start at if a specific target is provided
3. The ROM file is loaded into the NES emulator from the nes-py package
4. The environment is initialized at the appropriate level

Sources: [gym_super_mario_bros/_roms/__init__.py](), [gym_super_mario_bros/_roms/rom_path.py](), [gym_super_mario_bros/_roms/decode_target.py]()

---

