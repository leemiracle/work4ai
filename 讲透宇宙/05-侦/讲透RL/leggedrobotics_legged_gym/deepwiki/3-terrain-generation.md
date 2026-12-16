<!-- source: DeepWiki mcp.deepwiki.com · repo leggedrobotics/legged_gym · page 3 Terrain Generation · fetched 2026-11-13 -->

# Terrain Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/utils/terrain.py](legged_gym/utils/terrain.py)

</details>



The terrain generation system in `legged_gym` provides a powerful procedural terrain creation capability that enables training of legged robots across diverse environments. This system is critical for developing robust locomotion policies that can handle a variety of surface conditions.

This document details the terrain generation system architecture, available terrain types, generation modes, and configuration options. For information about the reward system that interacts with the terrain, see [Reward System](#2.2).

## System Overview

The terrain generation system creates diverse terrains for robot training by generating height fields that represent the ground surface. These height fields can be converted to triangle meshes for rendering and collision detection.

```mermaid
flowchart TD
    subgraph "Terrain Generation System"
        config["Terrain Configuration"]
        terrain["Terrain Class"]
        heightfield["Height Field"]
        trimesh["Triangle Mesh"]
        origins["Environment Origins"]
        
        config -->|"Initialize"| terrain
        terrain -->|"Generate based on mode"| mode{"Generation Mode"}
        
        mode -->|"Curriculum"| curriculum["Curriculum Generation"]
        mode -->|"Selected"| selected["Selected Terrain"]
        mode -->|"Random"| random["Randomized Terrain"]
        
        curriculum & selected & random -->|"create"| subterrain["Sub-Terrains"]
        subterrain -->|"Add to map"| heightfield
        heightfield -->|"If mesh_type=trimesh"| trimesh
        heightfield -->|"Calculate"| origins
    end
```

Sources: [legged_gym/utils/terrain.py:38-74](), [legged_gym/utils/terrain.py:147-164]()

## Terrain Class

The `Terrain` class is the core component that handles terrain generation. It takes a configuration object from `LeggedRobotCfg.terrain` and creates terrains according to specified parameters.

```mermaid
classDiagram
    class Terrain {
        +cfg: LeggedRobotCfg.terrain
        +num_robots: int
        +type: str
        +env_length: float
        +env_width: float
        +height_field_raw: ndarray
        +env_origins: ndarray
        +__init__(cfg, num_robots)
        +randomized_terrain()
        +curiculum()
        +selected_terrain()
        +make_terrain(choice, difficulty)
        +add_terrain_to_map(terrain, row, col)
    }
```

Sources: [legged_gym/utils/terrain.py:38-39]()

### Initialization Process

When a `Terrain` object is created, it:

1. Stores configuration parameters
2. Sets up dimensions for the environment
3. Creates a height field array of zeros
4. Generates the terrain using one of three methods based on configuration
5. Optionally converts the height field to a triangle mesh

Sources: [legged_gym/utils/terrain.py:38-74]()

## Terrain Generation Modes

The system supports three modes for generating terrains:

### 1. Randomized Terrain

In this mode, each sub-terrain is randomly chosen with a random difficulty level. This provides varied training environments to improve policy robustness.

```python
# Each sub-terrain gets a random terrain type and difficulty
choice = np.random.uniform(0, 1)
difficulty = np.random.choice([0.5, 0.75, 0.9])
terrain = self.make_terrain(choice, difficulty)
```

Sources: [legged_gym/utils/terrain.py:75-83]()

### 2. Curriculum Learning

The curriculum mode creates terrains with progressively increasing difficulty across rows and different types across columns. This allows for structured learning progression.

```mermaid
flowchart LR
    subgraph "Curriculum Terrain Layout"
        direction TB
        
        subgraph "Increasing Difficulty →"
            direction LR
            A["Row 0\nEasy"] --> B["Row 1\nMedium"] --> C["Row 2\nHard"]
        end
        
        subgraph "Different Terrain Types →"
            direction LR
            D["Col 0\nSlopes"] --> E["Col 1\nStairs"] --> F["Col 2\nObstacles"]
        end
    end
```

Sources: [legged_gym/utils/terrain.py:85-92]()

### 3. Selected Terrain

This mode creates a specific terrain type with custom parameters across all sub-terrains. Useful for testing and evaluation with controlled conditions.

Sources: [legged_gym/utils/terrain.py:94-107]()

## Terrain Types

The system can generate various terrain types, each with configurable parameters:

```mermaid
flowchart TD
    subgraph "Available Terrain Types"
        slopes["Slopes"]
        rough["Rough Terrain"]
        stairs["Stairs"]
        obstacles["Discrete Obstacles"]
        stones["Stepping Stones"]
        gaps["Gaps"]
        pits["Pits"]
    end
    
    choice{"Terrain Choice\nParameter"} -->|"< proportions[0]/2"| slopes_down["Downward Slopes"]
    choice -->|"< proportions[0]"| slopes_up["Upward Slopes"]
    choice -->|"< proportions[1]"| rough
    choice -->|"< proportions[2]"| stairs_down["Downward Stairs"] 
    choice -->|"< proportions[3]"| stairs_up["Upward Stairs"]
    choice -->|"< proportions[4]"| obstacles
    choice -->|"< proportions[5]"| stones
    choice -->|"< proportions[6]"| gaps
    choice -->|"≥ proportions[6]"| pits
```

The terrain types are generated with the following features:

1. **Slopes**: Inclined or declined surfaces with configurable slope angle
2. **Rough Terrain**: Sloped terrain with added random height variations
3. **Stairs**: Stepped surfaces with configurable step height and width
4. **Discrete Obstacles**: Rectangular obstacles of varying sizes
5. **Stepping Stones**: Platforms separated by gaps
6. **Gaps**: Terrain with a central gap that must be jumped over
7. **Pits**: Terrain with a central depression that must be avoided

The difficulty parameter affects terrain features like slope steepness, step height, and obstacle size.

Sources: [legged_gym/utils/terrain.py:109-145](), [legged_gym/utils/terrain.py:166-188]()

## Height Field and Environment Mapping

The terrain is represented as a height field: a 2D array where each value represents the height at that position. The system:

1. Creates a height field of zeros
2. Generates sub-terrains for each environment
3. Maps each sub-terrain to a section of the height field
4. Calculates environment origins for robot placement

```mermaid
flowchart LR
    subgraph "Height Field to Environment Mapping"
        direction TB
        subgraph "Height Field"
            direction TB
            hf[" "]
            style hf width:300px,height:200px
        end
        
        subgraph "Environment Grid"
            direction TB
            e00["Env (0,0)"] --- e01["Env (0,1)"]
            e10["Env (1,0)"] --- e11["Env (1,1)"]
            e00 --- e10
            e01 --- e11
        end
        
        origins["Environment Origins\n[x, y, z]"]
    end
    
    hf -->|"Calculate\norigin points"| origins
    origins -->|"Place robots"| e00
    origins -->|"Place robots"| e01
    origins -->|"Place robots"| e10
    origins -->|"Place robots"| e11
```

When adding a terrain to the map:
1. The system determines the start/end coordinates in the height field
2. It copies the sub-terrain's height field into that region
3. It calculates the environment origin (x, y, z) based on the terrain height

Sources: [legged_gym/utils/terrain.py:147-164]()

## Configuration Parameters

The terrain generation system is configured through the `terrain` section in the `LeggedRobotCfg`. Here are the key configuration parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `mesh_type` | Type of terrain mesh ("plane", "none", or "trimesh") | "trimesh" |
| `terrain_length` | Length of each terrain environment in meters | 8.0 |
| `terrain_width` | Width of each terrain environment in meters | 8.0 |
| `num_rows` | Number of terrain environments in the row direction | 10 |
| `num_cols` | Number of terrain environments in the column direction | 20 |
| `curriculum` | Whether to use curriculum learning for terrain | True |
| `selected` | Whether to use a specifically selected terrain | False |
| `terrain_proportions` | Proportions of different terrain types | [0.1, 0.1, 0.35, 0.25, 0.2] |
| `horizontal_scale` | Horizontal distance between height field points | 0.1 |
| `vertical_scale` | Scaling factor for height field values | 0.005 |
| `border_size` | Size of the border around the terrain | 0.0 |
| `slope_treshold` | Threshold for converting height field to trimesh | 0.75 |

Sources: [legged_gym/utils/terrain.py:38-61]()

## Utility Functions

The system includes two specialized utility functions for creating more complex terrains:

1. **`gap_terrain()`**: Creates a terrain with a gap in the middle that robots must jump over
2. **`pit_terrain()`**: Creates a terrain with a pit (depression) in the middle that robots must avoid

These functions modify the height field directly to create their respective features.

Sources: [legged_gym/utils/terrain.py:166-188]()

## Integration with Training Environment

The terrain system is integrated with the `LeggedRobot` environment class, where:

1. The environment creates a `Terrain` instance during initialization
2. Robots are placed at appropriate environment origins
3. The terrain affects robot locomotion and reward calculation
4. Curriculum learning can progressively increase terrain difficulty

For details on how terrain interacts with rewards, see the [Reward System](#2.2) page.

## Example Usage

To configure a terrain for curriculum learning:

```python
# Example configuration
cfg.terrain = LeggedRobotCfg.terrain
cfg.terrain.curriculum = True
cfg.terrain.mesh_type = "trimesh"
cfg.terrain.num_rows = 10
cfg.terrain.num_cols = 20
cfg.terrain.terrain_proportions = [0.1, 0.1, 0.35, 0.25, 0.2]
```

To use a specific terrain type:

```python
# Example configuration for specific terrain
cfg.terrain.curriculum = False
cfg.terrain.selected = True
cfg.terrain.terrain_kwargs = {
    'type': 'terrain_utils.pyramid_stairs_terrain',
    'terrain_kwargs': {
        'step_width': 0.31,
        'step_height': 0.2
    }
}
```

---

