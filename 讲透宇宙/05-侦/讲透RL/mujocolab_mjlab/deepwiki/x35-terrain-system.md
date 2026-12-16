<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Terrain System · fetched 2026-12-07 -->

# Terrain System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/terrain.rst](docs/source/terrain.rst)
- [scripts/demos/flat_patch_terrain.py](scripts/demos/flat_patch_terrain.py)
- [scripts/demos/raycast_sensor.py](scripts/demos/raycast_sensor.py)
- [scripts/tools/terrain_explorer.py](scripts/tools/terrain_explorer.py)
- [src/mjlab/asset_zoo/README.md](src/mjlab/asset_zoo/README.md)
- [src/mjlab/scripts/list_envs.py](src/mjlab/scripts/list_envs.py)
- [src/mjlab/terrains/README.md](src/mjlab/terrains/README.md)
- [src/mjlab/terrains/__init__.py](src/mjlab/terrains/__init__.py)
- [src/mjlab/terrains/config.py](src/mjlab/terrains/config.py)
- [src/mjlab/terrains/heightfield_terrains.py](src/mjlab/terrains/heightfield_terrains.py)
- [src/mjlab/terrains/primitive_terrains.py](src/mjlab/terrains/primitive_terrains.py)
- [src/mjlab/terrains/terrain_entity.py](src/mjlab/terrains/terrain_entity.py)
- [src/mjlab/terrains/terrain_generator.py](src/mjlab/terrains/terrain_generator.py)
- [src/mjlab/terrains/utils.py](src/mjlab/terrains/utils.py)
- [src/mjlab/utils/spec_config.py](src/mjlab/utils/spec_config.py)
- [tests/test_flat_patch_sampling.py](tests/test_flat_patch_sampling.py)
- [tests/test_perlin_terrain.py](tests/test_perlin_terrain.py)
- [tests/test_spec_config.py](tests/test_spec_config.py)
- [tests/test_terrain_config.py](tests/test_terrain_config.py)
- [tests/test_terrain_proportion_spawning.py](tests/test_terrain_proportion_spawning.py)
- [tests/test_terrains.py](tests/test_terrains.py)

</details>



The Terrain System provides procedural terrain generation for creating diverse training and evaluation environments. It generates grids of terrain patches with configurable difficulty levels, supports curriculum-based training, and enables flat patch sampling for reliable robot spawning on uneven surfaces.

For information about how terrains integrate into the scene compilation process, see [Scene System](3.3). For guidance on configuring terrain generation in tasks, see [Working with Terrains](4.7).

---

## Purpose and Scope

The Terrain System consists of three main components:

1.  **TerrainGenerator**: Generates procedural terrain grids with multiple terrain types and difficulty levels [src/mjlab/terrains/terrain_generator.py:128-147]().
2.  **TerrainEntity**: Bridges terrain generation to the scene system, manages environment placement, and stores spawn metadata [src/mjlab/terrains/terrain_entity.py:109-125]().
3.  **Sub-Terrain Implementations**: Heightfield and primitive geometry terrain types with difficulty-scaled parameters [src/mjlab/terrains/heightfield_terrains.py:1-24](), [src/mjlab/terrains/primitive_terrains.py:1-22]().

The system supports two primary use cases:
*   **Curriculum training**: Difficulty increases along grid rows for progressive learning [src/mjlab/terrains/terrain_generator.py:91-98]().
*   **Random variety**: Random difficulty and type sampling for robustness testing [src/mjlab/terrains/terrain_generator.py:99-101]().

---

## Architecture Overview

The following diagram illustrates the relationship between configuration classes and the core implementation entities.

