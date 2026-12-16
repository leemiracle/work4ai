<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Working with Terrains · fetched 2026-12-07 -->

# Working with Terrains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/curriculum.rst](docs/source/curriculum.rst)
- [docs/source/terrain.rst](docs/source/terrain.rst)
- [scripts/demos/flat_patch_terrain.py](scripts/demos/flat_patch_terrain.py)
- [scripts/demos/raycast_sensor.py](scripts/demos/raycast_sensor.py)
- [scripts/tools/terrain_explorer.py](scripts/tools/terrain_explorer.py)
- [src/mjlab/envs/mdp/__init__.py](src/mjlab/envs/mdp/__init__.py)
- [src/mjlab/envs/mdp/curriculums.py](src/mjlab/envs/mdp/curriculums.py)
- [src/mjlab/envs/mdp/metrics.py](src/mjlab/envs/mdp/metrics.py)
- [src/mjlab/scripts/list_envs.py](src/mjlab/scripts/list_envs.py)
- [src/mjlab/tasks/manipulation/mdp/__init__.py](src/mjlab/tasks/manipulation/mdp/__init__.py)
- [src/mjlab/tasks/velocity/mdp/curriculums.py](src/mjlab/tasks/velocity/mdp/curriculums.py)
- [src/mjlab/tasks/velocity/mdp/terrain_utils.py](src/mjlab/tasks/velocity/mdp/terrain_utils.py)
- [src/mjlab/terrains/__init__.py](src/mjlab/terrains/__init__.py)
- [src/mjlab/terrains/config.py](src/mjlab/terrains/config.py)
- [src/mjlab/terrains/heightfield_terrains.py](src/mjlab/terrains/heightfield_terrains.py)
- [src/mjlab/terrains/primitive_terrains.py](src/mjlab/terrains/primitive_terrains.py)
- [src/mjlab/terrains/terrain_generator.py](src/mjlab/terrains/terrain_generator.py)
- [src/mjlab/terrains/utils.py](src/mjlab/terrains/utils.py)
- [tests/test_envs_curriculums.py](tests/test_envs_curriculums.py)
- [tests/test_flat_patch_sampling.py](tests/test_flat_patch_sampling.py)
- [tests/test_perlin_terrain.py](tests/test_perlin_terrain.py)
- [tests/test_terrain_config.py](tests/test_terrain_config.py)
- [tests/test_terrain_utils.py](tests/test_terrain_utils.py)
- [tests/test_terrains.py](tests/test_terrains.py)
- [tests/test_velocity_rewards.py](tests/test_velocity_rewards.py)

</details>



This guide covers configuring terrain generation, flat patch sampling for precise spawn locations, and curriculum-based difficulty progression. Terrains provide diverse ground surfaces for robot locomotion tasks and enable advanced training through procedural generation.

