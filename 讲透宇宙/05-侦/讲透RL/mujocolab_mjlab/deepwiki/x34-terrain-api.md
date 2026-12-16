<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Terrain API · fetched 2026-12-07 -->

# Terrain API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/terrain.rst](docs/source/terrain.rst)
- [scripts/demos/flat_patch_terrain.py](scripts/demos/flat_patch_terrain.py)
- [scripts/demos/raycast_sensor.py](scripts/demos/raycast_sensor.py)
- [scripts/tools/terrain_explorer.py](scripts/tools/terrain_explorer.py)
- [src/mjlab/scripts/list_envs.py](src/mjlab/scripts/list_envs.py)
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



This page provides complete API reference documentation for the terrain generation system in mjlab. The terrain system provides procedural generation of heightfield and primitive-based terrains for robot learning environments, with support for curriculum-based difficulty progression and flat-patch sampling for spawn locations.

For usage guides and practical examples, see [Working with Terrains](#4.7). For the higher-level terrain system architecture, see [Terrain System](#3.9).

---

## Overview

The terrain API consists of three main layers:

1.  **Configuration Layer**: Data classes that define terrain properties (`TerrainGeneratorCfg`, `SubTerrainCfg`, `FlatPatchSamplingCfg`) [[src/mjlab/terrains/terrain_generator.py:17-127]]()
2.  **Generation Layer**: Classes that create terrain geometry (`TerrainGenerator`, terrain type implementations) [[src/mjlab/terrains/terrain_generator.py:129-173]]()
3.  **Entity Layer**: Classes that integrate terrain into the scene (`TerrainEntity`) [[src/mjlab/terrains/terrain_entity.py:109-168]]()

### System Architecture Diagram

"Terrain Generation Architecture"
```mermaid
graph TD
    subgraph "Configuration Classes"
        TGC["TerrainGeneratorCfg<br/>num_rows, num_cols<br/>curriculum, size"]
        STC["SubTerrainCfg<br/>proportion, size<br/>function()"]
        FPC["FlatPatchSamplingCfg<br/>num_patches, patch_radius<br/>max_height_diff"]
    end
    
    subgraph "Sub-Terrain Implementations"
        HfPyramid["HfPyramidSlopedTerrainCfg"]
        HfRandom["HfRandomUniformTerrainCfg"]
        HfWave["HfWaveTerrainCfg"]
        HfObstacles["HfDiscreteObstaclesTerrainCfg"]
        BoxFlat["BoxFlatTerrainCfg"]
        BoxPyramid["BoxPyramidStairsTerrainCfg"]
        BoxInvPyramid["BoxInvertedPyramidStairsTerrainCfg"]
        BoxGrid["BoxRandomGridTerrainCfg"]
    end
    
    subgraph "Core Generation"
        TG["TerrainGenerator<br/>compile()<br/>terrain_origins<br/>flat_patches"]
        TO["TerrainOutput<br/>origin, geometries<br/>flat_patches"]
        TGeom["TerrainGeometry<br/>geom, hfield, color"]
    end
    
    subgraph "Scene Integration"
        TI["TerrainEntity<br/>spec, env_origins<br/>configure_env_origins()"]
        TIC["TerrainEntityCfg<br/>terrain_type<br/>terrain_generator"]
    end
    
    TGC --> TG
    TGC --> STC
    STC --> FPC
    STC --> HfPyramid
    STC --> HfRandom
    STC --> HfWave
    STC --> HfObstacles
    STC --> BoxFlat
    STC --> BoxPyramid
    STC --> BoxInvPyramid
    STC --> BoxGrid
    
    HfPyramid --> TO
    HfRandom --> TO
    HfWave --> TO
    HfObstacles --> TO
    BoxFlat --> TO
    BoxPyramid --> TO
    BoxInvPyramid --> TO
    BoxGrid --> TO
    
    TO --> TGeom
    TG --> TO
    
    TIC --> TG
    TIC --> TI
    TG --> TI
```
**Sources**: [src/mjlab/terrains/terrain_generator.py:1-128](), [src/mjlab/terrains/terrain_entity.py:1-106](), [src/mjlab/terrains/heightfield_terrains.py:1-127](), [src/mjlab/terrains/primitive_terrains.py:1-104]()

---

## Core Data Classes

### TerrainGeometry

A data class representing a single terrain geometry element in a sub-terrain.

**Location**: [src/mjlab/terrains/terrain_generator.py:41-48]()

**Fields**:

| Field | Type | Description |
| :--- | :--- | :--- |
| `geom` | `mujoco.MjsGeom | None` | MuJoCo geometry spec element, or None |
| `hfield` | `mujoco.MjsHField | None` | MuJoCo heightfield spec element, or None |
| `color` | `tuple[float, float, float, float] | None` | RGBA color override for this geometry |

**Sources**: [src/mjlab/terrains/terrain_generator.py:41-48]()

---

### TerrainOutput

A data class returned by sub-terrain generation functions containing the spawn origin and generated geometries.

**Location**: [src/mjlab/terrains/terrain_generator.py:51-58]()

**Fields**:

| Field | Type | Description |
| :--- | :--- | :--- |
| `origin` | `np.ndarray` | Spawn origin position (x, y, z) in the sub-terrain's local frame |
| `geometries` | `list[TerrainGeometry]` | List of geometry elements comprising this terrain |
| `flat_patches` | `dict[str, np.ndarray] | None` | Named sets of flat patch positions, each an (N, 3) array |

**Sources**: [src/mjlab/terrains/terrain_generator.py:51-58]()

---

### FlatPatchSamplingCfg

Configuration for sampling flat patches on heightfield surfaces. This uses morphological filtering to find regions with height variation below a threshold [[src/mjlab/terrains/utils.py:20-67]]().

**Location**: [src/mjlab/terrains/terrain_generator.py:18-38]()

**Fields**:

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `num_patches` | `int` | `10` | Number of flat patches to sample per sub-terrain |
| `patch_radius` | `float` | `0.5` | Radius of the circular footprint used to test flatness |
| `max_height_diff` | `float` | `0.05` | Maximum allowed height variation within the patch footprint |
| `x_range` | `tuple[float, float]` | `(-1e6, 1e6)` | Allowed range of x coordinates for sampled patches |
| `y_range` | `tuple[float, float]` | `(-1e6, 1e6)` | Allowed range of y coordinates for sampled patches |
| `z_range` | `tuple[float, float]` | `(-1e6, 1e6)` | Allowed range of z coordinates (world height) |
| `grid_resolution` | `float | None` | `None` | Resolution of the grid used for flat-patch detection |

**Sources**: [src/mjlab/terrains/terrain_generator.py:18-38](), [src/mjlab/terrains/utils.py:20-111]()

---

## TerrainGenerator

### TerrainGeneratorCfg

Configuration for procedural terrain grid generation.

**Location**: [src/mjlab/terrains/terrain_generator.py:89-127]()

**Fields**:

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `seed` | `int | None` | `None` | Random seed for terrain generation |
| `curriculum` | `bool` | `False` | If True, each terrain type gets one column and difficulty increases along rows |
| `size` | `tuple[float, float]` | **required** | Width and length of each sub-terrain patch, in meters |
| `border_width` | `float` | `0.0` | Width of the flat border around the entire terrain grid |
| `border_height` | `float` | `1.0` | Height of the border wall around the terrain grid |
| `num_rows` | `int` | `1` | Number of sub-terrain rows in the grid |
| `num_cols` | `int` | `1` | Number of sub-terrain columns in the grid |
| `color_scheme` | `Literal["height", "random", "none"]` | `"height"` | Coloring strategy for terrain geometry |
| `sub_terrains` | `dict[str, SubTerrainCfg]` | `{}` | Named sub-terrain configurations |
| `difficulty_range` | `tuple[float, float]` | `(0.0, 1.0)` | Min and max difficulty values |
| `add_lights` | `bool` | `False` | If True, adds a directional light above the grid |

**Sources**: [src/mjlab/terrains/terrain_generator.py:89-127]()

---

### TerrainGenerator

Generates procedural terrain grids. It supports two modes: **Random mode** (independent sampling per patch) and **Curriculum mode** (one column per terrain type, difficulty increasing along rows) [[src/mjlab/terrains/terrain_generator.py:132-143]]().

**Location**: [src/mjlab/terrains/terrain_generator.py:129-173]()

**Constructor**:
```python
def __init__(self, cfg: TerrainGeneratorCfg, device: str = "cpu") -> None
```

**Key Attributes**:

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `cfg` | `TerrainGeneratorCfg` | Configuration used to generate terrain |
| `terrain_origins` | `np.ndarray` | Spawn origins for each sub-terrain, shape (num_rows, num_cols, 3) |
| `flat_patches` | `dict[str, np.ndarray]` | Named flat patch arrays |
| `flat_patch_radii` | `dict[str, float]` | Radius for each named flat patch set |

**Sources**: [src/mjlab/terrains/terrain_generator.py:129-173]()

---

## TerrainEntity

### TerrainEntityCfg

Configuration for terrain as an entity.

**Location**: [src/mjlab/terrains/terrain_entity.py:66-101]()

**Fields**:

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `terrain_type` | `Literal["generator", "plane"]` | `"plane"` | "generator" for procedural, "plane" for flat ground |
| `terrain_generator` | `TerrainGeneratorCfg | None` | `None` | Config for procedural generation |
| `env_spacing` | `float | None` | `2.0` | Distance between environment origins for plane layout |
| `max_init_terrain_level` | `int | None` | `None` | Maximum initial difficulty level (row index) |
| `num_envs` | `int` | `1` | Number of parallel environments |

**Sources**: [src/mjlab/terrains/terrain_entity.py:66-101]()

---

### TerrainEntity

Integrates terrain into the `Scene`. It manages environment allocation, where columns (terrain types) are distributed across environments by proportion and rows (difficulty levels) are sampled [[src/mjlab/terrains/terrain_entity.py:117-122]]().

**Location**: [src/mjlab/terrains/terrain_entity.py:109-168]()

**Constructor**:
```python
def __init__(self, cfg: TerrainEntityCfg, device: str) -> None
```

**Key Attributes**:

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `env_origins` | `torch.Tensor` | Origins of the environments, shape (num_envs, 3) |
| `terrain_origins` | `torch.Tensor` | Origins of the sub-terrains, shape (num_rows, num_cols, 3) |
| `terrain_levels` | `torch.Tensor` | Current difficulty level (row) for each environment |
| `terrain_types` | `torch.Tensor` | Current terrain type (column) for each environment |
| `flat_patches` | `dict[str, torch.Tensor]` | Named flat patch tensors |

**Sources**: [src/mjlab/terrains/terrain_entity.py:109-168](), [src/mjlab/terrains/terrain_entity.py:183-204]()

---

## Sub-Terrain Configuration

### SubTerrainCfg

Abstract base class for sub-terrain configuration.

**Location**: [src/mjlab/terrains/terrain_generator.py:61-86]()

**Fields**:

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `proportion` | `float` | `1.0` | Weight for robot spawning distribution |
| `size` | `tuple[float, float]` | `(10.0, 10.0)` | Width and length of the terrain patch |
| `flat_patch_sampling` | `dict[str, FlatPatchSamplingCfg] | None` | Named flat-patch sampling configurations |

**Abstract Method**:
```python
@abc.abstractmethod
def function(self, difficulty: float, spec: mujoco.MjSpec, rng: np.random.Generator) -> TerrainOutput
```

**Sources**: [src/mjlab/terrains/terrain_generator.py:61-86]()

---

## Heightfield Terrain Types

Heightfield terrains use MuJoCo's heightfield geometry type (`mjGEOM_HFIELD`).

"Heightfield Generation Data Flow"
```mermaid
graph LR
    subgraph "Heightfield Types"
        HfPyramid["HfPyramidSlopedTerrainCfg"]
        HfRandom["HfRandomUniformTerrainCfg"]
        HfWave["HfWaveTerrainCfg"]
        HfObstacles["HfDiscreteObstaclesTerrainCfg"]
    end
    
    subgraph "MuJoCo Spec Output"
        HField["mujoco.MjsHField"]
        Texture["Texture (color_by_height)"]
        Material["Material"]
        Geom["Geom (mjGEOM_HFIELD)"]
    end
    
    HfPyramid --> HField
    HfRandom --> HField
    HfWave --> HField
    HfObstacles --> HField
    
    HField --> Texture
    Texture --> Material
    Material --> Geom
```
**Sources**: [src/mjlab/terrains/heightfield_terrains.py:1-750]()

### HfPyramidSlopedTerrainCfg

Pyramid-shaped terrain with slopes increasing by difficulty.

**Location**: [src/mjlab/terrains/heightfield_terrains.py:216-235]()

**Key Fields**:

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `slope_range` | `tuple[float, float]` | **required** | Rise/run gradients interpolated by difficulty |
| `platform_width` | `float` | `1.0` | Side length of the flat center square |
| `inverted` | `bool` | `False` | If True, pyramid is inverted |

**Sources**: [src/mjlab/terrains/heightfield_terrains.py:216-235]()

---

## Primitive Terrain Types

Primitive terrains use box geometries (`mjGEOM_BOX`).

"Primitive Generation Data Flow"
```mermaid
graph LR
    subgraph "Primitive Types"
        BoxFlat["BoxFlatTerrainCfg"]
        BoxPyramid["BoxPyramidStairsTerrainCfg"]
        BoxInvPyramid["BoxInvertedPyramidStairsTerrainCfg"]
        BoxGrid["BoxRandomGridTerrainCfg"]
    end
    
    subgraph "Geometry Creation"
        MakePlane["make_plane()"]
        MakeBorder["make_border()"]
        BoxGeoms["Individual box geoms"]
    end
    
    BoxFlat --> MakePlane
    BoxPyramid --> MakeBorder
    BoxPyramid --> BoxGeoms
    BoxGrid --> BoxGeoms
```
**Sources**: [src/mjlab/terrains/primitive_terrains.py:1-656]()

### BoxPyramidStairsTerrainCfg

Pyramid-shaped staircase terrain.

**Location**: [src/mjlab/terrains/primitive_terrains.py:55-211]()

**Key Fields**:

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `step_height_range` | `tuple[float, float]` | **required** | Min/max step height |
| `step_width` | `float` | **required** | Run of each step |
| `platform_width` | `float` | `1.0` | Side length of the top platform |

**Sources**: [src/mjlab/terrains/primitive_terrains.py:55-211]()

---

## Utility Functions

### find_flat_patches_from_heightfield

Find flat patches on a heightfield surface using morphological filtering. It slides a circular footprint over pixels and checks if height variation is within `max_height_diff` [[src/mjlab/terrains/utils.py:25-26]]().

**Location**: [src/mjlab/terrains/utils.py:20-111]()

**Signature**:
```python
def find_flat_patches_from_heightfield(
    heights: np.ndarray,
    horizontal_scale: float,
    z_offset: float,
    cfg: FlatPatchSamplingCfg,
    rng: np.random.Generator,
) -> np.ndarray
```

**Sources**: [src/mjlab/terrains/utils.py:20-111]()

---

## Terrain Generation Pipeline

Complete data flow from configuration to compiled MuJoCo model.

"Terrain Compilation Pipeline"
```mermaid
graph TD
    subgraph "User Configuration"
        EnvCfg["ManagerBasedRlEnvCfg"]
        TICfg["TerrainEntityCfg"]
        TGCfg["TerrainGeneratorCfg"]
    end
    
    subgraph "Build Phase"
        CreateTE["TerrainEntity(cfg, device)"]
        CreateTG["TerrainGenerator(cfg.terrain_generator, device)"]
        TGCompile["terrain_generator.compile(spec)"]
        GenSubTerrains["SubTerrainCfg.function()"]
        ComputeFlatPatches["find_flat_patches_from_heightfield()"]
    end
    
    subgraph "Integration"
        ConfigEnvs["TerrainEntity._configure_env_origins()"]
        ReturnSpec["Entity._spec populated"]
    end
    
    EnvCfg --> CreateTE
    CreateTE --> CreateTG
    CreateTG --> TGCompile
    TGCompile --> GenSubTerrains
    GenSubTerrains --> ComputeFlatPatches
    ComputeFlatPatches --> ConfigEnvs
    ConfigEnvs --> ReturnSpec
```
**Sources**: [src/mjlab/terrains/terrain_generator.py:129-173](), [src/mjlab/terrains/terrain_entity.py:133-168](), [src/mjlab/terrains/heightfield_terrains.py:191-212]()

---

## Example Usage

### Spawning from Flat Patches

The following example demonstrates how to configure an environment to spawn a robot on flat patches detected within a rough terrain.

```python
from mjlab.terrains import (
    TerrainGeneratorCfg,
    TerrainEntityCfg,
    FlatPatchSamplingCfg,
    HfDiscreteObstaclesTerrainCfg,
)

# Define patch sampling requirements
spawn_patch_cfg = FlatPatchSamplingCfg(
    num_patches=100,
    patch_radius=0.3,
    max_height_diff=0.05,
)

# Configure the generator
terrain_gen_cfg = TerrainGeneratorCfg(
    size=(4.0, 4.0),
    num_rows=1,
    num_cols=1,
    sub_terrains={
        "obstacles": HfDiscreteObstaclesTerrainCfg(
            proportion=1.0,
            flat_patch_sampling={"spawn": spawn_patch_cfg},
        ),
    },
)
```

**Sources**: [src/mjlab/terrains/terrain_generator.py:17-38](), [src/mjlab/terrains/terrain_entity.py:149-152]()

---