### Terrain System Class Relationships
```mermaid
graph TB
    subgraph "Configuration Layer"
        TerrainEntityCfg["TerrainEntityCfg"]
        TerrainGeneratorCfg["TerrainGeneratorCfg"]
        SubTerrainCfg["SubTerrainCfg<br/>(abstract base)"]
        FlatPatchCfg["FlatPatchSamplingCfg"]
    end
    
    subgraph "Terrain Generation"
        TerrainGenerator["TerrainGenerator"]
        HfTerrains["Heightfield Terrains<br/>HfPyramidSlopedTerrainCfg<br/>HfRandomUniformTerrainCfg<br/>HfWaveTerrainCfg<br/>HfDiscreteObstaclesTerrainCfg"]
        PrimTerrains["Primitive Terrains<br/>BoxFlatTerrainCfg<br/>BoxPyramidStairsTerrainCfg<br/>BoxRandomGridTerrainCfg<br/>BoxSteppingStonesTerrainCfg"]
    end
    
    subgraph "Entity and Integration"
        TerrainEntity["TerrainEntity"]
        EnvOrigins["env_origins<br/>Tensor[num_envs, 3]"]
        TerrainOrigins["terrain_origins<br/>Tensor[rows, cols, 3]"]
        FlatPatches["flat_patches<br/>dict[str, Tensor]"]
    end
    
    subgraph "MuJoCo Integration"
        MjSpec["mujoco.MjSpec"]
        Hfields["Heightfield Assets<br/>MjsHField"]
        Geoms["Geometry Assets<br/>MjsGeom boxes"]
    end
    
    TerrainEntityCfg --> TerrainEntity
    TerrainEntityCfg --> TerrainGeneratorCfg
    TerrainGeneratorCfg --> TerrainGenerator
    TerrainGeneratorCfg --> SubTerrainCfg
    SubTerrainCfg --> FlatPatchCfg
    
    SubTerrainCfg --> HfTerrains
    SubTerrainCfg --> PrimTerrains
    
    TerrainGenerator --> HfTerrains
    TerrainGenerator --> PrimTerrains
    TerrainGenerator --> TerrainOrigins
    TerrainGenerator --> FlatPatches
    
    TerrainEntity --> TerrainGenerator
    TerrainEntity --> EnvOrigins
    TerrainEntity --> FlatPatches
    
    HfTerrains --> MjSpec
    PrimTerrains --> MjSpec
    TerrainGenerator --> MjSpec
    
    MjSpec --> Hfields
    MjSpec --> Geoms
```
**Sources**: [src/mjlab/terrains/terrain_generator.py:16-126](), [src/mjlab/terrains/terrain_entity.py:65-101](), [src/mjlab/terrains/terrain_entity.py:109-162]()

---

## Terrain Generation Pipeline

The generation process transforms abstract configurations into a physical MuJoCo model and a set of spawn coordinates.

### Generation and Compilation Flow
```mermaid
flowchart TD
    Start["Scene Initialization"]
    CreateEntity["Create TerrainEntity<br/>via TerrainEntityCfg.build"]
    Branch{terrain_type?}
    
    CreateGenerator["Create TerrainGenerator<br/>from TerrainGeneratorCfg"]
    GenerateGrid["Generate Terrain Grid<br/>num_rows × num_cols"]
    
    CreatePlane["Create Ground Plane<br/>with checker texture"]
    
    SelectMode{curriculum<br/>mode?}
    
    Curriculum["Curriculum Mode:<br/>Difficulty = row_idx / (num_rows - 1)<br/>Column = terrain_type"]
    Random["Random Mode:<br/>Random difficulty & type<br/>per sub-terrain"]
    
    PlaceSubTerrain["For each grid cell:<br/>Select SubTerrainCfg<br/>Call SubTerrainCfg.function"]
    
    GenerateGeom["SubTerrain generates:<br/>- TerrainOutput<br/>- TerrainGeometry list<br/>- Flat patch dict"]
    
    ComputeOrigins["Compute environment origins<br/>via _compute_env_origins_curriculum"]
    
    AddBorder["Add border walls<br/>via make_border"]
    AddLights["Add directional lights<br/>(if configured)"]
    
    CompileSpec["Compile mujoco.MjSpec<br/>to mujoco.MjModel"]
    
    Start --> CreateEntity
    CreateEntity --> Branch
    
    Branch -->|"generator"| CreateGenerator
    Branch -->|"plane"| CreatePlane
    
    CreateGenerator --> GenerateGrid
    GenerateGrid --> SelectMode
    
    SelectMode --> Curriculum
    SelectMode --> Random
    
    Curriculum --> PlaceSubTerrain
    Random --> PlaceSubTerrain
    
    PlaceSubTerrain --> GenerateGeom
    GenerateGeom --> PlaceSubTerrain
    
    PlaceSubTerrain --> ComputeOrigins
    ComputeOrigins --> AddBorder
    AddBorder --> AddLights
    AddLights --> CompileSpec
    
    CreatePlane --> ComputeOrigins
```
**Sources**: [src/mjlab/terrains/terrain_entity.py:133-162](), [src/mjlab/terrains/terrain_generator.py:158-174](), [src/mjlab/terrains/terrain_generator.py:211-311]()