For architectural details, see [Terrain System](#3.9). For integrating terrains into tasks, see [Creating Custom Tasks](#4.3).

---

## Overview

The terrain system provides two modes:

1. **Flat Plane**: Simple ground plane for basic locomotion.
2. **Procedural Generator**: Grid of sub-terrains with configurable difficulty and spawn points.

Terrains are managed by the `TerrainEntity` class [src/mjlab/terrains/terrain_entity.py:45-45](). The generator creates a grid of sub-terrain patches (rows × columns), where rows represent difficulty levels and columns represent terrain type variations [src/mjlab/terrains/terrain_generator.py:129-147]().

```mermaid
graph TB
    subgraph "Configuration Space"
        TCfg["TerrainEntityCfg<br/>terrain_type, num_envs"]
        GenCfg["TerrainGeneratorCfg<br/>size, num_rows, num_cols<br/>sub_terrains dict"]
        SubCfg["SubTerrainCfg<br/>HfRandomUniformTerrainCfg<br/>BoxPyramidStairsTerrainCfg<br/>..."]
    end
    
    subgraph "Code Entity Space"
        TGen["TerrainGenerator<br/>compile(spec)"]
        TEnt["TerrainEntity<br/>env_origins<br/>flat_patches"]
        Grid["Sub-terrain Grid<br/>(num_rows, num_cols)<br/>terrain_origins"]
    end
    
    subgraph "Scene Integration"
        Scene["Scene<br/>entities + terrain"]
    end
    
    TCfg --> TEnt
    GenCfg --> TGen
    SubCfg --> GenCfg
    TGen --> TEnt
    TEnt --> Scene
    Grid --> TEnt
```

**Sources:** [src/mjlab/terrains/terrain_entity.py:46-46](), [src/mjlab/terrains/terrain_generator.py:88-126](), [src/mjlab/terrains/terrain_generator.py:129-147]()

---

## Available Terrain Types

### Heightfield Terrains

Heightfield terrains use MuJoCo's `mjGEOM_HFIELD` with procedurally generated elevation data [src/mjlab/terrains/heightfield_terrains.py:1-24](). They support height-based coloring to help visualize elevation consistently across patches [src/mjlab/terrains/heightfield_terrains.py:32-37]().

#### HfPyramidSlopedTerrainCfg
Creates a pyramid-shaped slope with a flat platform at the center. Difficulty interpolates the slope gradient [src/mjlab/terrains/heightfield_terrains.py:216-235]().

| Parameter | Type | Description |
|-----------|------|-------------|
| `slope_range` | `tuple[float, float]` | Min and max slope (rise/run), interpolated by difficulty |
| `platform_width` | `float` | Size of flat center platform (meters) |
| `inverted` | `bool` | If True, the pyramid is inverted (platform at bottom) |
| `horizontal_scale` | `float` | Heightfield grid resolution (meters/cell) |

**Sources:** [src/mjlab/terrains/heightfield_terrains.py:216-232]()

#### HfRandomUniformTerrainCfg
Generates random rough terrain by sampling heights and interpolating to the target resolution [src/mjlab/terrains/heightfield_terrains.py:11-12]().

#### HfPerlinNoiseTerrainCfg
Generates fractal Perlin noise for natural-looking rolling hills or rough ground using a multi-octave implementation [src/mjlab/terrains/heightfield_terrains.py:127-189]().

### Primitive Box Terrains

Box terrains use `mjGEOM_BOX` primitives, resulting in fewer collision geometries than heightfields [src/mjlab/terrains/primitive_terrains.py:1-9]().

#### BoxPyramidStairsTerrainCfg
Staircase ascending toward a center platform. Steps form a pyramid pattern [src/mjlab/terrains/primitive_terrains.py:55-72]().

| Parameter | Type | Description |
|-----------|------|-------------|
| `step_height_range` | `tuple[float, float]` | Min and max step height (meters) |
| `step_width` | `float` | Depth (run) of each step (meters) |
| `platform_width` | `float` | Side length of the flat square top platform (meters) |

**Sources:** [src/mjlab/terrains/primitive_terrains.py:55-68]()

---

## Flat Patch Sampling

Flat patch sampling automatically finds flat regions on heightfield terrains where robots can safely spawn. This prevents robots from starting in unstable configurations on steep slopes [src/mjlab/terrains/terrain_generator.py:17-36]().

### FlatPatchSamplingCfg

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_patches` | `int` | `10` | Number of flat patches to sample per sub-terrain |
| `patch_radius` | `float` | `0.5` | Radius of circular footprint used to test flatness |
| `max_height_diff` | `float` | `0.05` | Maximum allowed height variation within the footprint |
| `grid_resolution` | `float \| None` | `None` | Resolution for detection grid; defaults to terrain scale |

**Sources:** [src/mjlab/terrains/terrain_generator.py:17-36]()

### Algorithm Implementation
The sampling logic identifies valid patches by analyzing the height variation across a local footprint [src/mjlab/terrains/heightfield_terrains.py:191-213]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        Rough["Rough Terrain"]
        Flat["Safe Spawn Area"]
    end
    
    subgraph "Code Entity Space"
        HF["Heightfield Array<br/>physical_heights"]
        Util["find_flat_patches_from_heightfield()<br/>src/mjlab/terrains/utils.py"]
        FPCfg["FlatPatchSamplingCfg"]
        Result["flat_patches dict<br/>(N, 3) arrays"]
    end
    
    Rough --> HF
    HF --> Util
    FPCfg --> Util
    Util --> Result
    Result --> Flat
```

**Sources:** [src/mjlab/terrains/heightfield_terrains.py:191-213](), [src/mjlab/terrains/terrain_generator.py:17-36]()

---

## Curriculum-Based Difficulty

Curriculum learning adjusts environment difficulty during training by moving robots between terrain rows based on performance [docs/source/curriculum.rst:157-173]().

### Terrain Level Management
The `TerrainEntity` manages the mapping of environments to the grid.

- **Success**: If a robot travels far enough (distance > half terrain size), it moves up a level (`move_up`) [src/mjlab/tasks/velocity/mdp/curriculums.py:42-49]().
- **Failure**: If a robot fails to cover distance (distance < 50% of expected velocity distance), it moves down a level (`move_down`) [src/mjlab/tasks/velocity/mdp/curriculums.py:52-55]().

### The `terrain_levels_vel` Function
This function implements the logic to update `env_origins` by promoting or demoting environments in the grid [src/mjlab/tasks/velocity/mdp/curriculums.py:25-58]().

```python
def terrain_levels_vel(env, env_ids, command_name, asset_cfg):
    # Compute the distance the robot walked.
    distance = torch.norm(asset.data.root_link_pos_w[env_ids, :2] - env.scene.env_origins[env_ids, :2], dim=1)

    # Robots that walked far enough progress to harder terrains.
    move_up = distance > terrain_generator.size[0] / 2

    # Robots that walked less than half of their required distance go to simpler terrains.
    move_down = (distance < torch.norm(command[env_ids, :2], dim=1) * env.max_episode_length_s * 0.5)
    move_down *= ~move_up

    # Update terrain levels.
    terrain.update_env_origins(env_ids, move_up, move_down)
```

**Sources:** [src/mjlab/tasks/velocity/mdp/curriculums.py:25-58]()

---

## Proportional Spawning

When `curriculum=True`, the `proportion` field in `SubTerrainCfg` controls the distribution of robots across terrain types (columns), while difficulty increases along rows [src/mjlab/terrains/terrain_generator.py:92-102]().

- **Distribution**: The system ensures robots are distributed across columns based on the relative weights [src/mjlab/terrains/terrain_generator.py:61-69]().
- **Curriculum Mode**: Each terrain type gets exactly one column. Proportions affect spawning density in that column [src/mjlab/terrains/terrain_generator.py:94-98]().
- **Random Mode**: If `curriculum=False`, proportions control the sampling probability for each patch in the grid [src/mjlab/terrains/terrain_generator.py:99-100]().

**Sources:** [src/mjlab/terrains/terrain_generator.py:61-70](), [src/mjlab/terrains/terrain_generator.py:92-102]()

---

## Reward and Termination Curriculums

Beyond terrain, `mjlab` supports scheduling changes to rewards and terminations based on training steps [src/mjlab/envs/mdp/curriculums.py:110-188]().

### `reward_curriculum`
Updates a reward term's `weight` or `params` (e.g., tracking tolerance) as `env.common_step_counter` reaches specified thresholds [src/mjlab/envs/mdp/curriculums.py:110-131](). This allows for ramping penalties or tightening precision requirements over the course of training [docs/source/curriculum.rst:70-92]().

### `termination_curriculum`
Updates termination parameters (e.g., tightening an energy limit) over time [src/mjlab/envs/mdp/curriculums.py:151-170](). This is useful for gradually enforcing stricter behavior constraints [docs/source/curriculum.rst:123-151]().

**Sources:** [src/mjlab/envs/mdp/curriculums.py:41-104](), [docs/source/curriculum.rst:61-151]()

---

## Code Reference Summary

| Component | File | Key Classes/Functions |
|-----------|------|----------------------|
| Terrain Entity | [src/mjlab/terrains/terrain_entity.py:45]() | `TerrainEntity` |
| Terrain Config | [src/mjlab/terrains/terrain_generator.py:88]() | `TerrainGeneratorCfg` |
| Generator | [src/mjlab/terrains/terrain_generator.py:128]() | `TerrainGenerator` |
| Level Logic | [src/mjlab/tasks/velocity/mdp/curriculums.py:25]() | `terrain_levels_vel` |
| Step Curriculum | [src/mjlab/envs/mdp/curriculums.py:110]() | `reward_curriculum` |
| Heightfield Logic | [src/mjlab/terrains/heightfield_terrains.py:233]() | `HfPyramidSlopedTerrainCfg.function` |

**Sources:** [src/mjlab/terrains/terrain_entity.py:45-53](), [src/mjlab/envs/mdp/curriculums.py:1-188](), [src/mjlab/terrains/terrain_generator.py:1-150]()

---