---

## TerrainGenerator

### Class Definition
`TerrainGenerator` creates a grid of procedural terrain patches where each patch can be a different terrain type. It manages difficulty levels, terrain type selection, and flat patch computation [src/mjlab/terrains/terrain_generator.py:128-147]().

**Key attributes**:
| Attribute | Type | Description |
| :--- | :--- | :--- |
| `cfg` | `TerrainGeneratorCfg` | Configuration specifying grid size, sub-terrains, and curriculum mode [src/mjlab/terrains/terrain_generator.py:153]() |
| `terrain_origins` | `ndarray[rows, cols, 3]` | Spawn origin for each sub-terrain cell [src/mjlab/terrains/terrain_generator.py:171]() |
| `flat_patches` | `dict[str, ndarray]` | Named sets of flat patch positions per cell [src/mjlab/terrains/terrain_generator.py:174]() |
| `flat_patch_radii` | `dict[str, float]` | Radius for each flat patch type [src/mjlab/terrains/terrain_generator.py:175]() |

### Difficulty and Curriculum
In **curriculum mode** (`curriculum=True`), difficulty is deterministic based on row position:
*   Each column represents a different terrain type [src/mjlab/terrains/terrain_generator.py:158-159]().
*   Row index determines difficulty: `difficulty = row / (self.cfg.num_rows - 1)` [src/mjlab/terrains/terrain_generator.py:228]().
*   The `proportion` field in `SubTerrainCfg` controls robot spawning distribution across columns, not the column count itself [src/mjlab/terrains/terrain_generator.py:96-98]().

In **random mode** (`curriculum=False`), both terrain type and difficulty are sampled randomly for each grid cell [src/mjlab/terrains/terrain_generator.py:236-247]().

---

## TerrainEntity

### Class Definition
`TerrainEntity` inherits from `Entity` and bridges the generated terrain to the `Scene`. It handles environment origin placement and curriculum management [src/mjlab/terrains/terrain_entity.py:109-125]().

**Key attributes**:
| Attribute | Type | Description |
| :--- | :--- | :--- |
| `env_origins` | `Tensor[num_envs, 3]` | Spawn position for each parallel environment [src/mjlab/terrains/terrain_entity.py:204]() |
| `terrain_levels` | `Tensor[num_envs]` | Current difficulty row index for each environment [src/mjlab/terrains/terrain_entity.py:206]() |
| `terrain_types` | `Tensor[num_envs]` | Current terrain type column index for each environment [src/mjlab/terrains/terrain_entity.py:207]() |

### Environment Origin Placement
Environment origins are sampled from the grid of `terrain_origins`. When `num_envs` exceeds the number of patches, the system distributes environments across columns based on the `proportion` specified in each `SubTerrainCfg` [src/mjlab/terrains/terrain_entity.py:117-122]().

The `_proportional_counts` function uses the Largest Remainder Method to ensure every terrain type column gets at least one robot (if `num_envs >= num_cols`) [src/mjlab/terrains/terrain_entity.py:15-36]().

### Curriculum Control
The `update_env_origins()` method adjusts environment difficulty:
*   `move_up`: Boolean tensor indicating environments that should increase difficulty (move to the next row) [src/mjlab/terrains/terrain_entity.py:218]().
*   `move_down`: Boolean tensor indicating environments that should decrease difficulty [src/mjlab/terrains/terrain_entity.py:219]().
*   If an environment moves past the last row, it wraps around to a random low-difficulty row [src/mjlab/terrains/terrain_entity.py:230-234]().

---

## Sub-Terrain Types

### Heightfield Terrains
Heightfield terrains use MuJoCo's `mjGEOM_HFIELD` for efficient collision detection [src/mjlab/terrains/heightfield_terrains.py:1-24]().

*   **HfPyramidSlopedTerrainCfg**: Creates a pyramid with sloped sides and a flat platform. Difficulty scales the slope gradient [src/mjlab/terrains/heightfield_terrains.py:216-235]().
*   **HfRandomUniformTerrainCfg**: Generates random noise terrain. Difficulty scales the noise amplitude [src/mjlab/terrains/heightfield_terrains.py:321-340]().
*   **HfWaveTerrainCfg**: Creates sinusoidal wave patterns [src/mjlab/terrains/heightfield_terrains.py:479-497]().
*   **HfDiscreteObstaclesTerrainCfg**: Places rectangular blocks or pits randomly on a flat surface [src/mjlab/terrains/heightfield_terrains.py:607-630]().
*   **HfPerlinNoiseTerrainCfg**: Generates 2D fractal Perlin noise for realistic natural terrain [src/mjlab/terrains/heightfield_terrains.py:127-188]().

### Primitive Terrains
Primitive terrains use box geometries (`mjGEOM_BOX`) for simpler, more controllable structures [src/mjlab/terrains/primitive_terrains.py:1-22]().

*   **BoxPyramidStairsTerrainCfg**: Creates a staircase leading to a central platform. Difficulty scales the step height [src/mjlab/terrains/primitive_terrains.py:55-92]().
*   **BoxRandomGridTerrainCfg**: Creates a grid of boxes with random heights. Includes a greedy merging algorithm to reduce geometry count for performance [src/mjlab/terrains/primitive_terrains.py:414-442]().
*   **BoxSteppingStonesTerrainCfg**: Randomly distributed blocks with gaps. Difficulty decreases stone size and increases spacing [src/mjlab/terrains/primitive_terrains.py:1068-1097]().
*   **BoxNarrowBeamsTerrainCfg**: Parallel beams with configurable width and spacing [src/mjlab/terrains/primitive_terrains.py:1223-1238]().

---

## Flat Patch Sampling System

Flat patch sampling identifies safe spawn locations on rough terrain where a robot can stand upright without clipping through geometry.

### Algorithm
The sampling process uses morphological filters on the heightfield data:
1.  **Footprint Creation**: Defines a circular mask with `patch_radius` [src/mjlab/terrains/utils.py:48-51]().
2.  **Flatness Testing**: Computes the maximum height difference within the footprint using `ndimage.maximum_filter` and `ndimage.minimum_filter` [src/mjlab/terrains/utils.py:55-58]().
3.  **Validation**: A location is valid if the height variation is below `max_height_diff` and it satisfies coordinate range constraints [src/mjlab/terrains/utils.py:60-75]().
4.  **Coordinate Mapping**: MuJoCo heightfields map columns to the x-axis and rows to the y-axis [src/mjlab/terrains/utils.py:77-84]().

**Sources**: [src/mjlab/terrains/terrain_generator.py:17-38](), [src/mjlab/terrains/utils.py:25-111]()

---

## Configuration Presets

The `mjlab.terrains.config` module provides named presets for common terrain configurations [src/mjlab/terrains/config.py:1-23]().

| Preset Name | Configuration Class | Key Default Parameters |
| :--- | :--- | :--- |
| `flat` | `BoxFlatTerrainCfg` | Flat plane [src/mjlab/terrains/config.py:41]() |
| `pyramid_stairs` | `BoxPyramidStairsTerrainCfg` | `step_height_range=(0.0, 0.2)`, `step_width=0.3` [src/mjlab/terrains/config.py:46-55]() |
| `random_rough` | `HfRandomUniformTerrainCfg` | `noise_range=(0.02, 0.10)`, `noise_step=0.02` [src/mjlab/terrains/config.py:99-108]() |
| `stepping_stones`| `BoxSteppingStonesTerrainCfg`| `stone_height=0.2`, `platform_width=1.0` [src/mjlab/terrains/config.py:212-228]() |
| `perlin_noise` | `HfPerlinNoiseTerrainCfg` | `octaves=4`, `scale=10.0` [src/mjlab/terrains/config.py:137-151]() |

**Sources**: [src/mjlab/terrains/config.py:26-265]()

---

