# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an introduction to Minigrid, a library containing a collection of discrete grid-world environments designed for research in Reinforcement Learning (RL). For detailed information about specific components of the system, see [System Architecture](#2).

## Purpose and Scope

Minigrid offers lightweight, fast, and customizable grid-world environments that follow the [Gymnasium](https://github.com/Farama-Foundation/Gymnasium) standard API. The library is specifically designed for researchers and practitioners to conduct experiments in reinforcement learning, with a focus on:

- Goal-oriented tasks
- Discrete action and observation spaces
- Partially observable environments
- Hierarchical reinforcement learning
- Curriculum learning
- Grounded language learning (via BabyAI environments)

Sources: [README.md:12-16]()

## Key Components and Concepts

```mermaid
graph TD
    subgraph "Minigrid System Overview"
        A["MiniGridEnv"] --> B["Grid"]
        A --> C["WorldObjects"]
        A --> D["Actions"]
        A --> E["MissionSpace"]
        
        F["RoomGrid"] --> A
        G["Environment Variants"] --> A
        G --> F
        
        H["Wrappers"] --- A
        
        I["Agent"] --- A
    end
```

Sources: [README.md:12-16](), [README.md:27-34]()

Minigrid consists of several key components:

1. **MiniGridEnv**: The base environment class that implements the Gymnasium interface
2. **Grid**: 2D grid representation that contains world objects
3. **WorldObjects**: Entities like walls, doors, keys, and goals that populate the grid
4. **Agent**: A triangle-shaped entity controlled by the RL algorithm
5. **Actions**: Discrete actions including movement, turning, and interactions
6. **MissionSpace**: Defines the task objectives represented as text strings
7. **RoomGrid**: Extended environments with connected rooms and more complex layouts
8. **Wrappers**: Modifiers that transform observations or environment behaviors

## Environment Types

Minigrid includes two main categories of environments:

### 1. Original Minigrid Environments

These environments feature a triangle-shaped agent navigating 2D grid maps with various obstacles and goals. Each environment provides a "mission" string that describes the task to be accomplished, such as:
- Navigating to a goal position
- Picking up objects
- Opening doors using keys
- Avoiding obstacles like lava
- Dealing with dynamic obstacles

```mermaid
graph LR
    subgraph "Minigrid Environment Hierarchy"
        A["MiniGridEnv"] --> B["SimpleEnvs"]
        A --> C["MazeEnvs"]
        A --> D["RoomGrid"]
        
        B --> B1["EmptyEnv"]
        B --> B2["DynamicObstaclesEnv"]
        B --> B3["GoToDoorEnv"]
        
        C --> C1["DoorKeyEnv"]
        C --> C2["LavaGapEnv"]
        C --> C3["CrossingEnv"]
        C --> C4["FetchEnv"]
        
        D --> D1["FourRoomsEnv"]
        D --> D2["MultiRoomEnv"]
        D --> D3["ObstructedMazeEnv"]
    end
```

Sources: [README.md:29-30]()

### 2. BabyAI Environments

These environments extend the Minigrid foundation to focus on grounded language learning. They feature:
- Synthetic natural-looking instructions (e.g., "put the red ball next to the box on your left")
- Language-guided navigation and object manipulation
- More complex multi-step tasks requiring instruction following

Sources: [README.md:32-34]()

## Observation and Action Space

```mermaid
graph TD
    subgraph "Observation Space"
        A1["Agent View"] --> A2["Partial Grid Observation"]
        A1 --> A3["Direction"]
        A4["Mission String"] --> A5["Task Description"]
        A6["Optional Components"] --> A7["Full Grid Observation"]
        A6 --> A8["RGB Image"]
        A6 --> A9["Flattened Observation"]
    end
    
    subgraph "Action Space"
        B1["Movement"] --> B2["Forward"]
        B1 --> B3["Turn Left/Right"]
        B4["Interaction"] --> B5["Pick Up"]
        B4 --> B6["Drop"]
        B4 --> B7["Toggle"]
        B4 --> B8["Done"]
    end
```

Sources: [README.md:29-30]()

### Observation Space
- By default, the agent receives a partial view of the grid (what's in front of it)
- The agent's direction is part of the observation
- A mission string describes the task to be completed
- Various wrappers can modify the observation format (RGB images, full observability, etc.)

### Action Space
- Discrete action space with movement actions (forward, turn left/right)
- Interaction actions (pick up, drop, toggle, done)
- The action space is consistent across all environments

## Installation and Basic Usage

Minigrid can be installed via pip:

```
pip install minigrid
```

Basic usage follows the standard Gymnasium interface:

```python
import gymnasium as gym
import minigrid

# Create an environment
env = gym.make("MiniGrid-Empty-5x5-v0")

# Reset the environment
obs, info = env.reset()

# Take actions
action = 0  # forward
next_obs, reward, terminated, truncated, info = env.step(action)
```

Sources: [README.md:20-22]()

## Environment Registration System

All Minigrid environments are registered with Gymnasium, making them easily accessible through the `gym.make()` function. Environments are registered with names following the pattern:

- `MiniGrid-{EnvName}-{Size}-v0` for original Minigrid environments
- `BabyAI-{EnvName}-v0` for BabyAI environments

Each environment can be configured with different parameters to adjust difficulty levels, which is useful for curriculum learning.

Sources: [README.md:27-30]()

## Origin and Development

Minigrid was originally known as "gym-minigrid" and was developed at Mila. The library has been extended with additional environments created at other institutions:

- Dynamic obstacles environments were developed at IAS in TU Darmstadt and the University of Genoa
- BabyAI environments were introduced to study grounded language learning

The project is actively maintained by the Farama Foundation and has been used in numerous research publications.

Sources: [README.md:16-16](), [README.md:41-43]()

## Further Information

For more detailed explanations of the system components and how they interact, see the [System Architecture](#2) page. For information about specific environment types, refer to the [Environment Types](#3) section.

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [minigrid/core/actions.py](minigrid/core/actions.py)
- [minigrid/core/constants.py](minigrid/core/constants.py)
- [minigrid/core/grid.py](minigrid/core/grid.py)
- [minigrid/core/roomgrid.py](minigrid/core/roomgrid.py)
- [minigrid/core/world_object.py](minigrid/core/world_object.py)
- [minigrid/manual_control.py](minigrid/manual_control.py)
- [minigrid/minigrid_env.py](minigrid/minigrid_env.py)

</details>



This page documents the system architecture of Minigrid, explaining the core components that make up the library and how they interact with each other. For information about specific environment types, see [Environment Types](#3), and for usage information, see [Usage Guide](#4).

Minigrid is built as a collection of reinforcement learning environments following the Gymnasium API standard. The architecture is modular, allowing for easy extension and customization of environments.

## High-Level Architecture Overview

The Minigrid architecture consists of several key components that work together to create grid-world environments for reinforcement learning:

```mermaid
graph TD
    subgraph "Core Components"
        MGE["MiniGridEnv"] --> Grid
        MGE --> WorldObj["World Objects"]
        MGE --> Actions
        MGE --> Mission["Mission Space"]
    end
    
    subgraph "Environment Types"
        MGE --> SE["Simple Environments"]
        MGE --> ME["Maze Environments"]
        MGE --> RoomGrid --> RoomGridLevel --> BabyAI["BabyAI Environments"]
    end
    
    subgraph "Observation & Rendering"
        MGE --> ObsGen["Observation Generation"]
        MGE --> Render["Rendering System"]
    end
    
    subgraph "Environment Extensions"
        Wrappers --> MGE
    end
    
    User["Agent/User"] --> Gymnasium --> MGE
```

Sources:
- [minigrid/minigrid_env.py:24-790]()
- [minigrid/core/grid.py:20-328]()
- [minigrid/core/world_object.py:27-294]()
- [minigrid/core/actions.py:7-20]()
- [minigrid/core/roomgrid.py:66-438]()

## Core Components

### MiniGridEnv

The central class in Minigrid is `MiniGridEnv`, which inherits from `gym.Env` and implements the standard Gymnasium interface. This class provides the core functionality for all grid-world environments:

```mermaid
classDiagram
    class gym.Env {
        +reset()
        +step()
        +render()
        +close()
    }
    
    class MiniGridEnv {
        +grid: Grid
        +agent_pos: tuple
        +agent_dir: int
        +mission: str
        +carrying: WorldObj
        +reset()
        +step()
        +_gen_grid()
        +gen_obs()
        +place_obj()
        +place_agent()
        +render()
    }
    
    gym.Env <|-- MiniGridEnv
```

Sources:
- [minigrid/minigrid_env.py:24-790]()

The `MiniGridEnv` class defines:
- The state of the environment (grid, agent position, direction, etc.)
- Core methods like `reset()`, `step()`, and `render()`
- An abstract method `_gen_grid()` that derived environments must implement to create their specific grid layout
- Utility methods for placing objects and the agent in the grid
- Observation generation through the `gen_obs()` method

### Grid

The `Grid` class represents the 2D spatial structure where the environment takes place:

```mermaid
classDiagram
    class Grid {
        +width: int
        +height: int
        +grid: list
        +set(i, j, v)
        +get(i, j)
        +horz_wall(x, y, length)
        +vert_wall(x, y, length)
        +wall_rect(x, y, w, h)
        +rotate_left()
        +slice(topX, topY, width, height)
        +encode()
        +process_vis(agent_pos)
        +render(tile_size, agent_pos, agent_dir)
    }
```

Sources:
- [minigrid/core/grid.py:20-328]()

The Grid provides methods to:
- Get and set objects at specific grid positions
- Create walls (horizontal, vertical, rectangular)
- Rotate or slice portions of the grid
- Encode the grid as a compact numpy array
- Process visibility for partially observable environments
- Render the grid for visualization

### World Objects

All objects that can be placed in the grid inherit from the `WorldObj` base class:

```mermaid
graph TD
    WorldObj --> Door
    WorldObj --> Wall
    WorldObj --> Ball
    WorldObj --> Box
    WorldObj --> Key
    WorldObj --> Floor
    WorldObj --> Goal
    WorldObj --> Lava
    
    WorldObj["WorldObj
    type, color
    can_overlap()
    can_pickup()
    toggle()
    encode()"]
```

Sources:
- [minigrid/core/world_object.py:27-294]()

Each object type has specific properties and behaviors:
- `Door`: Can be opened, closed, or locked (requiring a matching key)
- `Wall`: Blocks agent movement and visibility
- `Key`, `Ball`, `Box`: Can be picked up and carried
- `Goal`: Represents the target location
- `Lava`: Terminates the episode when stepped on

### Actions

The possible actions an agent can take are defined in the `Actions` enumeration:

```mermaid
classDiagram
    class Actions {
        <<enumeration>>
        left = 0
        right = 1
        forward = 2
        pickup = 3
        drop = 4
        toggle = 5
        done = 6
    }
```

Sources:
- [minigrid/core/actions.py:7-20]()

These actions are processed in the environment's `step()` method to update the state of the environment.

## Environment Hierarchy

Minigrid provides a hierarchy of environment classes for different types of grid-world scenarios:

```mermaid
graph TD
    subgraph "Environment Class Hierarchy"
        MiniGridEnv["MiniGridEnv (Base Class)"] --> SimpleEnvs["Simple Environments
        (Empty, DoorKey, Fetch, etc.)"]
        
        MiniGridEnv --> RoomGrid["RoomGrid
        (Multi-room environments)"]
        
        RoomGrid --> MultiRoom["MultiRoomEnv"]
        RoomGrid --> FourRooms["FourRoomsEnv"]
        RoomGrid --> ObstructedMaze["ObstructedMazeEnv"]
        
        RoomGrid --> RoomGridLevel["RoomGridLevel"]
        RoomGridLevel --> BabyAI["BabyAI Environments
        (Language-grounded tasks)"]
    end
```

Sources:
- [minigrid/minigrid_env.py:24-790]()
- [minigrid/core/roomgrid.py:66-438]()
- [README.md:27-34]()

### RoomGrid

The `RoomGrid` class extends `MiniGridEnv` to create environments with multiple connected rooms:

```mermaid
classDiagram
    class MiniGridEnv {
        +grid: Grid
        +agent_pos: tuple
        +agent_dir: int
    }
    
    class RoomGrid {
        +room_size: int
        +num_rows: int
        +num_cols: int
        +room_grid: list[list[Room]]
        +room_from_pos(x, y)
        +get_room(i, j)
        +add_door(i, j, door_idx, color, locked)
        +place_in_room(i, j, obj)
        +connect_all()
    }
    
    class Room {
        +top: tuple
        +size: tuple
        +doors: list
        +neighbors: list
        +objs: list
        +locked: bool
        +rand_pos()
        +pos_inside(x, y)
    }
    
    MiniGridEnv <|-- RoomGrid
```

Sources:
- [minigrid/core/roomgrid.py:23-66]()
- [minigrid/core/roomgrid.py:66-438]()

## Interaction Flow

The following sequence diagram illustrates how agents interact with Minigrid environments:

```mermaid
sequenceDiagram
    participant Agent
    participant Gym as "Gymnasium"
    participant Env as "MiniGridEnv"
    participant Grid
    participant WorldObj as "World Objects"
    
    Agent->>Gym: gym.make("MiniGrid-Empty-5x5-v0")
    Gym->>Env: Create environment
    Env->>Env: _gen_grid()
    Env->>Grid: Initialize grid
    Env->>WorldObj: Place objects
    Gym-->>Agent: Environment instance
    
    Agent->>Env: reset()
    Env->>Env: _gen_grid()
    Env->>Env: place_agent()
    Env->>Env: gen_obs()
    Env-->>Agent: observation, info
    
    loop Environment Interaction
        Agent->>Env: step(action)
        Env->>Env: Process action
        Env->>Grid: Update grid state
        Env->>Env: gen_obs()
        Env-->>Agent: observation, reward, terminated, truncated, info
    end
```

Sources:
- [minigrid/minigrid_env.py:119-595]()
- [minigrid/manual_control.py:37-48]()

## Observation Space

The observation space in Minigrid environments consists of a dictionary with three components:

```mermaid
graph TD
    subgraph "Observation Space"
        Obs["Observation Dict"] --> Image["image: Box(agent_view_size, agent_view_size, 3)"]
        Obs --> Direction["direction: Discrete(4)"]
        Obs --> Mission["mission: MissionSpace"]
    end
    
    Image --> Encoding["3-channel encoding:
    Channel 0: Object type
    Channel 1: Color
    Channel 2: State (open, closed, locked)"]
```

Sources:
- [minigrid/minigrid_env.py:72-84]()
- [minigrid/minigrid_env.py:634-650]()

The `image` component provides a partial view of the grid from the agent's perspective. The visibility is limited by the `agent_view_size` parameter and can be further constrained by walls that block the agent's line of sight.

## Rendering System

Minigrid supports rendering environments for visualization:

```mermaid
graph TD
    subgraph "Rendering System"
        MiniGridEnv --> GetFrame["get_frame()"]
        
        GetFrame --> FullRender["get_full_render()
        (entire grid)"]
        
        GetFrame --> PovRender["get_pov_render()
        (agent's point of view)"]
        
        FullRender --> RenderGrid["Grid.render()"]
        PovRender --> RenderGrid
        
        RenderGrid --> RenderTile["Grid.render_tile()"]
    end
```

Sources:
- [minigrid/minigrid_env.py:652-785]()
- [minigrid/core/grid.py:146-242]()

The rendering system supports two main modes:
1. **Full render**: Shows the entire grid from a top-down perspective
2. **POV render**: Shows only the agent's field of view

## Environment Extensions: Wrappers

Minigrid provides wrappers that modify environment behavior:

```mermaid
graph TD
    subgraph "Environment Wrappers"
        MGE["MiniGridEnv"] --> W1["ImgObsWrapper
        (Image-only observation)"]
        
        MGE --> W2["RGBImgObsWrapper
        (RGB image observation)"]
        
        MGE --> W3["FullyObsWrapper
        (Full observability)"]
        
        MGE --> W4["ViewSizeWrapper
        (Adjust agent's view size)"]
        
        MGE --> W5["ActionBonus/PositionBonus
        (Exploration rewards)"]
    end
```

Sources:
- [minigrid/wrappers.py:11-12]()
- [minigrid/manual_control.py:134-136]()

Wrappers can be applied to modify:
- The observation format (e.g., converting to RGB images)
- The observation space (e.g., changing from partial to full observability)
- The reward structure (e.g., adding exploration bonuses)
- The agent's field of view

## Manual Control

The `ManualControl` class provides a way to interact with environments using keyboard controls:

```mermaid
classDiagram
    class ManualControl {
        +env: Env
        +seed: int
        +start()
        +step(action)
        +reset(seed)
        +key_handler(event)
    }
```

Sources:
- [minigrid/manual_control.py:14-80]()

This feature is useful for debugging, visualization, and understanding environment behavior through direct interaction.

## Summary

The Minigrid architecture is built around a modular design that allows for creating diverse grid-world environments. The core components (`MiniGridEnv`, `Grid`, `WorldObj`, etc.) provide the foundation, while specialized classes like `RoomGrid` extend functionality for specific types of environments. The system follows the Gymnasium API, making it easy to use with standard reinforcement learning algorithms, and provides extensive customization options through environment parameters and wrappers.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minigrid/core/actions.py](minigrid/core/actions.py)
- [minigrid/core/constants.py](minigrid/core/constants.py)
- [minigrid/core/grid.py](minigrid/core/grid.py)
- [minigrid/core/roomgrid.py](minigrid/core/roomgrid.py)
- [minigrid/core/world_object.py](minigrid/core/world_object.py)
- [minigrid/manual_control.py](minigrid/manual_control.py)
- [minigrid/minigrid_env.py](minigrid/minigrid_env.py)

</details>



This page details the fundamental building blocks of Minigrid that power all environments in the framework. These components define the structure of the grid world, how objects behave, and how agents interact with the environment. For information about specific environment types, see [Environment Types](#3).

## Overview of Core Components

Minigrid provides a framework for creating grid-based reinforcement learning environments. The core components work together to create these environments, defining the grid structure, objects within it, possible actions, and the agent's observations.

```mermaid
graph TD
    subgraph "Minigrid Core Architecture"
        MiniGridEnv["MiniGridEnv"] --> Grid
        MiniGridEnv --> WorldObj["World Objects"]
        MiniGridEnv --> Actions
        MiniGridEnv --> MissionSpace
        
        Grid --> WorldObj
        
        WorldObj --> Wall
        WorldObj --> Door
        WorldObj --> Key
        WorldObj --> Ball
        WorldObj --> Box
        WorldObj --> Goal
        WorldObj --> Lava
        WorldObj --> Floor
        
        RoomGrid --> MiniGridEnv
    end
```

Sources: [minigrid/minigrid_env.py:24-790](), [minigrid/core/grid.py:20-328](), [minigrid/core/world_object.py:27-293](), [minigrid/core/roomgrid.py:66-438]()

## MiniGridEnv

The `MiniGridEnv` class is the foundation of all Minigrid environments. It inherits from `gym.Env` and provides the core functionality for creating, manipulating, and rendering grid-world environments.

### Key Properties and Methods

| Property/Method | Description |
|-----------------|-------------|
| `grid` | The 2D grid that makes up the environment |
| `agent_pos` | Current position of the agent in the grid |
| `agent_dir` | Current direction the agent is facing (0=right, 1=down, 2=left, 3=up) |
| `carrying` | Object currently being carried by the agent |
| `mission` | The mission or task description for the environment |
| `reset()` | Reset the environment to an initial state |
| `step(action)` | Perform an action and update the environment state |
| `_gen_grid()` | Abstract method to generate the grid layout |
| `gen_obs()` | Generate the agent's observation |
| `place_obj()` | Place an object randomly in the grid |
| `place_agent()` | Place the agent randomly in the grid |

Sources: [minigrid/minigrid_env.py:24-157](), [minigrid/minigrid_env.py:525-595]()

### Environment Configuration

When creating an environment, several parameters can be configured:

```mermaid
classDiagram
    class "MiniGridEnv" {
        +grid_size: int
        +width: int
        +height: int
        +max_steps: int
        +see_through_walls: bool
        +agent_view_size: int
        +agent_pov: bool
        +render_mode: str
        +highlight: bool
    }
```

Sources: [minigrid/minigrid_env.py:34-47]()

### Observation Space

The default observation is a dictionary containing:

1. **Image**: A partially observable view of the grid (agent_view_size × agent_view_size × 3)
2. **Direction**: The agent's direction (0 to 3)
3. **Mission**: The mission string

```python
observation_space = spaces.Dict({
    "image": image_observation_space,
    "direction": spaces.Discrete(4),
    "mission": mission_space,
})
```

Sources: [minigrid/minigrid_env.py:72-84]()

## Grid

The `Grid` class represents the 2D grid world in which the agent operates. It handles the spatial arrangement of objects, visibility calculations, and rendering.

### Structure and Key Methods

```mermaid
classDiagram
    class "Grid" {
        +width: int
        +height: int
        +grid: list[WorldObj|None]
        +set(i, j, v)
        +get(i, j)
        +rotate_left()
        +slice(topX, topY, width, height)
        +horz_wall(x, y, length)
        +vert_wall(x, y, length)
        +wall_rect(x, y, w, h)
        +render(tile_size, agent_pos)
        +encode(vis_mask)
        +decode(array)
        +process_vis(agent_pos)
    }
```

Sources: [minigrid/core/grid.py:20-328]()

### Grid Coordinates and Rendering

The grid uses a coordinate system where (0,0) is the top-left corner. The grid is rendered by converting each cell into a tile, with objects and the agent drawn on those tiles.

```mermaid
graph TD
    subgraph "Grid Rendering Pipeline"
        Grid["Grid Object"] -->|"encode()"| Array["3D Array Representation"]
        Array -->|"render_tile()"| Tiles["Rendered Tiles"]
        Tiles -->|"render()"| Image["Complete Environment Image"]
    end
```

Sources: [minigrid/core/grid.py:146-242](), [minigrid/core/grid.py:244-268]()

## World Objects

The `WorldObj` class is the base class for all objects that can exist in the grid. Different object types inherit from this class and implement specific behaviors.

### Object Types and Hierarchy

```mermaid
classDiagram
    WorldObj <|-- Wall
    WorldObj <|-- Floor
    WorldObj <|-- Door
    WorldObj <|-- Key
    WorldObj <|-- Ball
    WorldObj <|-- Box
    WorldObj <|-- Goal
    WorldObj <|-- Lava
    
    class "WorldObj" {
        +type: str
        +color: str
        +contains: WorldObj|None
        +init_pos: Point|None
        +cur_pos: Point|None
        +can_overlap(): bool
        +can_pickup(): bool
        +can_contain(): bool
        +see_behind(): bool
        +toggle(env, pos): bool
        +encode(): tuple
        +render(img)
    }
    
    class "Door" {
        +is_open: bool
        +is_locked: bool
        +toggle(env, pos): bool
    }
```

Sources: [minigrid/core/world_object.py:27-106](), [minigrid/core/world_object.py:109-293]()

### Object Properties

Objects in Minigrid have various properties that define their behavior:

| Property | Description |
|----------|-------------|
| `can_overlap()` | Can the agent walk over this object? |
| `can_pickup()` | Can the agent pick up this object? |
| `can_contain()` | Can this object contain another object? |
| `see_behind()` | Can the agent see behind this object? |
| `toggle(env, pos)` | Method to trigger interactions with the object |

Objects are encoded as a 3-tuple of integers representing (object_type, color, state).

Sources: [minigrid/core/world_object.py:45-63](), [minigrid/core/world_object.py:65-102]()

## Actions

The `Actions` enumeration defines the possible actions that an agent can take in the environment.

```mermaid
classDiagram
    class "Actions(IntEnum)" {
        +left: 0
        +right: 1
        +forward: 2
        +pickup: 3
        +drop: 4
        +toggle: 5
        +done: 6
    }
```

When the agent performs an action, the `step()` method in `MiniGridEnv` handles it based on the action type:

| Action | Effect |
|--------|--------|
| `left` | Rotate the agent counter-clockwise |
| `right` | Rotate the agent clockwise |
| `forward` | Move the agent forward one cell |
| `pickup` | Pick up an object in front of the agent |
| `drop` | Drop the carried object in front of the agent |
| `toggle` | Interact with an object in front of the agent |
| `done` | Signal task completion (not used by default) |

Sources: [minigrid/core/actions.py:7-20](), [minigrid/minigrid_env.py:535-591]()

## Agent Observation

The agent's observation is a partial view of the environment centered on the agent. The size of this view is determined by `agent_view_size`.

```mermaid
graph TD
    subgraph "Agent Observation Generation"
        Step1["get_view_exts()"] -->|"Calculate view boundaries"| Step2["gen_obs_grid()"]
        Step2 -->|"Extract visible grid"| Step3["grid.slice()"]
        Step3 -->|"Rotate to agent perspective"| Step4["grid.rotate_left()"]
        Step4 -->|"Process visibility"| Step5["process_vis()"]
        Step5 -->|"Encode grid"| Step6["grid.encode()"]
        Step6 -->|"Create observation dict"| Obs["Observation\n{image, direction, mission}"]
    end
```

Sources: [minigrid/minigrid_env.py:452-484](), [minigrid/minigrid_env.py:597-650]()

### Partial Observability

By default, the agent only observes a subset of the environment centered around itself. The agent's view is affected by:

1. **View size**: Controlled by `agent_view_size` parameter
2. **Occlusion**: Objects like walls that have `see_behind()` return `False` block vision
3. **Direction**: The agent can only see in the direction it's facing unless `agent_pov` is `False`

Sources: [minigrid/minigrid_env.py:452-504](), [minigrid/minigrid_env.py:614-622]()

## RoomGrid

The `RoomGrid` class extends `MiniGridEnv` to provide functionality for creating environments with multiple rooms connected by doors.

```mermaid
classDiagram
    MiniGridEnv <|-- RoomGrid
    Room --* RoomGrid
    
    class "RoomGrid" {
        +room_size: int
        +num_rows: int
        +num_cols: int
        +room_grid: list[list[Room]]
        +place_in_room(i, j, obj)
        +add_object(i, j, kind, color)
        +add_door(i, j, door_idx, color, locked)
        +remove_wall(i, j, wall_idx)
        +connect_all()
        +add_distractors(i, j, num_distractors)
    }
    
    class "Room" {
        +top: tuple[int, int]
        +size: tuple[int, int]
        +doors: list[bool|Door|None]
        +door_pos: list[tuple[int, int]|None]
        +neighbors: list[Room|None]
        +locked: bool
        +objs: list[WorldObj]
        +rand_pos(env)
        +pos_inside(x, y)
    }
```

Sources: [minigrid/core/roomgrid.py:23-63](), [minigrid/core/roomgrid.py:66-438]()

### Room Organization

Rooms in `RoomGrid` are arranged in a grid pattern. Each room is connected to its neighbors by doors or by removing walls. The `RoomGrid` class provides methods to:

1. Add objects to specific rooms
2. Add doors between rooms
3. Remove walls between rooms
4. Connect all rooms to ensure the environment is fully navigable
5. Add distractors (random objects) to make tasks more challenging

Sources: [minigrid/core/roomgrid.py:124-172](), [minigrid/core/roomgrid.py:181-438]()

## Manual Control

The `ManualControl` class provides a way to control the agent manually using keyboard inputs, which is useful for testing and visualization.

```mermaid
sequenceDiagram
    participant User
    participant ManualControl
    participant MiniGridEnv
    
    User->>ManualControl: start()
    loop Until closed
        ManualControl->>ManualControl: Wait for keyboard input
        User->>ManualControl: Press key
        ManualControl->>ManualControl: key_handler(event)
        ManualControl->>MiniGridEnv: step(action)
        MiniGridEnv-->>ManualControl: observation, reward, terminated, truncated, info
        ManualControl->>MiniGridEnv: render()
        MiniGridEnv-->>User: Display environment
    end
```

Sources: [minigrid/manual_control.py:14-80]()

### Key Mappings

| Key | Action |
|-----|--------|
| Left Arrow | Turn left |
| Right Arrow | Turn right |
| Up Arrow | Move forward |
| Space | Toggle |
| Page Up / Tab | Pickup |
| Page Down / Left Shift | Drop |
| Enter | Done |
| Escape | Close environment |
| Backspace | Reset environment |

Sources: [minigrid/manual_control.py:54-80]()

## Integration with Gymnasium

Minigrid environments integrate with the Gymnasium framework, following its interface requirements:

```mermaid
sequenceDiagram
    participant Agent
    participant Gym as "gymnasium.make()"
    participant MiniGridEnv
    
    Agent->>Gym: make("MiniGrid-Empty-5x5-v0")
    Gym->>MiniGridEnv: Create environment
    MiniGridEnv-->>Agent: environment instance
    
    Agent->>MiniGridEnv: reset()
    MiniGridEnv-->>Agent: observation, info
    
    loop Until done
        Agent->>MiniGridEnv: step(action)
        MiniGridEnv-->>Agent: observation, reward, terminated, truncated, info
    end
    
    Agent->>MiniGridEnv: close()
```

This integration allows Minigrid environments to be used with standard reinforcement learning libraries and algorithms that support the Gymnasium interface.

Sources: [minigrid/minigrid_env.py:119-157](), [minigrid/minigrid_env.py:525-595]()

---

# Page: Environment Registration

# Environment Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minigrid/__init__.py](minigrid/__init__.py)
- [minigrid/wrappers.py](minigrid/wrappers.py)
- [setup.py](setup.py)
- [tests/test_envs.py](tests/test_envs.py)
- [tests/test_obstructed_maze.py](tests/test_obstructed_maze.py)
- [tests/test_wrappers.py](tests/test_wrappers.py)

</details>



This page explains how Minigrid environments are registered with the Gymnasium framework, making them available for use in reinforcement learning applications. For information about the types of environments available, see [Environment Types](#3).

## Overview of Environment Registration

Minigrid integrates with the Gymnasium framework by registering its environments through the Gymnasium registration system. This registration process allows users to create Minigrid environments using the standard Gymnasium interface (`gym.make("MiniGrid-EnvName-v0")`).

The registration process connects environment IDs (like `"MiniGrid-Empty-5x5-v0"`) to specific environment classes in the Minigrid codebase, optionally with customization parameters.

```mermaid
graph TD
    subgraph "Environment Registration Process"
        A["Import minigrid"] --> B["Call register_minigrid_envs()"]
        B --> C["Register environments with Gymnasium"]
        C --> D["Environments available via gym.make()"]
    end

    subgraph "Registration Components"
        E["Environment ID"]
        F["Entry Point"]
        G["Customization Parameters"]
    end

    C --- E
    C --- F
    C --- G
```

Sources: [minigrid/__init__.py:13-1127]()

## Registration Function

All Minigrid environments are registered when the package is imported through the `register_minigrid_envs()` function. This function calls Gymnasium's `register()` function for each environment, specifying the environment ID, entry point, and any parameters.

```mermaid
flowchart TD
    A["register_minigrid_envs()"] --> B["Register basic environments"]
    A --> C["Register maze environments"]
    A --> D["Register room environments"]
    A --> E["Register BabyAI language environments"]
    A --> F["Register WFC environments"]
    
    B --> G["Empty, Dynamic Obstacles, etc."]
    C --> H["DoorKey, LavaGap, etc."]
    D --> I["MultiRoom, FourRooms, etc."]
    E --> J["GoTo, Unlock, PutNext, etc."]
    F --> K["WFC presets"]
    
    G --> L["Available via gym.make()"]
    H --> L
    I --> L
    J --> L
    K --> L
```

Sources: [minigrid/__init__.py:13-1127]()

## Environment ID Structure

Minigrid environment IDs follow a structured naming convention that reflects the type of environment, its characteristics, and version:

- **MiniGrid-EnvName-vX**: Standard environments
- **MiniGrid-EnvName-SizeNObjects-vX**: Parameterized environments with size/object count
- **BabyAI-EnvName-vX**: Language-instruction environments

| ID Pattern | Example | Description |
|------------|---------|-------------|
| MiniGrid-EnvName-vX | MiniGrid-Empty-v0 | Base environment |
| MiniGrid-EnvName-Size-vX | MiniGrid-Empty-5x5-v0 | Size-specific variant |
| MiniGrid-EnvName-SizeNParam-vX | MiniGrid-Dynamic-Obstacles-8x8-v0 | Size and parameter variant |
| BabyAI-EnvName-vX | BabyAI-GoToObj-v0 | Language-based environment |

Sources: [minigrid/__init__.py:17-1120]()

## Registration Code Structure

The core of the registration process is a series of calls to the Gymnasium `register()` function. Each call specifies:

1. **id**: The unique identifier for the environment
2. **entry_point**: The Python path to the environment class
3. **kwargs**: Optional parameters to customize the environment

Here's a typical registration call:

```python
register(
    id="MiniGrid-Empty-5x5-v0",
    entry_point="minigrid.envs:EmptyEnv",
    kwargs={"size": 5},
)
```

This structure allows for registering multiple variants of the same environment with different parameters.

```mermaid
classDiagram
    class "Environment Registration" {
        id: String
        entry_point: String
        kwargs: Dictionary
    }
    
    "Environment Registration" --> "Gymnasium Registry"
    "Environment Registration" --> "Minigrid Environment"
    
    class "Minigrid Environment" {
        EmptyEnv
        DoorKeyEnv
        LavaGapEnv
        MultiRoomEnv
        BabyAI Environments
        etc.
    }
```

Sources: [minigrid/__init__.py:158-162]()

## Environment Categories

Minigrid organizes registered environments into several categories:

### 1. Simple Grid Environments

These include basic environments like Empty, Dynamic Obstacles, and GoToDoor:

```python
register(
    id="MiniGrid-Empty-5x5-v0",
    entry_point="minigrid.envs:EmptyEnv",
    kwargs={"size": 5},
)
```

### 2. Maze Environments

More complex environments with obstacles and navigation challenges:

```python
register(
    id="MiniGrid-DoorKey-8x8-v0",
    entry_point="minigrid.envs:DoorKeyEnv",
    kwargs={"size": 8},
)
```

### 3. Room-based Environments

Environments with multiple rooms:

```python
register(
    id="MiniGrid-MultiRoom-N6-v0",
    entry_point="minigrid.envs:MultiRoomEnv",
    kwargs={"minNumRooms": 6, "maxNumRooms": 6},
)
```

### 4. BabyAI Language Environments

Environments that include language instructions:

```python
register(
    id="BabyAI-GoToRedBall-v0",
    entry_point="minigrid.envs.babyai:GoToRedBall",
)
```

### 5. Wave Function Collapse Environments

Generated environments using wave function collapse algorithm:

```python
register_wfc_presets(WFC_PRESETS, register)
```

Sources: [minigrid/__init__.py:17-560]()

## Environment Customization

Many Minigrid environments accept parameters that customize their behavior. These parameters are specified in the `kwargs` argument during registration:

```mermaid
graph TD
    subgraph "Environment Parameters"
        A["size"] --> B["Grid dimensions"]
        C["agent_start_pos"] --> D["Starting position"]
        E["numObjs"] --> F["Number of objects"]
        G["minNumRooms/maxNumRooms"] --> H["Room count range"]
        I["room_size"] --> J["Size of rooms"]
        K["num_crossings"] --> L["Number of crossings"]
    end
```

Common customization parameters include:

| Parameter | Purpose | Example |
|-----------|---------|---------|
| size | Grid dimensions | `"size": 8` |
| agent_start_pos | Fixed or random start position | `"agent_start_pos": None` (random) |
| numObjs | Number of objects | `"numObjs": 3` |
| minNumRooms/maxNumRooms | Room count range | `"minNumRooms": 6, "maxNumRooms": 6` |
| room_size | Size of rooms | `"room_size": 5` |
| obstacle_type | Type of obstacle | `"obstacle_type": Wall` |

Sources: [minigrid/__init__.py:94-109](), [minigrid/__init__.py:362-378]()

## Using Registered Environments

Once registered, Minigrid environments can be created using the standard Gymnasium interface:

```python
import gymnasium as gym
import minigrid

# Create a simple environment
env = gym.make("MiniGrid-Empty-5x5-v0")

# Create a custom environment
env = gym.make("MiniGrid-MultiRoom-N4-S5-v0")

# Create a BabyAI language environment
env = gym.make("BabyAI-GoToObj-v0")
```

The registration process happens automatically when you import the Minigrid package.

```mermaid
sequenceDiagram
    participant User
    participant Gymnasium
    participant Minigrid
    
    User->>Minigrid: import minigrid
    Minigrid->>Minigrid: register_minigrid_envs()
    Minigrid->>Gymnasium: register all environments
    
    User->>Gymnasium: gym.make("MiniGrid-Empty-5x5-v0")
    Gymnasium->>Minigrid: create EmptyEnv(size=5)
    Minigrid-->>User: environment instance
```

Sources: [minigrid/__init__.py:1127]()

## Registration Implementation Details

The environment registration is implemented in `minigrid/__init__.py`, which defines the `register_minigrid_envs()` function. This function organizes the registration of all Minigrid environments.

The function groups environment registrations by type, with comments separating each group (e.g., "# Empty", "# DoorKey", "# MultiRoom", etc.). Each group contains registrations for variants of that environment type.

For Wave Function Collapse environments, a separate function `register_wfc_presets()` is called to register environments based on predefined presets.

The `register_minigrid_envs()` function is called when the Minigrid package is imported, making all environments available through the Gymnasium interface.

Sources: [minigrid/__init__.py:13-1127]()

## Extending with Custom Environments

Users can register their own custom environments by following the same pattern used in Minigrid:

1. Create an environment class that inherits from `MiniGridEnv`
2. Register the environment using the Gymnasium `register()` function
3. Use `gym.make()` to create instances of the environment

For example:

```python
from gymnasium.envs.registration import register
from minigrid.minigrid_env import MiniGridEnv

# Define a custom environment
class MyCustomEnv(MiniGridEnv):
    # Environment implementation
    ...

# Register the environment
register(
    id="MiniGrid-CustomEnv-v0",
    entry_point="my_module:MyCustomEnv",
    kwargs={"custom_param": value},
)

# Create an instance
env = gym.make("MiniGrid-CustomEnv-v0")
```

For more information on creating custom environments, see [Creating Custom Environments](#3.4).

Sources: [minigrid/__init__.py:3-4]()

---

# Page: Wrappers

# Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/wrappers.md](docs/api/wrappers.md)
- [minigrid/__init__.py](minigrid/__init__.py)
- [minigrid/wrappers.py](minigrid/wrappers.py)
- [tests/test_envs.py](tests/test_envs.py)
- [tests/test_obstructed_maze.py](tests/test_obstructed_maze.py)
- [tests/test_wrappers.py](tests/test_wrappers.py)

</details>



## Introduction to Minigrid Wrappers

Wrappers in Minigrid are components that modify the behavior of environments without altering their underlying implementation. They follow the Gymnasium wrapper interface and can transform observations, actions, rewards, or other aspects of environment functionality. This page documents the various wrappers available in Minigrid, their purposes, and how to use them.

Sources: [minigrid/wrappers.py:1-15]()

## Wrapper Architecture

Minigrid wrappers extend the standard Gymnasium wrapper classes to provide specific functionality. Each wrapper type inherits from a base class that defines how it interacts with the environment.

```mermaid
classDiagram
    class "gymnasium.Wrapper" {
        +env: gym.Env
        +reset()
        +step()
    }
    class "gymnasium.ObservationWrapper" {
        +observation_space
        +observation()
    }
    class "gymnasium.ActionWrapper" {
        +action_space
        +action()
    }
    class "gymnasium.RewardWrapper" {
        +reward()
    }
    
    "gymnasium.Wrapper" <|-- "minigrid.wrappers.ReseedWrapper"
    "gymnasium.Wrapper" <|-- "minigrid.wrappers.ActionBonus"
    "gymnasium.Wrapper" <|-- "minigrid.wrappers.PositionBonus"
    "gymnasium.Wrapper" <|-- "minigrid.wrappers.NoDeath"
    
    "gymnasium.ObservationWrapper" <|-- "minigrid.wrappers.ImgObsWrapper"
    "gymnasium.ObservationWrapper" <|-- "minigrid.wrappers.OneHotPartialObsWrapper"
    "gymnasium.ObservationWrapper" <|-- "minigrid.wrappers.RGBImgObsWrapper"
    "gymnasium.ObservationWrapper" <|-- "minigrid.wrappers.RGBImgPartialObsWrapper"
    "gymnasium.ObservationWrapper" <|-- "minigrid.wrappers.FullyObsWrapper"
    "gymnasium.ObservationWrapper" <|-- "minigrid.wrappers.DictObservationSpaceWrapper"
    "gymnasium.ObservationWrapper" <|-- "minigrid.wrappers.FlatObsWrapper"
    "gymnasium.ObservationWrapper" <|-- "minigrid.wrappers.ViewSizeWrapper"
    "gymnasium.ObservationWrapper" <|-- "minigrid.wrappers.DirectionObsWrapper"
    "gymnasium.ObservationWrapper" <|-- "minigrid.wrappers.SymbolicObsWrapper"
    
    "gymnasium.ActionWrapper" <|-- "minigrid.wrappers.StochasticActionWrapper"
```

Sources: [minigrid/wrappers.py:9-14]()

## Using Wrappers

Wrappers can be applied to Minigrid environments using the standard Gymnasium pattern. Multiple wrappers can be stacked to combine their effects:

```mermaid
sequenceDiagram
    participant User
    participant Environment
    participant Wrapper1
    participant Wrapper2
    participant Wrapper3
    
    User->>Environment: Create base environment
    User->>Wrapper1: Apply first wrapper
    Wrapper1->>Environment: Wrap environment
    User->>Wrapper2: Apply second wrapper
    Wrapper2->>Wrapper1: Wrap wrapped environment
    User->>Wrapper3: Apply third wrapper
    Wrapper3->>Wrapper2: Wrap double-wrapped environment
    
    User->>Wrapper3: reset()
    Wrapper3->>Wrapper2: reset()
    Wrapper2->>Wrapper1: reset()
    Wrapper1->>Environment: reset()
    Environment-->>Wrapper1: observation, info
    Wrapper1-->>Wrapper2: modified observation, info
    Wrapper2-->>Wrapper3: modified observation, info
    Wrapper3-->>User: final observation, info
    
    User->>Wrapper3: step(action)
    Wrapper3->>Wrapper2: modified action
    Wrapper2->>Wrapper1: modified action
    Wrapper1->>Environment: modified action
    Environment-->>Wrapper1: observation, reward, terminated, truncated, info
    Wrapper1-->>Wrapper2: modified observation, reward, terminated, truncated, info
    Wrapper2-->>Wrapper3: modified observation, reward, terminated, truncated, info
    Wrapper3-->>User: final observation, reward, terminated, truncated, info
```

Example of applying multiple wrappers:

```python
import gymnasium as gym
from minigrid.wrappers import ImgObsWrapper, RGBImgObsWrapper, FullyObsWrapper

# Create base environment
env = gym.make("MiniGrid-Empty-8x8-v0")

# Apply wrappers
env = FullyObsWrapper(env)  # Use the full grid as observation
env = RGBImgObsWrapper(env)  # Convert to RGB image
env = ImgObsWrapper(env)     # Use only the image as observation

# Now interact with the wrapped environment
obs, info = env.reset()
action = env.action_space.sample()
next_obs, reward, terminated, truncated, info = env.step(action)
```

Sources: [minigrid/wrappers.py:15-883](), [tests/test_wrappers.py:142-184]()

## Observation Wrappers

These wrappers modify the observations returned by the environment, often changing the observation space.

### Image Observation Wrappers

| Wrapper | Description | Observation Space | Example Use Case |
|---------|-------------|------------------|------------------|
| `ImgObsWrapper` | Uses only the image component of the observation, removing mission text | `Box(low=0, high=255, shape=(view_size, view_size, 3))` | When only visual information is needed |
| `RGBImgObsWrapper` | Converts the symbolic grid to a rendered RGB image | `Box(low=0, high=255, shape=(height*tile_size, width*tile_size, 3))` | For agent training in pixel space |
| `RGBImgPartialObsWrapper` | Converts the agent's partial view to a rendered RGB image | `Box(low=0, high=255, shape=(obs_shape[0]*tile_size, obs_shape[1]*tile_size, 3))` | For agent training in pixel space with partial observability |
| `OneHotPartialObsWrapper` | Provides a one-hot encoding of the agent's partial view | `Box(low=0, high=255, shape=(obs_shape[0], obs_shape[1], num_bits))` | For structured representation of observations |

Sources: [minigrid/wrappers.py:187-380]()

### Grid and View Wrappers

| Wrapper | Description | Observation Space | Example Use Case |
|---------|-------------|------------------|------------------|
| `FullyObsWrapper` | Provides full observability of the grid instead of the agent's partial view | `Box(low=0, high=255, shape=(width, height, 3))` | When needing full information about the environment |
| `ViewSizeWrapper` | Customizes the size of the agent's view | `Box(low=0, high=255, shape=(agent_view_size, agent_view_size, 3))` | To adjust the difficulty or information available |
| `SymbolicObsWrapper` | Provides a symbolic representation of the grid | `Box(low=0, high=max(OBJECT_TO_IDX.values()), shape=(width, height, 3))` | For structured state representations |

Sources: [minigrid/wrappers.py:383-781]()

### Mission and Direction Wrappers

| Wrapper | Description | Observation Space | Example Use Case |
|---------|-------------|------------------|------------------|
| `DirectionObsWrapper` | Adds the direction (slope or angle) to the goal as an observation | Adds `goal_direction` to observation dict | When needing explicit goal direction |
| `DictObservationSpaceWrapper` | Transforms textual instructions into numerical arrays | Changes `mission` from string to `MultiDiscrete` | For training on text instructions |
| `FlatObsWrapper` | Encodes mission strings using one-hot scheme and flattens all observations | `Box(low=0, high=255, shape=(img_size + numCharCodes * maxStrLen,))` | For simple models that require flat inputs |

Sources: [minigrid/wrappers.py:429-625](), [minigrid/wrappers.py:676-726]()

## Reward Modification Wrappers

These wrappers alter the reward structure to encourage specific behaviors:

| Wrapper | Description | Reward Modification | Example Use Case |
|---------|-------------|---------------------|------------------|
| `ActionBonus` | Adds exploration bonus for less visited (state, action) pairs | `reward += 1/sqrt(visit_count)` | To encourage exploration of actions |
| `PositionBonus` | Adds exploration bonus for less visited positions | `reward += 1/sqrt(visit_count)` | To encourage exploration of the grid |

Sources: [minigrid/wrappers.py:68-184]()

## Other Environment Wrappers

These wrappers modify other aspects of environment behavior:

| Wrapper | Description | Modification | Example Use Case |
|---------|-------------|--------------|------------------|
| `ReseedWrapper` | Regenerates environment with the same set of seeds | Controls environment randomization | For reproducible environment sequences |
| `StochasticActionWrapper` | Adds randomness to action execution | Action executed with probability `prob` | To simulate action uncertainty |
| `NoDeath` | Prevents death in specific cells | Replaces termination with negative reward | To allow learning without episode reset |

Sources: [minigrid/wrappers.py:15-67](), [minigrid/wrappers.py:785-882]()

## Wrapper Interaction Flow

This diagram illustrates how data flows through a typical wrapper stack during environment interaction:

```mermaid
flowchart TD
    subgraph "Agent Interaction"
        Agent["Agent/Algorithm"]
    end

    subgraph "Observation Wrappers"
        ImgObs["ImgObsWrapper"]
        RGBImg["RGBImgObsWrapper"]
    end

    subgraph "Reward Wrappers"
        ActionB["ActionBonus"]
    end

    subgraph "Environment Wrappers"
        NoDeathW["NoDeath"]
    end

    subgraph "Core Environment"
        MiniGridEnv["MiniGridEnv"]
    end

    Agent -->|"1. action"| ImgObs
    ImgObs -->|"2. pass action"| RGBImg
    RGBImg -->|"3. pass action"| ActionB
    ActionB -->|"4. pass action"| NoDeathW
    NoDeathW -->|"5. pass action"| MiniGridEnv
    
    MiniGridEnv -->|"6. raw observation, reward, terminated, truncated, info"| NoDeathW
    NoDeathW -->|"7. modified terminated, reward"| ActionB
    ActionB -->|"8. modified reward"| RGBImg
    RGBImg -->|"9. RGB image observation"| ImgObs
    ImgObs -->|"10. image-only observation"| Agent
```

Sources: [minigrid/wrappers.py:15-883](), [tests/test_wrappers.py:36-184]()

## Common Wrapper Combinations

Here are some common wrapper combinations used in practice:

| Purpose | Wrapper Combination | Effect |
|---------|---------------------|--------|
| Image-based agent training | `RGBImgObsWrapper` + `ImgObsWrapper` | Provides RGB pixel observations without text |
| Full observability with RGB | `FullyObsWrapper` + `RGBImgObsWrapper` | Shows the entire grid as an RGB image |
| Exploration encouragement | `ActionBonus` + `PositionBonus` | Rewards both action and position exploration |
| Simplified learning | `FlatObsWrapper` | Provides a flattened representation for simple models |
| Custom field of view | `ViewSizeWrapper` | Adjusts the agent's visibility range |

Sources: [tests/test_wrappers.py:154-168](), [tests/test_wrappers.py:187-208]()

## Example Usage of Key Wrappers

### Observation Transformation

```python
# Using ImgObsWrapper to get only image observations
env = gym.make("MiniGrid-Empty-5x5-v0")
env = ImgObsWrapper(env)
obs, _ = env.reset()
# obs is now a numpy array of shape (7, 7, 3) instead of a dictionary

# Using RGBImgObsWrapper to get rendered RGB images
env = gym.make("MiniGrid-Empty-5x5-v0")
env = RGBImgObsWrapper(env)
obs, _ = env.reset()
# obs['image'] is now an RGB rendering of the environment

# Using FullyObsWrapper to get full grid observation
env = gym.make("MiniGrid-Empty-5x5-v0")
env = FullyObsWrapper(env)
obs, _ = env.reset()
# obs['image'] now contains the full grid (5x5x3) instead of partial view (7x7x3)
```

### Reward Modification

```python
# Using ActionBonus to encourage exploration
env = gym.make("MiniGrid-Empty-16x16-v0")
env = ActionBonus(env)
obs, _ = env.reset()
# Each (state, action) pair will receive a bonus based on visit count

# Using PositionBonus to encourage exploration of new positions
env = gym.make("MiniGrid-Empty-16x16-v0")
env = PositionBonus(env)
obs, _ = env.reset()
# Each unique position will receive a bonus based on visit count
```

### Environment Behavior Modification

```python
# Using ReseedWrapper for reproducible environment sequences
env = gym.make("MiniGrid-Empty-5x5-v0")
env = ReseedWrapper(env, seeds=[123, 456, 789])
# The environment will cycle through the provided seeds on reset

# Using NoDeath to prevent episode termination
env = gym.make("MiniGrid-LavaCrossingS9N1-v0")
env = NoDeath(env, no_death_types=("lava",), death_cost=-1.0)
# The agent will receive a negative reward instead of terminating when stepping on lava
```

Sources: [minigrid/wrappers.py:15-883](), [tests/test_wrappers.py:84-132](), [tests/test_wrappers.py:364-394]()

## Compatibility Notes

- Not all wrappers are compatible with all environments:
  - `DictObservationSpaceWrapper` and `FlatObsWrapper` are not compatible with BabyAI environments due to their specific language components
  - Wrappers that modify observation shape (like `ViewSizeWrapper`) may require adjustments to agent network architectures

- Multiple observation wrappers can be combined, but the order matters:
  - Apply wrappers that modify the grid structure first (`FullyObsWrapper`, `ViewSizeWrapper`)
  - Then apply wrappers that convert to visual formats (`RGBImgObsWrapper`, `RGBImgPartialObsWrapper`)
  - Finally apply wrappers that simplify or flatten the observation space (`ImgObsWrapper`, `FlatObsWrapper`)

Sources: [minigrid/wrappers.py:429-449](), [minigrid/wrappers.py:557-563](), [tests/test_wrappers.py:169-175]()

---

# Page: Environment Types

# Environment Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [minigrid/envs/babyai/goto.py](minigrid/envs/babyai/goto.py)
- [minigrid/envs/babyai/open.py](minigrid/envs/babyai/open.py)
- [minigrid/envs/babyai/other.py](minigrid/envs/babyai/other.py)
- [minigrid/envs/babyai/pickup.py](minigrid/envs/babyai/pickup.py)
- [minigrid/envs/babyai/putnext.py](minigrid/envs/babyai/putnext.py)
- [minigrid/envs/babyai/synth.py](minigrid/envs/babyai/synth.py)
- [minigrid/envs/babyai/unlock.py](minigrid/envs/babyai/unlock.py)
- [minigrid/envs/blockedunlockpickup.py](minigrid/envs/blockedunlockpickup.py)
- [minigrid/envs/distshift.py](minigrid/envs/distshift.py)
- [minigrid/envs/doorkey.py](minigrid/envs/doorkey.py)
- [minigrid/envs/fetch.py](minigrid/envs/fetch.py)
- [minigrid/envs/keycorridor.py](minigrid/envs/keycorridor.py)
- [minigrid/envs/lavagap.py](minigrid/envs/lavagap.py)
- [minigrid/envs/obstructedmaze.py](minigrid/envs/obstructedmaze.py)
- [minigrid/envs/unlock.py](minigrid/envs/unlock.py)

</details>



This page provides an overview of the different types of environments available in the Minigrid library. Minigrid offers a diverse collection of discrete grid-world environments for reinforcement learning research, each designed with specific challenges and learning objectives. For information about using these environments in your code, see [Usage Guide](#4).

## Overview of Environment Categories

Minigrid environments can be broadly classified into two major groups:

1. **Minigrid Environments**: The original collection of grid-world environments featuring a triangle-shaped agent that navigates 2D maps with various obstacles and objectives.

2. **BabyAI Environments**: A set of environments derived from Minigrid, designed specifically for research on grounded language learning with synthetic natural-looking instructions.

```mermaid
graph TD
    subgraph "Environment Types"
        MG["Minigrid Environments"]
        BA["BabyAI Environments"]
        
        MG --> SimpleGrid["Simple Grid Environments"]
        MG --> MultiRoom["Multi-Room Environments"]
        
        BA --> Language["Language-based Instruction Environments"]
        
        SimpleGrid --> SimpleEnv["Empty, CrossingEnv, DynamicObstacles"]
        SimpleGrid --> DoorKey["DoorKey, UnlockPickup"]
        SimpleGrid --> ObstacleEnv["LavaGap, DistShift"]
        SimpleGrid --> FetchEnv["Fetch"]
        
        MultiRoom --> MM["MultiRoom"]
        MultiRoom --> FM["FourRooms"]
        MultiRoom --> OM["ObstructedMaze"]
        
        Language --> Goto["GoTo (navigation)"]
        Language --> Pickup["Pickup (object interaction)"]
        Language --> PutNext["PutNext (object placement)"]
        Language --> Open["Open (door interaction)"]
        Language --> Unlock["Unlock (key usage)"]
        Language --> Synth["Synth (combined tasks)"]
    end
```

Sources: [README.md:26-34]()

## Environment Architecture

All Minigrid environments inherit from the core `MiniGridEnv` class, which provides the basic functionality for grid-world environments. The `RoomGrid` class extends this to create environments with multiple connected rooms.

```mermaid
classDiagram
    class MiniGridEnv {
        +Grid grid
        +Agent agent_pos, agent_dir
        +Mission mission
        +reset()
        +step(action)
        +_gen_grid(width, height)
    }
    
    class RoomGrid {
        +rooms[][]
        +room_size
        +add_door(i, j, dir)
        +add_object(i, j, kind, color)
        +connect_all()
        +connect_rooms(room1, room2)
    }
    
    class SimpleGridEnv {
        +_gen_grid(width, height)
    }
    
    class RoomGridLevel {
        +RoomGrid roomgrid
        +gen_mission()
    }
    
    MiniGridEnv <|-- RoomGrid
    MiniGridEnv <|-- SimpleGridEnv
    RoomGrid <|-- RoomGridLevel
    
    class DoorKeyEnv {
        +_gen_grid(width, height)
    }
    
    class LavaGapEnv {
        +_gen_grid(width, height)
    }
    
    class ObstructedMazeEnv {
        +_gen_grid(width, height)
        +add_door(i, j, door_idx, color, locked, key_in_box, blocked)
    }
    
    SimpleGridEnv <|-- DoorKeyEnv
    SimpleGridEnv <|-- LavaGapEnv
    RoomGrid <|-- ObstructedMazeEnv
    
    class BabyAIEnv {
        +instrs
        +gen_mission()
    }
    
    RoomGridLevel <|-- BabyAIEnv
```

Sources: [minigrid/envs/doorkey.py:9-99](), [minigrid/envs/obstructedmaze.py:9-196](), [minigrid/envs/lavagap.py:11-135]()

## Simple Grid Environments

Simple Grid Environments are the basic building blocks of Minigrid. They typically consist of a single room or simple layout with specific challenges.

### Key Characteristics

- Usually a single room or simple layout
- Focused on a specific challenge or skill (navigation, key usage, obstacle avoidance)
- Often used as building blocks for more complex environments

### Common Simple Grid Environments

| Environment | Description | Key Challenge |
|-------------|-------------|---------------|
| DoorKey | Agent must find a key to unlock a door and reach the goal | Sparse reward problem requiring planning |
| LavaGap | Agent must navigate through a narrow gap in deadly lava | Safety exploration, risk assessment |
| DistShift | Agent must reach goal while avoiding lava, with two variants for testing generalization | Generalization testing |
| Fetch | Agent must pick up a specific object described in the mission | Following instructions |

### Example: DoorKey Environment

The DoorKey environment is a classic example that requires the agent to find a key, unlock a door, and navigate to the goal.

```mermaid
graph TD
    subgraph "DoorKey Environment Flow"
        A["Environment Initialization"] --> B["Generate Grid with Wall, Door, Key"]
        B --> C["Agent Takes Action"]
        C --> D{"Agent Picked Up Key?"}
        D -->|"No"| C
        D -->|"Yes"| E{"Agent Unlocked Door?"}
        E -->|"No"| C
        E -->|"Yes"| F{"Agent Reached Goal?"}
        F -->|"No"| C
        F -->|"Yes"| G["Episode Success"]
    end
```

Sources: [minigrid/envs/doorkey.py:9-99](), [minigrid/envs/lavagap.py:11-135](), [minigrid/envs/distshift.py:9-120](), [minigrid/envs/fetch.py:10-175]()

## Multi-Room Environments

Multi-room environments feature multiple connected rooms that the agent must navigate between to complete its objective. These environments test an agent's exploration and navigation capabilities in more complex spaces.

### Key Characteristics

- Multiple connected rooms
- Requires navigation between rooms to complete objectives
- Often involves unlocking doors and solving puzzles across rooms
- Tests longer-horizon planning and exploration

### Common Multi-Room Environments

| Environment | Description | Key Challenge |
|-------------|-------------|---------------|
| MultiRoom | Multiple rooms connected by doors with random layouts | Exploration and navigation |
| ObstructedMaze | Agent must find a key, navigate around obstacles, unlock doors, and reach a goal | Complex puzzle solving with sequential steps |
| KeyCorridor | Agent must find a key in one room to unlock a door in another | Exploration and memory |
| BlockedUnlockPickup | Agent must move a blocking object, get a key, unlock a door, and pick up an object | Sequential problem-solving |

### Example: ObstructedMaze Environment

The ObstructedMaze environment presents a complex challenge where the agent must navigate a maze with locked doors, find keys (sometimes hidden in boxes), and deal with obstacles blocking doors.

```mermaid
graph TD
    subgraph "ObstructedMaze Environment Structure"
        A["Initialize Environment"] --> B["Generate Room Grid"]
        B --> C["Add Locked Doors"]
        C --> D["Add Keys (Possibly in Boxes)"]
        D --> E["Add Blocking Balls"]
        E --> F["Place Goal Object"]
        F --> G["Agent Explores"]
        G --> H{"Find Key?"}
        H -->|"No"| G
        H -->|"Yes"| I{"Clear Obstacles?"}
        I -->|"No"| G
        I -->|"Yes"| J{"Unlock Door?"}
        J -->|"No"| G
        J -->|"Yes"| K{"Reach Goal Object?"}
        K -->|"No"| G
        K -->|"Yes"| L["Episode Success"]
    end
```

Sources: [minigrid/envs/obstructedmaze.py:9-271](), [minigrid/envs/keycorridor.py:8-137](), [minigrid/envs/blockedunlockpickup.py:9-116](), [minigrid/envs/unlock.py:7-97]()

## BabyAI Language Environments

BabyAI environments extend Minigrid with a focus on language-grounded reinforcement learning. These environments provide the agent with natural language instructions that specify the task to be completed.

### Key Characteristics

- Natural language instructions guide the agent
- Instructions may specify objects, actions, and spatial relationships
- Environments test language understanding and following
- Often involve multiple steps or complex reasoning

### Mission Space to Environment Mapping

```mermaid
graph LR
    subgraph "Natural Language to Environment Action Flow"
        A["Mission String"] --> B["Instruction Parsing"]
        B --> C["Instruction Verification"]
        C --> D["Environment Observation"]
        D --> E["Agent Policy"]
        E --> F["Action Selection"]
        F --> G["Environment Update"]
        G --> D
    end
```

### Common BabyAI Environment Types

| Environment Type | Example Mission | Primary Challenge |
|------------------|----------------|-------------------|
| GoTo | "go to the red ball" | Navigation to specific objects |
| Pickup | "pick up the green key" | Object interaction and identification |
| Open | "open the blue door" | Interacting with specific environmental elements |
| PutNext | "put the red ball next to the blue box" | Object placement and spatial reasoning |
| Unlock | "unlock the yellow door" | Complex sequential actions |
| Synth | Combined instructions of various types | Following complex instruction sequences |

### BabyAI Environment Structure

BabyAI environments use a specialized `RoomGridLevel` class that extends `RoomGrid` with additional functionality for instruction-following tasks.

```mermaid
graph TD
    subgraph "BabyAI Environment Architecture"
        A["RoomGridLevel"] --> B["Environment Types"]
        
        B --> C["GoTo Environments"]
        B --> D["Pickup Environments"]
        B --> E["Open Environments"]
        B --> F["PutNext Environments"]
        B --> G["Unlock Environments"]
        B --> H["Synth Environments"]
        
        C --> C1["GoToRedBall"]
        C --> C2["GoToObj"]
        C --> C3["GoToLocal"]
        C --> C4["GoToObjDoor"]
        
        D --> D1["Pickup"]
        D --> D2["UnblockPickup"]
        D --> D3["PickupLoc"]
        
        E --> E1["Open"]
        E --> E2["OpenDoor"]
        E --> E3["OpenTwoDoors"]
        
        F --> F1["PutNextLocal"]
        F --> F2["PutNext"]
        
        G --> G1["Unlock"]
        G --> G2["UnlockPickup"]
        G --> G3["BlockedUnlockPickup"]
        
        H --> H1["Synth"]
        H --> H2["SynthLoc"]
        H --> H3["SynthSeq"]
        H --> H4["BossLevel"]
    end
```

Sources: [minigrid/envs/babyai/goto.py:13-816](), [minigrid/envs/babyai/pickup.py:13-363](), [minigrid/envs/babyai/open.py:19-424](), [minigrid/envs/babyai/putnext.py:12-203](), [minigrid/envs/babyai/unlock.py:14-473](), [minigrid/envs/babyai/synth.py:12-577]()

### Example: Instruction Following in GoTo Environment

```mermaid
flowchart TD
    subgraph "Instruction Following Process"
        A["Mission: 'go to the red ball'"] --> B["Environment Creation"]
        B --> C["Parse Instruction"]
        C --> D["Identify Target Object (red ball)"]
        D --> E["Agent Observes Environment"]
        E --> F["Agent Navigates"]
        F --> G{"Agent at Target?"}
        G -->|"No"| E
        G -->|"Yes"| H["Success"]
    end
```

The GoTo environments require the agent to navigate to a specific object described in the mission. The environment verifies success when the agent is adjacent to the target object.

Sources: [minigrid/envs/babyai/goto.py:13-816]()

## Complexity Progression and Curriculum Learning

Minigrid environments are designed to support curriculum learning, with a progression from simple to complex tasks. This allows researchers to train agents on increasingly difficult challenges.

```mermaid
graph LR
    subgraph "Curriculum Progression"
        A["Simple Navigation: Empty"] --> B["Basic Object Interaction: DoorKey"]
        B --> C["Multi-Room Navigation: MultiRoom"]
        C --> D["Complex Puzzles: ObstructedMaze"]
        D --> E["Language Understanding: BabyAI GoTo"]
        E --> F["Complex Language Tasks: BabyAI Synth"]
    end
```

For the most complex environments, like BabyAI BossLevel, agents need to understand complex language instructions and perform sequences of actions involving multiple objects and rooms.

Sources: [minigrid/envs/babyai/synth.py:388-577](), [README.md:26-34]()

## Environment Registration System

All environments are registered with Gymnasium, allowing them to be created using the standard `gym.make()` API. The registration system uses a naming convention to identify different environment variants.

### Naming Convention for Registered Environments

- Minigrid environments: `MiniGrid-[EnvName]-[Parameters]-v0`
- BabyAI environments: `BabyAI-[EnvName]-v0`

For example:
- `MiniGrid-DoorKey-8x8-v0`: An 8x8 grid with the DoorKey environment
- `BabyAI-GoToRedBall-v0`: A BabyAI environment where the agent needs to go to a red ball

Most environments have multiple registered configurations with different parameters (like size, number of rooms, etc.).

Sources: [minigrid/envs/doorkey.py:55-58](), [minigrid/envs/babyai/goto.py:59-67]()

## Custom Environment Creation

Researchers can create custom environments by extending the `MiniGridEnv` class or one of its subclasses. The main requirements are to implement the `_gen_grid` method to define the environment layout and override the `step` method if needed to define custom reward and termination conditions.

Creating a custom environment typically involves:
1. Inheriting from `MiniGridEnv` or a subclass
2. Defining a mission space
3. Implementing the `_gen_grid` method to create the environment layout
4. Optionally overriding the `step` method to define custom dynamics

For more details on creating custom environments, see [Creating Custom Environments](#3.4).

Sources: [minigrid/envs/doorkey.py:9-99](), [minigrid/envs/obstructedmaze.py:9-271]()

---

# Page: Simple Grid Environments

# Simple Grid Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minigrid/envs/blockedunlockpickup.py](minigrid/envs/blockedunlockpickup.py)
- [minigrid/envs/distshift.py](minigrid/envs/distshift.py)
- [minigrid/envs/doorkey.py](minigrid/envs/doorkey.py)
- [minigrid/envs/dynamicobstacles.py](minigrid/envs/dynamicobstacles.py)
- [minigrid/envs/empty.py](minigrid/envs/empty.py)
- [minigrid/envs/fetch.py](minigrid/envs/fetch.py)
- [minigrid/envs/gotodoor.py](minigrid/envs/gotodoor.py)
- [minigrid/envs/keycorridor.py](minigrid/envs/keycorridor.py)
- [minigrid/envs/lavagap.py](minigrid/envs/lavagap.py)
- [minigrid/envs/obstructedmaze.py](minigrid/envs/obstructedmaze.py)
- [minigrid/envs/unlock.py](minigrid/envs/unlock.py)

</details>



This page documents the fundamental grid-based environments in Minigrid that provide building blocks for reinforcement learning experimentation. These environments are characterized by their single-room design with specific navigation and interaction challenges. For information about environments with multiple rooms, see [Multi-Room Environments](#3.2), and for language-guided environments, see [BabyAI Language Environments](#3.3).

## Overview

Simple grid environments in Minigrid are single-room scenarios where an agent must navigate to accomplish a specific goal. These environments inherit from the base `MiniGridEnv` class and implement various challenges through different object placements and interaction mechanics.

```mermaid
graph TD
    subgraph "Simple Grid Environments"
        MiniGridEnv["MiniGridEnv"] --> Empty["EmptyEnv"]
        MiniGridEnv --> DoorKey["DoorKeyEnv"]
        MiniGridEnv --> LavaGap["LavaGapEnv"]
        MiniGridEnv --> DynamicObst["DynamicObstaclesEnv"]
        MiniGridEnv --> GoToDoor["GoToDoorEnv"]
        MiniGridEnv --> Fetch["FetchEnv"]
        MiniGridEnv --> DistShift["DistShiftEnv"]
    end
    
    subgraph "Common Components"
        MiniGridEnv --> Grid
        MiniGridEnv --> Agent
        MiniGridEnv --> WorldObjects
        MiniGridEnv --> MissionSpace
    end
    
    WorldObjects --> Wall
    WorldObjects --> Door
    WorldObjects --> Key
    WorldObjects --> Goal
    WorldObjects --> Ball
    WorldObjects --> Lava
    
    classDef main stroke-width:2px,stroke-dasharray: 5 5;
    class MiniGridEnv,Grid,Agent,WorldObjects main;
```

Sources: [minigrid/envs/empty.py](), [minigrid/envs/doorkey.py](), [minigrid/envs/lavagap.py](), [minigrid/envs/dynamicobstacles.py](), [minigrid/envs/gotodoor.py](), [minigrid/envs/fetch.py](), [minigrid/envs/distshift.py]()

## Environment Structure

All simple grid environments follow a consistent structure, inheriting from `MiniGridEnv` and implementing environment-specific behavior through the `_gen_grid` and `step` methods.

```mermaid
flowchart TD
    subgraph "Environment Creation and Interaction"
        Create["Environment Creation\nenv = gym.make('MiniGrid-Empty-8x8-v0')"] --> Reset["Reset Environment\nobs, info = env.reset()"]
        Reset --> Observe["Agent Observes State"]
        Observe --> Action["Agent Selects Action\naction = policy(obs)"]
        Action --> Step["Environment Step\nobs, reward, terminated, truncated, info = env.step(action)"]
        Step --> |"If not terminated/truncated"| Observe
        Step --> |"If terminated/truncated"| Reset
    end
```

Sources: [minigrid/minigrid_env.py](), [minigrid/envs/empty.py](), [minigrid/envs/doorkey.py]()

## Basic Navigation Environments

### Empty Environment

The simplest environment consists of an empty room with a goal. The agent must navigate from its starting position to the goal.

```
MiniGrid-Empty-5x5-v0
MiniGrid-Empty-6x6-v0
MiniGrid-Empty-8x8-v0
MiniGrid-Empty-16x16-v0
MiniGrid-Empty-Random-5x5-v0
MiniGrid-Empty-Random-6x6-v0
```

In fixed start variants, the agent starts at the top-left corner and the goal is at the bottom-right. In random variants, the agent starts at a random position.

**Implementation Details:**
- Creates an empty grid with surrounding walls
- Places a goal in the bottom-right corner
- Places the agent either at a fixed start position or randomly
- Success condition: Agent reaches the goal
- Reward: '1 - 0.9 * (step_count / max_steps)' for success, '0' for failure

Sources: [minigrid/envs/empty.py:9-115]()

### Dynamic Obstacles Environment

This environment features moving obstacles that the agent must avoid while reaching the goal.

```
MiniGrid-Dynamic-Obstacles-5x5-v0
MiniGrid-Dynamic-Obstacles-Random-5x5-v0
MiniGrid-Dynamic-Obstacles-6x6-v0
MiniGrid-Dynamic-Obstacles-Random-6x6-v0
MiniGrid-Dynamic-Obstacles-8x8-v0
MiniGrid-Dynamic-Obstacles-16x16-v0
```

**Implementation Details:**
- Places a goal in the bottom-right corner
- Adds randomly moving balls as obstacles
- Obstacles move to random adjacent positions on each step
- Collision with obstacles causes termination with negative reward
- Success condition: Agent reaches the goal without collisions
- Reward: '1 - 0.9 * (step_count / max_steps)' for success, '-1' for collision, '0' otherwise

Sources: [minigrid/envs/dynamicobstacles.py:13-167]()

## Object Interaction Environments

### DoorKey Environment

The agent must pick up a key to unlock a door before reaching the goal.

```
MiniGrid-DoorKey-5x5-v0
MiniGrid-DoorKey-6x6-v0
MiniGrid-DoorKey-8x8-v0
MiniGrid-DoorKey-16x16-v0
```

**Implementation Details:**
- Splits the room with a vertical wall containing a locked door
- Places a key on the same side as the agent
- Places the goal on the opposite side of the door
- Success condition: Agent reaches the goal after unlocking the door
- Requires the agent to: pick up the key, unlock the door, navigate to the goal

Sources: [minigrid/envs/doorkey.py:9-100]()

### LavaGap Environment

The agent must navigate through a narrow gap in a strip of deadly lava.

```
MiniGrid-LavaGapS5-v0
MiniGrid-LavaGapS6-v0
MiniGrid-LavaGapS7-v0
```

**Implementation Details:**
- Creates a room with the agent in one corner and the goal in the opposite corner
- Places a vertical strip of lava cells in the middle
- Creates a single gap at a random position in the lava strip
- Success condition: Agent reaches the goal without touching lava
- Touching lava terminates the episode with zero reward
- Useful for studying safe exploration strategies

Sources: [minigrid/envs/lavagap.py:11-136]()

### DistShift Environment

This environment tests generalization with two similar variants. The agent must navigate from one corner to the goal while avoiding lava.

```
MiniGrid-DistShift1-v0
MiniGrid-DistShift2-v0
```

**Implementation Details:**
- Places the agent in the top-left corner and the goal in the top-right
- Places two rows of lava with gaps the agent must navigate through
- The two variants differ slightly in the placement of the second lava row
- Success condition: Agent reaches the goal without touching lava
- Based on DeepMind's AI safety gridworlds

Sources: [minigrid/envs/distshift.py:9-121]()

## Mission-Oriented Environments

### GoToDoor Environment

The agent receives a mission specifying which colored door to approach.

```
MiniGrid-GoToDoor-5x5-v0
MiniGrid-GoToDoor-6x6-v0
MiniGrid-GoToDoor-8x8-v0
```

**Implementation Details:**
- Creates a room with four doors, one on each wall
- Each door has a different color
- The mission text specifies which door to go to (e.g., "go to the red door")
- Success condition: Agent performs the "done" action in front of the correct door
- Reward: '1 - 0.9 * (step_count / max_steps)' for success, '0' for failure

Sources: [minigrid/envs/gotodoor.py:10-149]()

### Fetch Environment

The agent must pick up a specific object based on a mission description.

```
MiniGrid-Fetch-5x5-N2-v0
MiniGrid-Fetch-6x6-N2-v0
MiniGrid-Fetch-8x8-N3-v0
```

**Implementation Details:**
- Places multiple objects (keys and balls) of different colors in the room
- The mission text specifies which object to fetch (e.g., "fetch a blue ball")
- Multiple mission syntax variations: "get a", "go fetch a", etc.
- Success condition: Agent picks up the correct object
- Picking up the wrong object terminates with zero reward
- N in the environment name indicates the number of objects

Sources: [minigrid/envs/fetch.py:10-175]()

## Environment Components and Object Interactions

```mermaid
graph LR
    subgraph "Common Environment Elements"
        Grid["Grid System\n(size x size)"] -->|"contains"| Objects["World Objects"]
        Grid -->|"contains"| Agent["Agent\n(pos, dir)"]
        Agent -->|"performs"| Actions["Actions\n(left, right, forward, pickup, toggle, done)"]
        Actions -->|"modifies"| Grid
    end
    
    subgraph "World Objects"
        Objects --> Wall["Wall"]
        Objects --> Goal["Goal"]
        Objects --> Key["Key"]
        Objects --> Door["Door\n(colored, locked/unlocked)"]
        Objects --> Ball["Ball/Obstacle"]
        Objects --> Lava["Lava"]
    end
    
    Agent -->|"picks up"| Key
    Key -->|"unlocks"| Door
    Agent -->|"moves to"| Goal
    Agent -->|"avoids"| Lava
    Agent -->|"avoids"| Ball
    Agent -->|"passes through"| Door
```

Sources: [minigrid/core/grid.py](), [minigrid/core/world_object.py](), [minigrid/minigrid_env.py]()

## Common Implementation Patterns

All simple grid environments follow a similar implementation pattern:

1. **Environment Initialization**: Set up parameters like size, max_steps, etc.
2. **Grid Generation**: Implement `_gen_grid` to create the environment layout
3. **Mission Definition**: Define the task through the mission string
4. **Step Function Override**: Optionally customize the `step` function to handle environment-specific logic
5. **Termination Conditions**: Define when the episode ends (success, failure, timeout)

```python
# Typical Initialization
def __init__(self, size=8, max_steps=None, **kwargs):
    if max_steps is None:
        max_steps = 4 * size**2
    mission_space = MissionSpace(mission_func=self._gen_mission)
    super().__init__(
        mission_space=mission_space,
        grid_size=size,
        max_steps=max_steps,
        **kwargs
    )

# Grid Generation
def _gen_grid(self, width, height):
    # Create an empty grid
    self.grid = Grid(width, height)
    
    # Generate the surrounding walls
    self.grid.wall_rect(0, 0, width, height)
    
    # Place objects and agent
    self.put_obj(Goal(), width - 2, height - 2)
    self.place_agent()
```

Sources: [minigrid/envs/empty.py:68-114](), [minigrid/envs/doorkey.py:62-100](), [minigrid/envs/lavagap.py:68-135]()

## Environment State and Observations

The observation from simple grid environments follows a consistent format:

| Component | Description |
|-----------|-------------|
| `image` | Partial grid view in agent's field of vision (array of shape (view_size, view_size, 3)) |
| `direction` | Agent's orientation (0: right, 1: down, 2: left, 3: up) |
| `mission` | Text string describing the task |

Each cell in the `image` is encoded as a 3-tuple of integers:
1. Object type index
2. Color index
3. State (relevant for doors: 0=open, 1=closed, 2=locked)

Source: [minigrid/minigrid_env.py]()

## Summary

Simple grid environments in Minigrid provide a range of tasks with increasing complexity while maintaining a simple single-room structure. They serve as building blocks for more complex environments and allow researchers to isolate specific challenges in reinforcement learning such as:

- Basic navigation (Empty)
- Dynamic obstacle avoidance (DynamicObstacles)
- Sequential decision making (DoorKey)
- Safe exploration (LavaGap)
- Generalization (DistShift)
- Language-guided navigation (GoToDoor, Fetch)

These environments balance simplicity with interesting challenges, making them ideal for algorithm development, benchmarking, and educational purposes.

---

# Page: Multi-Room Environments

# Multi-Room Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minigrid/envs/babyai/core/verifier.py](minigrid/envs/babyai/core/verifier.py)
- [minigrid/envs/crossing.py](minigrid/envs/crossing.py)
- [minigrid/envs/fourrooms.py](minigrid/envs/fourrooms.py)
- [minigrid/envs/lockedroom.py](minigrid/envs/lockedroom.py)
- [minigrid/envs/memory.py](minigrid/envs/memory.py)
- [minigrid/envs/multiroom.py](minigrid/envs/multiroom.py)
- [minigrid/envs/putnear.py](minigrid/envs/putnear.py)
- [minigrid/envs/redbluedoors.py](minigrid/envs/redbluedoors.py)

</details>



## Introduction

Multi-Room Environments in Minigrid are grid-world environments that feature multiple connected rooms which an agent must navigate through to reach a goal. These environments provide challenges in spatial navigation, exploration, and sequential decision-making. They are particularly useful for developing and testing reinforcement learning algorithms that need to handle complex spatial layouts and long-term planning.

For simple grid environments with a single room, see [Simple Grid Environments](#3.1).

Sources: [minigrid/envs/multiroom.py:18-77](), [minigrid/envs/fourrooms.py:9-57]()

## Overview of Multi-Room Environment Types

Minigrid provides several types of multi-room environments, each with different layouts and complexity levels:

```mermaid
flowchart TD
    subgraph "Multi-Room Environment Types"
        MiniGridEnv["MiniGridEnv"] --> MultiRoomEnv["MultiRoomEnv"]
        MiniGridEnv --> FourRoomsEnv["FourRoomsEnv"]
        
        MultiRoomEnv --> N2S4["MultiRoom-N2-S4-v0\n(Two small rooms)"]
        MultiRoomEnv --> N4S5["MultiRoom-N4-S5-v0\n(Four medium rooms)"]
        MultiRoomEnv --> N6["MultiRoom-N6-v0\n(Six rooms)"]
        
        FourRoomsEnv --> FR["FourRooms-v0\n(Classic 4-room layout)"]
    end
```

Sources: [minigrid/envs/multiroom.py:18-77](), [minigrid/envs/fourrooms.py:9-57]()

## MultiRoomEnv

The `MultiRoomEnv` creates environments with a series of connected rooms with doors that must be opened in sequence to reach the goal. The final room contains the green goal square that the agent must reach.

### Class Structure

```mermaid
classDiagram
    MiniGridEnv <|-- MultiRoomEnv
    MultiRoomEnv o-- MultiRoom
    
    class MiniGridEnv {
        +Grid grid
        +place_agent()
        +place_obj()
        +reset()
        +step(action)
    }
    
    class MultiRoom {
        +tuple top
        +tuple size
        +tuple entryDoorPos
        +tuple exitDoorPos
    }
    
    class MultiRoomEnv {
        +int minNumRooms
        +int maxNumRooms
        +int maxRoomSize
        +List~MultiRoom~ rooms
        +_placeRoom()
        +_gen_grid(width, height)
    }
```

Sources: [minigrid/envs/multiroom.py:10-16](), [minigrid/envs/multiroom.py:18-110]()

### Implementation Details

The `MultiRoomEnv` consists of:

1. `MultiRoom` class: A data structure that stores information about each room
   - `top`: (x, y) coordinates of the top-left corner
   - `size`: Width and height of the room
   - `entryDoorPos`: Position of the door through which an agent enters
   - `exitDoorPos`: Position of the door leading to the next room

2. `MultiRoomEnv` class: The environment class that:
   - Generates a random number of rooms between `minNumRooms` and `maxNumRooms`
   - Places rooms using a recursive algorithm
   - Connects rooms with doors of different colors
   - Places the agent in the first room
   - Places the goal in the last room

Sources: [minigrid/envs/multiroom.py:10-16](), [minigrid/envs/multiroom.py:78-110]()

### Room Generation Process

```mermaid
graph TD
    A["Initialize Environment"] --> B["Choose Random Number of Rooms"]
    B --> C["Create Empty Grid"]
    C --> D["Recursively Place Rooms"]
    D --> E["Place Walls and Doors"]
    E --> F["Place Agent in First Room"]
    F --> G["Place Goal in Last Room"]
    
    subgraph "_placeRoom Method"
        H["Choose Room Size"] --> I["Determine Room Position"]
        I --> J["Check for Valid Placement"]
        J --> K["Add Room to List"]
        K --> L["Select Exit Door Wall"]
        L --> M["Place Exit Door"]
        M --> N["Recursively Place Next Room"]
    end
```

The core of the room generation algorithm is the `_placeRoom` method which:
1. Randomly selects room size within constraints
2. Calculates room position based on entry door
3. Validates placement (no overlap with other rooms, within grid bounds)
4. Adds valid rooms to the room list
5. Recursively places the next room

Sources: [minigrid/envs/multiroom.py:116-142](), [minigrid/envs/multiroom.py:190-283]()

### Door Placement and Coloring

Doors in `MultiRoomEnv` have different colors to make the environment visually distinct:

```python
# Pick a door color different from the previous one
doorColors = set(COLOR_NAMES)
if prevDoorColor:
    doorColors.remove(prevDoorColor)
doorColor = self._rand_elem(sorted(doorColors))
```

This ensures that consecutive doors have different colors, adding to the environment's complexity and distinctiveness.

Sources: [minigrid/envs/multiroom.py:165-177]()

## FourRoomsEnv

The `FourRoomsEnv` implements the classic four-room gridworld layout commonly used in reinforcement learning research. It consists of four equal-sized rooms connected by hallway-like openings.

### Layout and Implementation

```mermaid
graph TD
    subgraph "FourRoomsEnv Layout"
        A["Room 1"] --"Opening"--- B["Room 2"]
        C["Room 3"] --"Opening"--- D["Room 4"]
        A --"Opening"--- C
        B --"Opening"--- D
        
        Agent["Agent (random position)"] -.-> A
        Agent -.-> B
        Agent -.-> C
        Agent -.-> D
        
        Goal["Goal (random position)"] -.-> A
        Goal -.-> B
        Goal -.-> C
        Goal -.-> D
    end
```

Key characteristics:
- Fixed layout with four rooms in a 2x2 arrangement
- One opening in each dividing wall connecting adjacent rooms
- Random agent starting position in any room
- Random goal position in any room

Sources: [minigrid/envs/fourrooms.py:78-126]()

## Registered Configurations

The following pre-configured multi-room environments are available:

| Environment ID | Description | Parameters |
|----------------|-------------|------------|
| `MiniGrid-MultiRoom-N2-S4-v0` | Two small rooms | `minNumRooms=2, maxNumRooms=2, maxRoomSize=4` |
| `MiniGrid-MultiRoom-N4-S5-v0` | Four medium rooms | `minNumRooms=4, maxNumRooms=4, maxRoomSize=5` |
| `MiniGrid-MultiRoom-N6-v0` | Six rooms with default size | `minNumRooms=6, maxNumRooms=6, maxRoomSize=10` |
| `MiniGrid-FourRooms-v0` | Classic four-room layout | Fixed layout with 4 rooms |

Sources: [minigrid/envs/multiroom.py:65-67](), [minigrid/envs/fourrooms.py:55]()

## Action Space

| Num | Name | Action | Used in MultiRoomEnv | Used in FourRoomsEnv |
|-----|------|--------|----------------------|----------------------|
| 0 | left | Turn left | Yes | Yes |
| 1 | right | Turn right | Yes | Yes |
| 2 | forward | Move forward | Yes | Yes |
| 3 | pickup | Pick up an object | No | No |
| 4 | drop | Drop an object | No | No |
| 5 | toggle | Open doors | Yes (critical) | No |
| 6 | done | Signal completion | No | No |

The `toggle` action is especially important in `MultiRoomEnv` as it is required to open doors between rooms.

Sources: [minigrid/envs/multiroom.py:34-42](), [minigrid/envs/fourrooms.py:24-32]()

## Observation Encoding

Both environments use the standard Minigrid observation encoding:
- Each tile is encoded as a 3-dimensional tuple: `(OBJECT_IDX, COLOR_IDX, STATE)`
- For doors, `STATE` indicates door status: 0=open, 1=closed, 2=locked

A partial view of the environment is provided to the agent by default, creating a partially observable problem.

Sources: [minigrid/envs/multiroom.py:44-50](), [minigrid/envs/fourrooms.py:34-40]()

## Rewards and Termination

Both environment types have similar reward structures:
- Success: `1 - 0.9 * (step_count / max_steps)` for reaching the goal
- Failure: `0` if the episode ends without reaching the goal

Termination occurs when:
1. The agent reaches the goal
2. The maximum number of steps is exceeded

Sources: [minigrid/envs/multiroom.py:52-61](), [minigrid/envs/fourrooms.py:42-51]()

## Usage Examples

To use a multi-room environment:

```python
import gymnasium as gym
import minigrid

# Create a multi-room environment with 4 rooms
env = gym.make('MiniGrid-MultiRoom-N4-S5-v0')

# Reset the environment
obs, info = env.reset()

# Example loop
terminated = truncated = False
while not (terminated or truncated):
    # Choose an action (here randomly)
    action = env.action_space.sample()
    
    # Execute action
    obs, reward, terminated, truncated, info = env.step(action)
    
    # Render if desired (requires window)
    env.render()
```

## Curriculum Learning Potential

Multi-room environments are well-suited for curriculum learning, where agents are trained on progressively harder tasks:

```mermaid
graph LR
    subgraph "Curriculum Learning Path"
        A["MiniGrid-MultiRoom-N2-S4-v0\n(2 rooms)"] --> B["MiniGrid-MultiRoom-N4-S5-v0\n(4 rooms)"] --> C["MiniGrid-MultiRoom-N6-v0\n(6 rooms)"] --> D["Custom MultiRoomEnv\n(More rooms/larger)"]
    end
```

By gradually increasing complexity (number of rooms), agents can learn to navigate complex environments more effectively than starting with the most difficult configuration.

Sources: [minigrid/envs/multiroom.py:20-27]()

---

# Page: BabyAI Language Environments

# BabyAI Language Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minigrid/envs/babyai/core/verifier.py](minigrid/envs/babyai/core/verifier.py)
- [minigrid/envs/babyai/goto.py](minigrid/envs/babyai/goto.py)
- [minigrid/envs/babyai/open.py](minigrid/envs/babyai/open.py)
- [minigrid/envs/babyai/other.py](minigrid/envs/babyai/other.py)
- [minigrid/envs/babyai/pickup.py](minigrid/envs/babyai/pickup.py)
- [minigrid/envs/babyai/putnext.py](minigrid/envs/babyai/putnext.py)
- [minigrid/envs/babyai/synth.py](minigrid/envs/babyai/synth.py)
- [minigrid/envs/babyai/unlock.py](minigrid/envs/babyai/unlock.py)
- [minigrid/envs/crossing.py](minigrid/envs/crossing.py)

</details>



This document describes the BabyAI Language Environments in Minigrid, a set of reinforcement learning environments where agents must follow natural language instructions to complete tasks. These environments extend the standard Minigrid framework to support language-grounded learning, instruction following, and embodied language understanding.

For information about the general Minigrid architecture, see [System Architecture](#2). For information about creating custom environments, see [Creating Custom Environments](#3.4).

## Architecture Overview

The BabyAI Language Environments implement a language-grounded reinforcement learning system where natural language instructions are connected to actions in grid-world environments:

```mermaid
graph TD
    A["Natural Language Instruction"] --> B["Instruction Object"]
    B --> C["RoomGridLevel Environment"]
    
    D["Agent"] --> E["Actions"]
    E --> C
    
    C --> F["Verifier"]
    F --> G["Success/Failure/Continue"]
    
    H["Object Description<br>(ObjDesc)"] --> B
    H --> F
    
    I["Mission Space"] --> C
```

This architecture bridges the natural language space and the environment state space, allowing for:
- **Natural language instructions** that specify tasks for the agent
- **Verification systems** that check whether instructions have been followed
- **Progressive complexity** from simple to complex language-based tasks

Sources: [minigrid/envs/babyai/core/verifier.py]()

## Instruction System

BabyAI environments use a hierarchical instruction system to represent and verify language commands:

```mermaid
graph TD
    A["Instr"] --> B["ActionInstr"]
    A --> C["SeqInstr"]
    
    B --> D["GoToInstr"]
    B --> E["PickupInstr"]
    B --> F["PutNextInstr"]
    B --> G["OpenInstr"]
    
    C --> H["BeforeInstr"]
    C --> I["AfterInstr"]
    C --> J["AndInstr"]
```

### Instruction Classes

All instructions inherit from the base `Instr` class and implement two key methods:
- `surface(env)`: Generates the natural language representation of the instruction
- `verify(action)`: Checks if the instruction has been completed, failed, or is still in progress

#### Basic Instructions

The basic instruction types are:

| Instruction | Description | Example |
|-------------|-------------|---------|
| `GoToInstr` | Go to an object | "go to the red ball" |
| `PickupInstr` | Pick up an object | "pick up the green key" |
| `PutNextInstr` | Put an object next to another | "put the ball next to the box" |
| `OpenInstr` | Open a door | "open the blue door" |

#### Compound Instructions

Compound instructions combine multiple basic instructions:

| Instruction | Description | Example |
|-------------|-------------|---------|
| `BeforeInstr` | Do A, then B | "go to the door, then pick up the ball" |
| `AfterInstr` | Do A after B | "pick up the key after you open the door" |
| `AndInstr` | Do both A and B in any order | "open the door and pick up the ball" |

Sources: [minigrid/envs/babyai/core/verifier.py:174-567]()

## Object Description System

Objects in BabyAI are described using the `ObjDesc` class which binds language references to environment objects:

```python
class ObjDesc:
    def __init__(self, type, color=None, loc=None):
        self.color = color  # "red", "green", "blue", etc.
        self.type = type    # "ball", "box", "key", "door"
        self.loc = loc      # "left", "right", "front", "behind"
        
        # Set of objects possibly matching the description
        self.obj_set = []
        
        # Set of initial object positions
        self.obj_poss = []
```

The `ObjDesc` class fulfills three critical functions:
1. Generation of natural language descriptions
2. Matching descriptions to objects in the environment
3. Tracking objects during instruction verification

Sources: [minigrid/envs/babyai/core/verifier.py:50-171]()

## Environment Categories

BabyAI includes several categories of environments, each focused on different language instruction types:

```mermaid
graph TD
    A["RoomGridLevel"] --> B["GoTo Environments"]
    A --> C["Pickup Environments"]
    A --> D["PutNext Environments"]
    A --> E["Unlock Environments"]
    A --> F["Open Environments"]
    A --> G["Synthetic Environments"]
```

### GoTo Environments

GoTo environments require the agent to navigate to a specific object:

| Environment | Description | File |
|-------------|-------------|------|
| `GoToRedBall` | Go to a red ball | goto.py |
| `GoToRedBallGrey` | Go to a red ball with grey distractors | goto.py |
| `GoToObj` | Go to an object in a single room | goto.py |
| `GoToLocal` | Go to an object in the current room with distractors | goto.py |
| `GoTo` | Go to an object across multiple rooms | goto.py |
| `GoToImpUnlock` | Go to an object that requires unlocking doors | goto.py |
| `GoToSeq` | Sequential go-to instructions | goto.py |

Sources: [minigrid/envs/babyai/goto.py:13-745]()

### Pickup Environments

Pickup environments require the agent to pick up a specific object:

| Environment | Description | File |
|-------------|-------------|------|
| `Pickup` | Pick up an object across rooms | pickup.py |
| `UnblockPickup` | Pick up an object with obstacles in the way | pickup.py |
| `PickupLoc` | Pick up an object described by its location | pickup.py |
| `PickupDist` | Pick up an object with distractors | pickup.py |
| `PickupAbove` | Pick up an object in the room above | pickup.py |

Sources: [minigrid/envs/babyai/pickup.py:13-362]()

### PutNext Environments

PutNext environments require the agent to place one object next to another:

| Environment | Description | File |
|-------------|-------------|------|
| `PutNextLocal` | Put an object next to another in a single room | putnext.py |
| `PutNext` | Put an object next to another across rooms | putnext.py |

Sources: [minigrid/envs/babyai/putnext.py:12-202]()

### Unlock Environments

Unlock environments involve unlocking doors with keys:

| Environment | Description | File |
|-------------|-------------|------|
| `Unlock` | Unlock a door using a key | unlock.py |
| `UnlockLocal` | Unlock a door in the current room | unlock.py |
| `KeyInBox` | Unlock a door with a key hidden in a box | unlock.py |
| `UnlockPickup` | Unlock a door, then pick up an object | unlock.py |
| `BlockedUnlockPickup` | Unlock a door blocked by a ball, then pick up an object | unlock.py |
| `UnlockToUnlock` | Unlock a door that requires unlocking another door first | unlock.py |

Sources: [minigrid/envs/babyai/unlock.py:14-473]()

### Open Environments

Open environments focus on opening doors:

| Environment | Description | File |
|-------------|-------------|------|
| `Open` | Open a door in a multi-room setting | open.py |
| `OpenRedDoor` | Open the red door in the current room | open.py |
| `OpenDoor` | Open a door described by color or location | open.py |
| `OpenTwoDoors` | Open two doors in sequence | open.py |
| `OpenDoorsOrder` | Open doors in a specific order | open.py |

Sources: [minigrid/envs/babyai/open.py:19-423]()

### Synthetic Environments

Synthetic environments combine multiple instruction types for greater complexity:

| Environment | Description | File |
|-------------|-------------|------|
| `Synth` | Combines all basic instruction types | synth.py |
| `SynthLoc` | Adds location-based descriptions | synth.py |
| `SynthSeq` | Adds sequential instructions | synth.py |
| `MiniBossLevel` | Complex environment with smaller rooms | synth.py |
| `BossLevel` | The most complex environment with all features | synth.py |

Sources: [minigrid/envs/babyai/synth.py:12-576]()

## Instruction Verification Process

The BabyAI environments use a verification system to determine if instructions have been completed:

```mermaid
sequenceDiagram
    participant Agent
    participant Env as "RoomGridLevel"
    participant Instr as "Instruction"
    participant ObjDesc as "Object Description"
    
    Agent->>Env: step(action)
    Env->>Instr: verify(action)
    
    alt is ActionInstr
        Instr->>Instr: verify_action(action)
        Instr->>ObjDesc: find_matching_objs(env)
        ObjDesc->>Instr: matching objects
        
        alt GoToInstr
            Instr->>Instr: Check if agent next to object
        else PickupInstr
            Instr->>Instr: Check if agent picked up object
        else PutNextInstr
            Instr->>Instr: Check if object placed next to target
        else OpenInstr
            Instr->>Instr: Check if door opened
        end
    else is SeqInstr
        Instr->>Instr: Check component instructions
    end
    
    Instr->>Env: "success"/"failure"/"continue"
    Env->>Agent: observation, reward, terminated, truncated, info
```

Each instruction class implements verification logic that checks if the instruction has been:
- **Completed successfully** (`"success"`)
- **Failed** (`"failure"`) - only in strict mode or with done actions
- **Still in progress** (`"continue"`)

Sources: [minigrid/envs/babyai/core/verifier.py:198-252]()

## Mission Space and Action Space

### Mission Space

The mission space in BabyAI environments consists of natural language instructions:

| Instruction Type | Format | Example |
|------------------|--------|---------|
| GoTo | "go to the {color} {type}" | "go to the red ball" |
| Pickup | "pick up a/the {color} {type}" | "pick up the green key" |
| PutNext | "put the {color} {type} next to the {color} {type}" | "put the blue ball next to the yellow box" |
| Open | "open the {color} door" | "open the purple door" |
| Compound | Combined instructions | "pick up the key and open the door" |

### Action Space

BabyAI environments use the standard Minigrid action space with these key actions:

| Action Index | Name | Description |
|--------------|------|-------------|
| 0 | left | Turn left |
| 1 | right | Turn right |
| 2 | forward | Move forward |
| 3 | pickup | Pick up an object |
| 4 | drop | Drop an object (for PutNext instructions) |
| 5 | toggle | Open/close a door |
| 6 | done | Signal completion (optional) |

Sources: [minigrid/envs/babyai/goto.py:28-36](), [minigrid/envs/babyai/pickup.py:31-39](), [minigrid/envs/babyai/putnext.py:31-39](), [minigrid/envs/babyai/unlock.py:32-40](), [minigrid/envs/babyai/open.py:36-44]()

## Usage Examples

To use BabyAI Language Environments:

```python
import gymnasium as gym

# Create a BabyAI environment
env = gym.make('BabyAI-GoToRedBall-v0')
obs, info = env.reset()

# The mission is a natural language instruction
mission = info['mission']  # e.g., "go to the red ball"

# Interact with the environment
action = 2  # Move forward
obs, reward, terminated, truncated, info = env.step(action)

# Check if task is complete
if terminated:
    print(f"Task completed: {reward > 0}")
```

## Internal Implementation

BabyAI environments are implemented as extensions of the `RoomGridLevel` class in the Minigrid hierarchy:

```mermaid
graph TD
    A["MiniGridEnv"] --> B["RoomGrid"]
    B --> C["RoomGridLevel"]
    C --> D["BabyAI Environments"]
    
    D --> D1["GoToRedBall"]
    D --> D2["Unlock"]
    D --> D3["PutNext"]
    D --> D4["Synth"]
```

Key implementation aspects include:

1. **Environment Generation**:
   - Each environment implements `gen_mission()` to create the grid world and instruction
   - Objects, doors, and agent are placed according to the task requirements
   - Constraints ensure the task is solvable

2. **Instruction Creation**:
   - Instructions are instantiated with appropriate object descriptions
   - For example: `self.instrs = GoToInstr(ObjDesc(obj.type, obj.color))`

3. **Verification**:
   - The instruction's `verify()` method is called after each action
   - This determines task completion and rewards

Sources: [minigrid/envs/babyai/goto.py:67-78](), [minigrid/envs/babyai/unlock.py:67-111](), [minigrid/envs/babyai/putnext.py:72-80]()

## Registered Configurations

BabyAI provides many pre-configured environments with different complexity levels:

| Configuration | Description |
|---------------|-------------|
| `BabyAI-GoToRedBall-v0` | Go to a red ball with distractors |
| `BabyAI-GoToLocal-v0` | Go to an object in the current room |
| `BabyAI-Unlock-v0` | Unlock a door with a key |
| `BabyAI-UnlockPickup-v0` | Unlock a door and pick up an object |
| `BabyAI-PutNextLocal-v0` | Put an object next to another in one room |
| `BabyAI-Synth-v0` | Combined instruction types |
| `BabyAI-BossLevel-v0` | Most complex environment with all features |

These configurations vary in difficulty through:
- Room size and number of rooms
- Number of distractors
- Instruction complexity
- Need for sequential actions

Sources: [minigrid/envs/babyai/goto.py:125-126](), [minigrid/envs/babyai/unlock.py:63-64](), [minigrid/envs/babyai/putnext.py:62-64](), [minigrid/envs/babyai/synth.py:76-79]()

---

# Page: Creating Custom Environments

# Creating Custom Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/create_env_tutorial.md](docs/content/create_env_tutorial.md)
- [minigrid/core/mission.py](minigrid/core/mission.py)
- [minigrid/envs/gotoobject.py](minigrid/envs/gotoobject.py)
- [minigrid/envs/playground.py](minigrid/envs/playground.py)
- [minigrid/envs/wfc/graphtransforms.py](minigrid/envs/wfc/graphtransforms.py)
- [minigrid/manual_control.py](minigrid/manual_control.py)
- [minigrid/minigrid_env.py](minigrid/minigrid_env.py)

</details>



This page provides a comprehensive guide on how to create custom environments in Minigrid by extending the base `MiniGridEnv` class. We'll cover the entire process from creating a basic environment structure to implementing complex game mechanics. For information about using existing environments, see [Basic Usage](#4.1), and for information about the different environment types that already exist, see [Environment Types](#3).

## Environment Creation Process Overview

Creating a custom Minigrid environment involves several key steps:

```mermaid
flowchart TD
    A["Extend MiniGridEnv class"] --> B["Define mission space"]
    B --> C["Implement _gen_grid method"]
    C --> D["Place objects and agent"]
    D --> E["Customize step behavior (optional)"]
    E --> F["Register environment (optional)"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [minigrid/minigrid_env.py:24-246](), [docs/content/create_env_tutorial.md:1-40]()

## Base Environment Structure

All Minigrid environments inherit from the `MiniGridEnv` class which provides the core functionality. Here's the basic structure for creating a custom environment:

```mermaid
classDiagram
    class MiniGridEnv {
        +__init__(mission_space, grid_size, etc.)
        +reset(seed, options)
        +step(action)
        +_gen_grid(width, height)*
        +_reward()
        +place_obj(obj, top, size, reject_fn, max_tries)
        +place_agent(top, size, rand_dir, max_tries)
    }
    
    class CustomEnv {
        +__init__(size, custom_params, etc.)
        +_gen_mission()
        +_gen_grid(width, height)
        +step(action) optional
    }
    
    MiniGridEnv <|-- CustomEnv
```

When creating a custom environment, you must implement at minimum:

1. An `__init__` method that sets up your environment parameters
2. A `_gen_grid` method that creates the grid world layout
3. Typically, a mission generation function for the `MissionSpace`

Sources: [minigrid/minigrid_env.py:24-246](), [docs/content/create_env_tutorial.md:12-40]()

## Basic Environment Implementation

Here's a template for implementing a basic custom environment:

First, you need to create a class that inherits from `MiniGridEnv`:

```python
from minigrid.minigrid_env import MiniGridEnv
from minigrid.core.mission import MissionSpace
from minigrid.core.grid import Grid
from minigrid.core.world_object import Goal, Wall

class CustomEnv(MiniGridEnv):
    def __init__(
        self,
        size=8,
        agent_start_pos=(1, 1),
        agent_start_dir=0,
        max_steps=None,
        **kwargs
    ):
        # Store custom parameters
        self.agent_start_pos = agent_start_pos
        self.agent_start_dir = agent_start_dir
        
        # Define the mission space
        mission_space = MissionSpace(mission_func=self._gen_mission)
        
        # Set default max_steps if not provided
        if max_steps is None:
            max_steps = 4 * size**2
            
        # Initialize the parent class
        super().__init__(
            mission_space=mission_space,
            grid_size=size,
            max_steps=max_steps,
            **kwargs
        )
    
    @staticmethod
    def _gen_mission():
        return "custom mission text"
    
    def _gen_grid(self, width, height):
        # This method must be implemented
        # It will be called when the environment is reset
        pass
```

Sources: [docs/content/create_env_tutorial.md:12-53](), [minigrid/minigrid_env.py:34-111]()

## Defining the Mission Space

The mission is a textual description of the environment's objective. The `MissionSpace` class helps define missions, including ones with random elements:

```mermaid
flowchart LR
    A["MissionSpace"] --> B["Static mission"]
    A --> C["Parameterized mission"]
    C --> D["With placeholders"]
    
    B ---| "mission_func=lambda: 'fixed text'" | E["No parameters"]
    D ---| "mission_func=lambda color: f'Get the {color} key'" | F["With parameters"]
    F --- G["ordered_placeholders=[['red', 'green', 'blue']]"]
```

### Static Mission

For a fixed mission text:

```python
@staticmethod
def _gen_mission():
    return "reach the goal"

mission_space = MissionSpace(mission_func=self._gen_mission)
```

### Parameterized Mission

For a mission with random elements:

```python
@staticmethod
def _gen_mission(color, obj_type):
    return f"get the {color} {obj_type}"

mission_space = MissionSpace(
    mission_func=self._gen_mission,
    ordered_placeholders=[COLOR_NAMES, ["key", "ball", "box"]]
)
```

This will generate missions like "get the red key" or "get the blue ball" with random combinations.

Sources: [minigrid/core/mission.py:14-199](), [minigrid/envs/gotoobject.py:72-92]()

## Implementing the `_gen_grid` Method

The `_gen_grid` method is where you define the layout of your environment. This is the most important part of creating a custom environment:

### Basic Grid Generation Steps

1. Create an empty grid
2. Add walls, typically around the border
3. Add objects (doors, keys, etc.)
4. Place the agent
5. Set the mission (optional if using `MissionSpace`)

```python
def _gen_grid(self, width, height):
    # Create an empty grid
    self.grid = Grid(width, height)
    
    # Add walls around the border
    self.grid.wall_rect(0, 0, width, height)
    
    # Place a goal in the bottom-right corner
    self.put_obj(Goal(), width - 2, height - 2)
    
    # Place the agent
    if self.agent_start_pos is not None:
        self.agent_pos = self.agent_start_pos
        self.agent_dir = self.agent_start_dir
    else:
        self.place_agent()
```

Sources: [docs/content/create_env_tutorial.md:56-96](), [minigrid/envs/gotoobject.py:94-142]()

## Adding Objects to the Environment

There are multiple ways to add objects to your environment:

### Using `put_obj`

`put_obj` places an object at a specific position:

```python
# Place a goal at a specific position
self.put_obj(Goal(), width - 2, height - 2)

# Place a key
self.put_obj(Key(COLOR_NAMES[0]), 3, 6)

# Place a door
self.put_obj(Door(COLOR_NAMES[0], is_locked=True), 5, 6)
```

### Using `place_obj`

`place_obj` randomly places an object in an empty cell:

```python
# Place a key at a random position
key = Key(COLOR_NAMES[0])
self.place_obj(key)

# Place a ball in the right half of the grid
ball = Ball(COLOR_NAMES[1])
self.place_obj(ball, top=(width//2, 0), size=(width//2, height))
```

### Creating Structures

You can create walls, rooms and other structures by setting grid cells:

```python
# Create a vertical wall
for i in range(height):
    self.grid.set(5, i, Wall())

# Create a horizontal wall with a door
for i in range(width):
    self.grid.set(i, 5, Wall())
# Add a door in the middle
self.grid.set(width//2, 5, Door(COLOR_NAMES[0]))
```

Sources: [docs/content/create_env_tutorial.md:97-151](), [minigrid/minigrid_env.py:313-381]()

## Placing the Agent

There are two main ways to place the agent:

### Fixed Position

```python
self.agent_pos = self.agent_start_pos
self.agent_dir = self.agent_start_dir
```

### Random Position

```python
# Place the agent at a random position
self.place_agent()

# Place the agent in the left half of the grid
self.place_agent(top=(0, 0), size=(width//2, height))
```

Sources: [docs/content/create_env_tutorial.md:82-92](), [minigrid/minigrid_env.py:383-395]()

## Customizing Environment Behavior

You can customize the behavior of your environment by overriding the `step` method:

```python
def step(self, action):
    obs, reward, terminated, truncated, info = super().step(action)
    
    # Add custom logic
    # Example: Check if agent is next to target
    ax, ay = self.agent_pos
    tx, ty = self.target_pos
    
    # Custom reward or termination condition
    if action == self.actions.done:
        if (ax == tx and abs(ay - ty) == 1) or (ay == ty and abs(ax - tx) == 1):
            reward = self._reward()
        terminated = True
    
    return obs, reward, terminated, truncated, info
```

### Custom Reward Function

You can also customize the reward function by overriding the `_reward` method:

```python
def _reward(self):
    """
    Compute custom reward
    """
    return 1.0 - 0.8 * (self.step_count / self.max_steps)
```

Sources: [minigrid/envs/gotoobject.py:144-160](), [minigrid/minigrid_env.py:240-245]()

## Complete Example: Building a Two-Room Environment

Here's a complete example of a custom environment with two rooms connected by a door that requires a key:

```mermaid
graph TD
    subgraph "TwoRoomEnv Structure"
        A["MiniGridEnv"] --> B["TwoRoomEnv"]
        
        B --> C["__init__()"]
        B --> D["_gen_mission()"]
        B --> E["_gen_grid()"]
        
        E --> F["Create grid"]
        F --> G["Add walls"]
        G --> H["Add door"]
        H --> I["Add key"]
        I --> J["Add goal"]
        J --> K["Place agent"]
    end
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

```python
class TwoRoomEnv(MiniGridEnv):
    def __init__(
        self,
        size=8,
        max_steps=None,
        **kwargs
    ):
        # Define mission space
        mission_space = MissionSpace(mission_func=self._gen_mission)
        
        # Set default max steps
        if max_steps is None:
            max_steps = 4 * size**2
            
        super().__init__(
            mission_space=mission_space,
            grid_size=size,
            max_steps=max_steps,
            **kwargs
        )
    
    @staticmethod
    def _gen_mission():
        return "get the key and unlock the door to reach the goal"
    
    def _gen_grid(self, width, height):
        # Create empty grid
        self.grid = Grid(width, height)
        
        # Add surrounding walls
        self.grid.wall_rect(0, 0, width, height)
        
        # Add dividing wall
        for i in range(height):
            self.grid.set(width // 2, i, Wall())
        
        # Add door in the middle
        door_pos = (width // 2, height // 2)
        self.grid.set(*door_pos, Door('yellow', is_locked=True))
        
        # Add key in the left room
        key_pos = self.place_obj(Key('yellow'), 
                                top=(1, 1), 
                                size=(width // 2 - 1, height - 2))
        
        # Add goal in the right room
        goal_pos = self.place_obj(Goal(), 
                                 top=(width // 2 + 1, 1), 
                                 size=(width // 2 - 2, height - 2))
        
        # Place agent in the left room
        self.place_agent(top=(1, 1), size=(width // 2 - 1, height - 2))
```

Sources: [docs/content/create_env_tutorial.md:159-238](), [minigrid/envs/gotoobject.py:10-160]()

## Advanced Features

### Random Object Placement

For environments with multiple objects that need to be randomly placed:

```python
# Place multiple objects of different types and colors
objs = []
while len(objs) < self.num_objs:
    obj_type = self._rand_elem(["key", "ball", "box"])
    obj_color = self._rand_elem(COLOR_NAMES)
    
    # Avoid duplicates
    if (obj_type, obj_color) in objs:
        continue
    
    if obj_type == "key":
        obj = Key(obj_color)
    elif obj_type == "ball":
        obj = Ball(obj_color)
    elif obj_type == "box":
        obj = Box(obj_color)
    
    pos = self.place_obj(obj)
    objs.append((obj_type, obj_color))
```

Sources: [minigrid/envs/gotoobject.py:103-131](), [minigrid/envs/playground.py:70-87]()

### Creating Multiple Rooms

For environments with multiple rooms, consider using the structure from `PlaygroundEnv`:

```python
# Create rooms in a grid pattern
roomW = width // 3
roomH = height // 3

# For each row of rooms
for j in range(0, 3):
    # For each column
    for i in range(0, 3):
        xL = i * roomW
        yT = j * roomH
        xR = xL + roomW
        yB = yT + roomH

        # Add vertical walls and doors
        if i + 1 < 3:
            self.grid.vert_wall(xR, yT, roomH)
            door_pos = (xR, self._rand_int(yT + 1, yB - 1))
            self.grid.set(*door_pos, Door(self._rand_color()))

        # Add horizontal walls and doors
        if j + 1 < 3:
            self.grid.horz_wall(xL, yB, roomW)
            door_pos = (self._rand_int(xL + 1, xR - 1), yB)
            self.grid.set(*door_pos, Door(self._rand_color()))
```

Sources: [minigrid/envs/playground.py:31-65]()

## Best Practices

1. **Parameterize your environment**: Make size, complexity, and other features configurable through constructor parameters.

2. **Randomization**: Use the provided random methods (`_rand_int`, `_rand_float`, `_rand_elem`) to ensure proper seed-based randomization.

3. **Error handling**: Add validation for parameters and ensure objects are placed correctly.

4. **Documentation**: Include docstrings that describe the environment, mission space, action space, observation encoding, rewards, and termination conditions.

5. **Testing**: Test your environment manually using `ManualControl`:

```python
# For testing your environment
from minigrid.manual_control import ManualControl

env = CustomEnv(render_mode="human")
manual_control = ManualControl(env, seed=42)
manual_control.start()
```

Sources: [minigrid/manual_control.py:14-80](), [docs/content/create_env_tutorial.md:228-237]()

## Environment Registration

To use your environment with the standard Gymnasium interface, you'll need to register it. This is typically done in an `__init__.py` file:

```python
from gymnasium.envs.registration import register

register(
    id="MiniGrid-CustomEnv-v0",
    entry_point="your_module.custom_env:CustomEnv",
    kwargs={
        "size": 8,
    }
)
```

You can then create your environment using:

```python
import gymnasium as gym

env = gym.make("MiniGrid-CustomEnv-v0")
```

## Summary

Creating custom environments in Minigrid involves:

1. Extending the `MiniGridEnv` class
2. Defining a mission space
3. Implementing the `_gen_grid` method to create the environment structure
4. Placing objects and the agent
5. Optionally customizing behavior through the `step` method
6. Registering the environment (if needed)

Minigrid provides a flexible framework for creating a wide variety of grid-world environments, from simple navigation tasks to complex multi-room puzzles with various objects and interactions.

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [docs/content/basic_usage.md](docs/content/basic_usage.md)
- [docs/content/training.md](docs/content/training.md)

</details>



This guide provides comprehensive instructions on how to effectively use the Minigrid environments for reinforcement learning. It covers environment creation, interaction patterns, training agents, and manual control methods. For information about environment types and specifics, see [Environment Types](#3), and for creating custom environments, see [Creating Custom Environments](#3.4).

## Installation

Minigrid can be installed via pip:

```bash
python3 -m pip install minigrid
```

For development or contribution purposes, you can install from source:

```bash
git clone https://github.com/Farama-Foundation/Minigrid.git
cd Minigrid
python3 -m pip install -e .
```

Sources: [README.md:20-24](), [docs/content/basic_usage.md:22-36]()

## Basic Environment Interaction

Minigrid environments follow the Gymnasium API standard, making them easy to use with existing reinforcement learning frameworks. Here's the basic workflow for interacting with a Minigrid environment:

```python
import gymnasium as gym
import minigrid

# Create an environment
env = gym.make("MiniGrid-Empty-8x8-v0")

# Reset the environment
obs, info = env.reset()

# Step through the environment
for _ in range(1000):
    # Take a random action
    action = env.action_space.sample()
    obs, reward, terminated, truncated, info = env.step(action)
    
    # Reset if the episode is done
    if terminated or truncated:
        obs, info = env.reset()

# Close the environment
env.close()
```

### Environment Interaction Flow

```mermaid
sequenceDiagram
    participant "Agent" as agent
    participant "Gymnasium API" as gym
    participant "MiniGridEnv" as env
    participant "Grid" as grid

    agent->>gym: gym.make("MiniGrid-Empty-8x8-v0")
    gym->>env: Create environment
    env->>grid: Initialize grid
    gym-->>agent: Environment instance

    agent->>env: reset()
    env->>grid: Reset grid state
    env-->>agent: observation, info

    loop Until terminated or truncated
        agent->>env: step(action)
        env->>grid: Update grid based on action
        env-->>agent: observation, reward, terminated, truncated, info
        
        alt If terminated or truncated
            agent->>env: reset()
            env->>grid: Reset grid state
            env-->>agent: observation, info
        end
    end

    agent->>env: close()
```

Sources: [README.md:12-13]()

### Observation and Action Spaces

Minigrid environments provide partially observable grid-based worlds. By default, observations are dictionaries containing:

- `image`: A 3D tensor representing a partial view of the environment
- `direction`: Agent's orientation (0: right, 1: down, 2: left, 3: up)
- `mission`: Text string describing the goal

```mermaid
graph TD
    subgraph "Observation Space"
        obs["Observation Dictionary"] --> img["image: Partially Observable Grid View (CHW format)"]
        obs --> dir["direction: Agent Orientation (0-3)"]
        obs --> mission["mission: Goal Description"]
    end

    subgraph "Action Space"
        action["Discrete Actions"] --> left["Turn Left"]
        action --> right["Turn Right"]
        action --> forward["Move Forward"]
        action --> pickup["Pick Up Object"]
        action --> drop["Drop Object"]
        action --> toggle["Toggle/Activate"]
        action --> done["Done Action"]
    end
```

Sources: [README.md:29-34]()

## Using Environment Wrappers

Minigrid provides several wrappers to modify the environment's behavior or observation format:

```python
import gymnasium as gym
from minigrid.wrappers import ImgObsWrapper, RGBImgObsWrapper

# Create the base environment
env = gym.make("MiniGrid-Empty-8x8-v0")

# Wrap to get RGB image observations
env = RGBImgObsWrapper(env)  # Returns RGB image observations
env = ImgObsWrapper(env)     # Removes the dictionary wrapper

# Now observations will be image tensors
obs, info = env.reset()
```

Common wrappers include:

| Wrapper | Purpose |
|---------|---------|
| `ImgObsWrapper` | Converts dictionary obs to just the image array |
| `RGBImgObsWrapper` | Converts observation to RGB image |
| `FullyObsWrapper` | Makes the environment fully observable |
| `FlatObsWrapper` | Flattens observations for simpler processing |
| `ViewSizeWrapper` | Changes the agent's view size |
| `ActionBonus` | Adds exploration bonus to rewards |
| `PositionBonus` | Rewards for visiting new locations |

Sources: [training.md:56-57]()

## Training Agents

Minigrid environments can be trained using standard reinforcement learning libraries. Below we demonstrate training with StableBaselines3.

### Using StableBaselines3

Due to the nature of Minigrid's observation space, a custom feature extractor is typically needed when using StableBaselines3:

```python
import gymnasium as gym
import torch.nn as nn
import torch
from stable_baselines3 import PPO
from stable_baselines3.common.torch_layers import BaseFeaturesExtractor
from minigrid.wrappers import ImgObsWrapper

# Custom feature extractor for Minigrid observations
class MinigridFeaturesExtractor(BaseFeaturesExtractor):
    def __init__(self, observation_space: gym.Space, features_dim: int = 512):
        super().__init__(observation_space, features_dim)
        n_input_channels = observation_space.shape[0]
        self.cnn = nn.Sequential(
            nn.Conv2d(n_input_channels, 16, (2, 2)),
            nn.ReLU(),
            nn.Conv2d(16, 32, (2, 2)),
            nn.ReLU(),
            nn.Conv2d(32, 64, (2, 2)),
            nn.ReLU(),
            nn.Flatten(),
        )

        # Compute shape by doing one forward pass
        with torch.no_grad():
            n_flatten = self.cnn(torch.as_tensor(observation_space.sample()[None]).float()).shape[1]

        self.linear = nn.Sequential(nn.Linear(n_flatten, features_dim), nn.ReLU())

    def forward(self, observations: torch.Tensor) -> torch.Tensor:
        return self.linear(self.cnn(observations))

# Setting up the environment
env = gym.make("MiniGrid-Empty-16x16-v0")
env = ImgObsWrapper(env)  # Convert dict observation to image only

# Configure and train the agent
policy_kwargs = dict(
    features_extractor_class=MinigridFeaturesExtractor,
    features_extractor_kwargs=dict(features_dim=128),
)

model = PPO("CnnPolicy", env, policy_kwargs=policy_kwargs, verbose=1)
model.learn(total_timesteps=200000)
```

### Training Process Overview

```mermaid
graph TD
    subgraph "Minigrid Training Process"
        env["MiniGridEnv"] --> obs["Observations"]
        agent["RL Agent"] --> action["Actions"]
        obs --> agent
        action --> env
        
        wrapper["Environment Wrappers"]
        wrapper -.-> env
        
        subgraph "Feature Extraction"
            fext["Custom Feature Extractor"]
            obs --> fext
            fext --> features["Features"]
            features --> policy["Policy Network"]
        end
        
        policy --> action
    end
```

Sources: [docs/content/training.md:9-67](), [README.md:36-37]()

## Manual Control

Minigrid provides a UI application that allows you to manually control the agent using arrow keys. This is useful for testing environments and understanding their dynamics:

```bash
python -m minigrid.manual_control
```

You can specify which environment to run:

```bash
python -m minigrid.manual_control --env-id MiniGrid-Empty-8x8-v0
```

The manual control interface allows you to:
- Move the agent with arrow keys
- Pick up/drop objects and interact with the environment
- Toggle environment rendering options
- Capture screenshots of the current state

```mermaid
graph TD
    subgraph "Manual Control System"
        control["manual_control.py"] --> env["MiniGridEnv"]
        keyboard["Keyboard Input"] --> control
        control --> render["Environment Rendering"]
        
        subgraph "Key Controls"
            left["Left Arrow: Turn Left"]
            right["Right Arrow: Turn Right"]
            up["Up Arrow: Move Forward"]
            pickup["Pickup: Pick Up Object"]
            drop["Drop: Drop Object"]
            toggle["Toggle: Interact"]
        end
        
        left --> control
        right --> control
        up --> control
        pickup --> control
        drop --> control
        toggle --> control
    end
```

Sources: [docs/content/basic_usage.md:8-20]()

## Advanced Usage

### Customizing Environment Parameters

Many Minigrid environments accept parameters to customize difficulty, size, or behavior:

```python
# Create a larger empty environment with a different seed
env = gym.make("MiniGrid-Empty-v0", size=16, agent_start_pos=(1,1), agent_start_dir=0)

# Create a customized DoorKey environment
env = gym.make("MiniGrid-DoorKey-v0", size=8, max_steps=200)
```

### Environment Variants

Minigrid offers multiple variants of each environment with different configurations:

| Environment Family | Available Variants | Description |
|-------------------|-------------------|-------------|
| Empty | v0, 5x5, 6x6, 8x8, 16x16 | Empty grid of various sizes |
| DoorKey | v0, 5x5, 6x6, 8x8, 16x16 | Agent must find a key to unlock a door |
| MultiRoom | v0, N2, N4, N6 | Navigate through multiple connected rooms |
| Fetch | v0, 5x5, 6x6, 8x8 | Retrieve an object from another room |
| FourRooms | v0 | Navigate a classic four-room layout |
| LavaGap | v0, 5x5, 6x6, 8x8 | Cross gaps of lava to reach a goal |

Sources: [README.md:26-34]()

## Integration with RL Libraries

Minigrid environments integrate seamlessly with popular reinforcement learning libraries:

- **StableBaselines3**: As shown in the training section
- **RLlib**: Compatible through the standard Gymnasium interface
- **Cleanrl**: Can be used for single-file implementation training
- **rl-starter-files**: Repository with examples specifically for Minigrid

```python
# RLlib example
import ray
from ray import tune
from ray.rllib.algorithms.ppo import PPOConfig

config = (
    PPOConfig()
    .environment("MiniGrid-Empty-8x8-v0")
    .resources(num_gpus=0)
    .rollouts(num_rollout_workers=4)
    .framework("torch")
)

tune.run(
    "PPO",
    config=config.to_dict(),
    stop={"training_iteration": 200},
)
```

Sources: [README.md:36-37]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [docs/_static/img/minigrid-github.png](docs/_static/img/minigrid-github.png)
- [docs/conf.py](docs/conf.py)
- [docs/content/basic_usage.md](docs/content/basic_usage.md)
- [docs/content/training.md](docs/content/training.md)
- [docs/index.md](docs/index.md)
- [docs/release_notes.md](docs/release_notes.md)

</details>



This page explains how to set up and interact with Minigrid environments using the Gymnasium interface. It covers creating environments, understanding their structure, and implementing the basic interaction loop for reinforcement learning. For training agents with specific frameworks, see [Training Agents](#4.2), and for manually controlling environments for testing, see [Manual Control](#4.3).

## Installation

Minigrid can be installed via pip:

```bash
python3 -m pip install minigrid
```

For development or contributing to Minigrid, install from source:

```bash
git clone https://github.com/Farama-Foundation/Minigrid.git
cd Minigrid
python3 -m pip install -e .
```

Sources: [docs/content/basic_usage.md:22-36]()

## Creating Environments

Minigrid environments can be created using the Gymnasium interface. All environments are registered with the prefix `MiniGrid-` followed by the environment name and version.

```python
import gymnasium as gym
import minigrid

# Create an environment
env = gym.make("MiniGrid-Empty-5x5-v0", render_mode="human")
```

The `render_mode` parameter determines how the environment is visualized:
- `"human"`: Display an interactive window
- `"rgb_array"`: Return RGB values that can be used for custom rendering
- `None` (default): No rendering

Sources: [docs/index.md:25-40]()

## Environment Structure

Minigrid environments consist of a grid where each cell can contain various objects such as walls, doors, keys, goals, or the agent itself.

### Environment Components

```mermaid
graph TD
    subgraph "Minigrid Environment Structure"
        A["MiniGridEnv"] --> B["Grid"]
        A --> C["Agent"]
        A --> D["Mission"]
        A --> E["Observation Space"]
        A --> F["Action Space"]
        
        B --> G["World Objects"]
        G --> G1["Wall"]
        G --> G2["Door"]
        G --> G3["Key"]
        G --> G4["Goal"]
        G --> G5["Lava"]
        G --> G6["Ball/Box"]
        
        E --> E1["Image Array"]
        E --> E2["Agent Direction"]
        E --> E3["Mission String"]
        
        F --> F1["Move Forward"]
        F --> F2["Turn Left"]
        F --> F3["Turn Right"]
        F --> F4["Pick Up"]
        F --> F5["Drop"]
        F --> F6["Toggle"]
        F --> F7["Done"]
    end
```

Sources: [docs/index.md:19-24]()

## Observations and Actions

### Observation Structure

By default, Minigrid environments return observations as dictionaries with the following keys:

```mermaid
graph TD
    subgraph "Observation Dictionary Structure"
        OBS["observation"] --> A["image"]
        OBS --> B["direction"]
        OBS --> C["mission"]
        
        A --> A1["7x7x3 Numpy array\nrepresenting the agent's view"]
        A1 --> A11["Channel 0: Object type (wall, door, etc.)"]
        A1 --> A12["Channel 1: Object color"]
        A1 --> A13["Channel 2: Object state (open, closed, etc.)"]
        
        B --> B1["Integer representing\nthe agent's direction"]
        B1 --> B11["0: Right"]
        B1 --> B12["1: Down"]
        B1 --> B13["2: Left"]
        B1 --> B14["3: Up"]
        
        C --> C1["String describing\nthe environment's mission"]
    end
```

### Action Space

The action space in Minigrid consists of 7 discrete actions:

| Action ID | Description | Effect |
|-----------|-------------|--------|
| 0 | Move Forward | Agent moves one cell forward in the direction it's facing |
| 1 | Turn Left | Agent turns 90° counterclockwise |
| 2 | Turn Right | Agent turns 90° clockwise |
| 3 | Pick Up | Agent picks up an object in front of it |
| 4 | Drop | Agent drops an object it's carrying |
| 5 | Toggle | Agent toggles an object in front of it (e.g., opens/closes a door) |
| 6 | Done | Agent signals completion of the task |

Sources: [docs/index.md:25-40]()

## Basic Interaction Loop

The standard reinforcement learning loop in Minigrid follows the Gymnasium interface pattern:

```mermaid
sequenceDiagram
    participant Agent
    participant Environment
    
    Agent->>Environment: Create environment
    Note over Environment: env = gym.make("MiniGrid-Empty-5x5-v0")
    
    Agent->>Environment: Reset environment
    Note over Environment: observation, info = env.reset(seed=42)
    
    loop Interaction
        Agent->>Agent: Determine action
        Note over Agent: action = policy(observation)
        Agent->>Environment: Take action
        Note over Environment: observation, reward, terminated, truncated, info = env.step(action)
        
        alt Environment terminated or truncated
            Environment->>Agent: Reset environment
            Note over Environment: observation, info = env.reset()
        end
    end
    
    Agent->>Environment: Close environment
    Note over Environment: env.close()
```

### Example Code

Here's a complete example of the basic interaction loop:

```python
import gymnasium as gym
import minigrid

# Create the environment
env = gym.make("MiniGrid-Empty-5x5-v0", render_mode="human")

# Reset the environment
observation, info = env.reset(seed=42)

# Run the interaction loop
for _ in range(1000):
    # Select a random action
    action = env.action_space.sample()
    
    # Take the action in the environment
    observation, reward, terminated, truncated, info = env.step(action)
    
    # If the episode is over, reset the environment
    if terminated or truncated:
        observation, info = env.reset()

# Clean up
env.close()
```

Sources: [docs/index.md:27-40]()

## Using Environment Wrappers

Wrappers allow you to modify the behavior of environments. Minigrid provides several built-in wrappers that can be applied to any environment.

Common wrappers include:

| Wrapper | Description |
|---------|-------------|
| `ImgObsWrapper` | Converts the observation dictionary to only the image array |
| `RGBImgObsWrapper` | Converts the internal compact encoding to an RGB image array |
| `FullyObsWrapper` | Provides the full grid as an observation instead of the agent's view |
| `ViewSizeWrapper` | Changes the size of the agent's view (default is 7x7) |
| `FlatObsWrapper` | Flattens the observation for compatibility with vector-based learning algorithms |

Example of using wrappers:

```python
import gymnasium as gym
from minigrid.wrappers import ImgObsWrapper, RGBImgObsWrapper

# Create the environment
env = gym.make("MiniGrid-Empty-5x5-v0")

# Apply wrappers
env = RGBImgObsWrapper(env)  # Convert to RGB image
env = ImgObsWrapper(env)  # Remove dictionary, only return image

# Now observations will be a 3D array representing RGB pixels
observation, info = env.reset()
```

Sources: [docs/content/training.md:46-67]()

## Environment Categories

Minigrid includes various types of environments for different challenges:

```mermaid
graph TD
    subgraph "Minigrid Environment Categories"
        ROOT["Minigrid Environments"] --> A["Simple Environments"]
        ROOT --> B["Maze Environments"]
        ROOT --> C["Multi-Room Environments"]
        ROOT --> D["BabyAI Language Environments"]
        
        A --> A1["Empty-NxM"]
        A --> A2["DynamicObstacles"]
        A --> A3["GoToDoor"]
        
        B --> B1["DoorKey"]
        B --> B2["KeyCorridor"]
        B --> B3["LavaGap"]
        B --> B4["Crossing"]
        B --> B5["Fetch"]
        
        C --> C1["FourRooms"]
        C --> C2["MultiRoom"]
        C --> C3["ObstructedMaze"]
        
        D --> D1["GoTo"]
        D --> D2["PutNext"]
        D --> D3["Unlock"]
        D --> D4["Pickup"]
    end
```

To create a specific environment, use its ID with the `gym.make()` function:

```python
# Simple empty environment
env_empty = gym.make("MiniGrid-Empty-8x8-v0")

# Environment with doors and keys
env_doorkey = gym.make("MiniGrid-DoorKey-5x5-v0")

# Four-room environment
env_fourrooms = gym.make("MiniGrid-FourRooms-v0")

# BabyAI language environment
env_goto = gym.make("BabyAI-GoToObj-v0")
```

For a complete list of available environments, see the [Environment Types](#3) section.

Sources: [docs/index.md:21-23]()

## Integrating with Other Libraries

Minigrid environments can be easily integrated with reinforcement learning libraries like Stable Baselines3. To learn more about training agents using these libraries, refer to the [Training Agents](#4.2) documentation.

For manual control and visualization of environments, see the [Manual Control](#4.3) documentation, which explains how to use the built-in interface for human interaction with Minigrid environments.

Sources: [docs/content/training.md:9-67](), [docs/content/basic_usage.md:10-20]()

---

# Page: Training Agents

# Training Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [docs/content/basic_usage.md](docs/content/basic_usage.md)
- [docs/content/training.md](docs/content/training.md)
- [tests/test_scripts.py](tests/test_scripts.py)

</details>



This document provides a practical guide for training reinforcement learning (RL) agents in Minigrid environments. It covers environment setup for training, integration with popular RL libraries, creating custom neural network architectures, and examples of training policies using different algorithms.

For information about basic setup and interaction with Minigrid environments, see [Basic Usage](#4.1). For manual control of agents, see [Manual Control](#4.3).

## Setting Up Environments for Training

Before training agents, you need to properly set up Minigrid environments to be compatible with reinforcement learning frameworks. Minigrid environments are built on the Gymnasium framework, making them compatible with most modern RL libraries.

### Environment Integration Workflow

```mermaid
graph TD
    A["MiniGridEnv"] --> B["Observation Wrappers"]
    B --> B1["ImgObsWrapper"]
    B --> B2["RGBImgObsWrapper"]
    B --> B3["FlatObsWrapper"]
    A --> C["Action Space"]
    A --> D["Reward Signal"]
    B1 --> E["RL Algorithm"]
    B2 --> E
    B3 --> E
    C --> E
    D --> E
    E --> F["Trained Policy"]
```

Sources: [docs/content/training.md:56-63]()

By default, Minigrid environments return observations as dictionaries containing:
- `image`: A symbolic representation of the grid
- `direction`: The agent's orientation
- `mission`: The text description of the current task

For many RL algorithms, especially those expecting direct image inputs, you'll need to use wrappers to transform these observations.

### Common Wrappers for Training

| Wrapper | Purpose | Effect on Observation Space |
|---------|---------|--------------------------|
| `ImgObsWrapper` | Simplifies observation to just the image | Changes dict to 3D array |
| `RGBImgObsWrapper` | Renders the environment as RGB pixels | Converts symbolic to RGB representation |
| `FlatObsWrapper` | Flattens the observation into a 1D vector | Changes dict to 1D array |
| `FullyObsWrapper` | Provides full observability of the grid | Expands the agent's view to the whole grid |

Example of setting up an environment with an observation wrapper:

```python
import gymnasium as gym
import minigrid
from minigrid.wrappers import ImgObsWrapper

# Create the environment
env = gym.make("MiniGrid-Empty-16x16-v0", render_mode="rgb_array")
# Wrap to convert dict observations to image arrays
env = ImgObsWrapper(env)
```

Sources: [docs/content/training.md:56-57]()

## Integrating with StableBaselines3

Minigrid environments can be integrated with various RL libraries due to their compatibility with the Gymnasium API. The primary example provided in the documentation focuses on integration with StableBaselines3, a popular RL library.

### Custom Feature Extractor Architecture

The observation space in Minigrid requires custom neural network architectures to effectively extract features. StableBaselines3's default CNN architecture does not directly support the Minigrid observation space, so a custom feature extractor is needed.

```mermaid
graph TD
    subgraph "MinigridFeaturesExtractor Class"
        A["Input: observation_space.sample()"] --> B["self.cnn Sequential"]
        B --> B1["nn.Conv2d(n_input_channels, 16, (2,2))"]
        B1 --> B2["nn.ReLU()"]
        B2 --> B3["nn.Conv2d(16, 32, (2,2))"]
        B3 --> B4["nn.ReLU()"]
        B4 --> B5["nn.Conv2d(32, 64, (2,2))"]
        B5 --> B6["nn.ReLU()"]
        B6 --> B7["nn.Flatten()"]
        B7 --> C["self.linear Sequential"]
        C --> C1["nn.Linear(n_flatten, features_dim)"]
        C1 --> C2["nn.ReLU()"]
        C2 --> D["Output: forward(observations)"]
    end
```

The feature extractor shown above is designed for image observations and consists of:
1. Three convolutional layers with ReLU activations
2. A flatten layer to convert the 3D tensor to a 1D vector
3. A linear layer to project to the desired feature dimension

Sources: [docs/content/training.md:15-38]()

## Training a PPO Agent

Proximal Policy Optimization (PPO) is a popular RL algorithm that performs well on a variety of tasks. Here's a diagram showing the training process with PPO on a Minigrid environment:

### PPO Training Process

```mermaid
sequenceDiagram
    participant Agent as "PPO(CnnPolicy)"
    participant Env as "gym.make(MiniGrid-Empty-16x16-v0)"
    participant FE as "MinigridFeaturesExtractor"
    
    loop model.learn(2e5)
        Agent->>Env: env.step(action)
        Env->>Agent: observation, reward, terminated, truncated, info
        Agent->>FE: forward(observation)
        FE->>Agent: features
        Agent->>Agent: update_policy()
    end
```

To set up and train a PPO agent using StableBaselines3, you need to:
1. Create the Minigrid environment
2. Wrap it with `ImgObsWrapper` to convert dict observations to images
3. Configure PPO to use the custom feature extractor
4. Train the model for a specified number of timesteps

The configuration includes defining `policy_kwargs` to specify the feature extractor class and parameters, then creating the PPO model with these configurations.

Sources: [docs/content/training.md:42-61]()

## Advanced Topics

### Handling Dictionary Observations

While the examples above convert dictionary observations to images, you can also work directly with dictionary observations in some RL libraries.

StableBaselines3 supports dictionary observations through custom policies. This approach allows you to process different observation types (images, vectors, etc.) separately before combining them.

For more information on handling dictionary observations in StableBaselines3, refer to their documentation on custom policies with multiple inputs and dictionary observations.

Sources: [docs/content/training.md:65-67]()

### Using Other RL Algorithms

Beyond PPO, you can use other RL algorithms with Minigrid environments. StableBaselines3 provides implementations of several algorithms that are compatible with Minigrid:

| Algorithm | Strengths | Suitable for |
|-----------|-----------|--------------|
| PPO | Stable learning, good sample efficiency | Most Minigrid environments |
| A2C | Simple, parallelizable | Environments with simple dynamics |
| DQN | Good for discrete action spaces | Environments with simple observation spaces |
| SAC | High sample efficiency | Complex environments with continuous actions |

The choice of algorithm depends on factors like the complexity of the environment, the nature of the reward function, and computational constraints.

## Tips for Effective Training

1. **Observation Processing**: Choose appropriate wrappers based on your algorithm's requirements.
2. **Reward Shaping**: Consider using wrappers like `ActionBonus` or `PositionBonus` to provide denser rewards.
3. **Curriculum Learning**: Start with simpler environments and gradually increase difficulty.
4. **Hyperparameter Tuning**: Experiment with learning rate, batch size, and network architecture to optimize performance.
5. **Evaluation**: Regularly evaluate your agent's performance on held-out environments using the benchmarking functionality.

Training agents in Minigrid environments often requires experimentation with different architectures, algorithms, and hyperparameters to find the best approach for a specific task.

Sources: [tests/test_scripts.py:12-15]()

## Example Training Configurations

### Basic PPO Configuration

```python
policy_kwargs = dict(
    features_extractor_class=MinigridFeaturesExtractor,
    features_extractor_kwargs=dict(features_dim=128),
)

env = gym.make("MiniGrid-Empty-16x16-v0", render_mode="rgb_array")
env = ImgObsWrapper(env)

model = PPO("CnnPolicy", env, policy_kwargs=policy_kwargs, verbose=1)
model.learn(2e5)
```

Sources: [docs/content/training.md:51-61]()

### Training Script Structure

When creating a training script for Minigrid, it typically follows this structure:
1. Import necessary libraries (Gymnasium, Minigrid, the RL framework)
2. Define or import custom feature extractors if needed
3. Create and wrap the environment
4. Configure the RL algorithm with appropriate parameters
5. Train the agent
6. Save the trained model
7. Optionally, evaluate the agent's performance

This structure allows for systematic experimentation with different environments, algorithms, and hyperparameters.

---

# Page: Manual Control

# Manual Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minigrid/manual_control.py](minigrid/manual_control.py)
- [minigrid/minigrid_env.py](minigrid/minigrid_env.py)
- [tests/test_scripts.py](tests/test_scripts.py)

</details>



Manual Control in Minigrid provides a way for humans to directly interact with and control an agent in Minigrid environments. This feature is particularly useful for testing, debugging, and visualizing environments, as well as for demonstrating agent behavior. For information about training automated agents, see [Training Agents](#4.2).

## Overview

The manual control system allows users to control the Minigrid agent using keyboard inputs, visualize the environment state, and observe the effects of different actions in real-time. This capability is implemented through the `ManualControl` class, which handles keyboard inputs and translates them into environment actions.

```mermaid
flowchart TD
    subgraph "Manual Control System"
        A["ManualControl"] -->|"processes"| B["Keyboard Events"]
        B -->|"translates to"| C["Actions"]
        C -->|"executed in"| D["MiniGridEnv"]
        D -->|"updates"| E["Environment State"]
        E -->|"renders"| F["Pygame Display"]
        A -->|"manages"| G["Environment Reset/Close"]
    end
```

Sources: [minigrid/manual_control.py:14-81]()

## Architecture

The Manual Control system integrates with the Minigrid environment through a well-defined architecture:

```mermaid
sequenceDiagram
    participant User
    participant ManualControl
    participant MiniGridEnv
    participant PyGame

    User->>ManualControl: Launch with environment
    ManualControl->>MiniGridEnv: Initialize environment
    ManualControl->>MiniGridEnv: Reset
    MiniGridEnv->>PyGame: Render initial state
    
    loop Until closed
        User->>PyGame: Press key
        PyGame->>ManualControl: Generate key event
        ManualControl->>ManualControl: key_handler(event)
        alt Reset key
            ManualControl->>MiniGridEnv: reset()
        else Close key
            ManualControl->>MiniGridEnv: close()
        else Action key
            ManualControl->>MiniGridEnv: step(action)
            MiniGridEnv->>ManualControl: observation, reward, terminated, truncated, info
            alt terminated or truncated
                ManualControl->>MiniGridEnv: reset()
            end
        end
        MiniGridEnv->>PyGame: Render updated state
    end
```

Sources: [minigrid/manual_control.py:14-81](), [minigrid/minigrid_env.py:741-786]()

## Key Mappings

The `ManualControl` class maps keyboard inputs to specific actions in the environment:

| Key | Action | Description |
|-----|--------|-------------|
| Left Arrow | `Actions.left` | Turn the agent left |
| Right Arrow | `Actions.right` | Turn the agent right |
| Up Arrow | `Actions.forward` | Move the agent forward |
| Space | `Actions.toggle` | Toggle/activate an object |
| Page Up / Tab | `Actions.pickup` | Pick up an object |
| Page Down / Left Shift | `Actions.drop` | Drop a carried object |
| Enter | `Actions.done` | Signal completion (environment-specific) |
| Backspace | - | Reset the environment |
| Escape | - | Close the environment |

Sources: [minigrid/manual_control.py:65-78](), [minigrid/core/actions.py]()

## Using Manual Control

### Command-Line Interface

The manual control feature can be launched directly from the command line as a standalone script:

```mermaid
flowchart LR
    A["Command Line Arguments"] -->|"configures"| B["Environment Setup"]
    B -->|"creates"| C["MiniGridEnv Instance"]
    C -->|"passed to"| D["ManualControl"]
    D -->|"calls"| E["start()"]
    E -->|"begins"| F["Event Loop"]
```

Sources: [minigrid/manual_control.py:83-139]()

### Command Line Options

The script provides several command-line options to customize the environment and display:

| Option | Description |
|--------|-------------|
| `--env-id` | Specifies which Minigrid environment to load (default: MiniGrid-MultiRoom-N6-v0) |
| `--seed` | Random seed for environment generation (default: None) |
| `--tile-size` | Size at which to render tiles (default: 32) |
| `--agent-view` | Draw the agent's partially observable view |
| `--agent-view-size` | Set the number of grid spaces visible in agent's view (default: 7) |
| `--screen-size` | Set the resolution for pygame rendering (default: 640) |

Sources: [minigrid/manual_control.py:86-119]()

### Example Usage

To launch manual control for a specific environment:

```
python -m minigrid.manual_control --env-id MiniGrid-DoorKey-8x8-v0 --tile-size 40
```

Or to view the agent's perspective:

```
python -m minigrid.manual_control --env-id MiniGrid-LavaGap-v0 --agent-view
```

Sources: [minigrid/manual_control.py:123-139]()

## Implementation Details

### ManualControl Class

The `ManualControl` class is the core component that enables human control of the Minigrid agent:

```mermaid
classDiagram
    class ManualControl {
        +env: Env
        +seed: int|None
        +closed: bool
        +__init__(env, seed)
        +start()
        +step(action)
        +reset(seed)
        +key_handler(event)
    }
    class MiniGridEnv {
        +step(action)
        +reset(seed)
        +render()
        +close()
    }
    ManualControl --> MiniGridEnv: controls
```

Sources: [minigrid/manual_control.py:14-81]()

### Event Handling

When a key is pressed, the event is processed by the `key_handler` method, which performs one of three actions:
1. Maps the key to an environment action and calls `step()`
2. Resets the environment if the backspace key is pressed
3. Closes the environment if the escape key is pressed

```mermaid
flowchart TD
    A["Keyboard Event"] -->|"processed by"| B["key_handler()"]
    B -->|"escape"| C["Close Environment"]
    B -->|"backspace"| D["Reset Environment"]
    B -->|"action key"| E["Map to Action"]
    E -->|"calls"| F["step(action)"]
    F -->|"terminated/truncated"| D
    F -->|"continues"| G["Render Environment"]
```

Sources: [minigrid/manual_control.py:54-80]()

### Integration with Observation Wrappers

When using the `--agent-view` option, the environment is wrapped with observation wrappers to modify how the environment is displayed:

```mermaid
flowchart LR
    A["MiniGridEnv"] -->|"wrapped by"| B["RGBImgPartialObsWrapper"]
    B -->|"wrapped by"| C["ImgObsWrapper"]
    C -->|"controlled by"| D["ManualControl"]
```

These wrappers modify the observation space to provide RGB image observations from the agent's perspective instead of the default encoding.

Sources: [minigrid/manual_control.py:133-136]()

## Testing Manual Control

The system includes automated tests that verify the functionality of manual control:

```mermaid
flowchart TD
    A["test_manual_control()"] -->|"creates"| B["Test Environment"]
    A -->|"creates"| C["ManualControl Instance"]
    A -->|"simulates"| D["Keyboard Events"]
    D -->|"processed by"| E["key_handler()"]
    E -->|"verifies"| F["Environment Interaction"]
    E -->|"tests"| G["Reset and Close Functionality"]
```

The test verifies that manual control correctly handles random action inputs, environment resets, and proper cleanup when closing.

Sources: [tests/test_scripts.py:18-49]()

## Conclusion

The Manual Control system provides a direct interface between human users and Minigrid environments, allowing for interactive testing, demonstration, and visualization of environment behavior. By translating keyboard inputs into environment actions and handling the event loop, the `ManualControl` class offers a convenient way to explore and debug Minigrid environments without writing code for an automated agent.

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [CODE_OF_CONDUCT.rst](CODE_OF_CONDUCT.rst)
- [LICENSE](LICENSE)
- [docs/LICENSE](docs/LICENSE)
- [pyproject.toml](pyproject.toml)

</details>



This page provides comprehensive information for developers who want to contribute to the Minigrid project. It covers setting up the development environment, understanding the contribution workflow, testing procedures, documentation standards, and contribution guidelines. For specific information about using Minigrid environments, see [Usage Guide](#4).

## Project Setup

Getting started with Minigrid development requires setting up a proper development environment. This section covers the requirements and installation steps.

### Requirements

Minigrid has the following requirements:

- Python 3.8 or higher
- Core dependencies:
  - numpy >= 1.18.0
  - gymnasium >= 0.28.1
  - pygame >= 2.4.0
- Development dependencies:
  - pytest >= 7.0.1
  - pytest-mock >= 3.10.0
  - matplotlib >= 3.0
- Optional dependencies:
  - Wave Function Collapse (WFC): networkx, imageio >= 2.31.1

### Development Installation

To set up Minigrid for development:

```bash
# Clone the repository
git clone https://github.com/Farama-Foundation/Minigrid.git
cd Minigrid

# Install in development mode with testing dependencies
pip install -e ".[testing]"

# Install pre-commit hooks
pip install pre-commit
pre-commit install
```

Sources: [pyproject.toml:1-42]()

## Contribution Workflow

The development workflow for Minigrid follows standard open-source contribution practices. This section outlines the process from forking to merging.

### Contribution Process

**Diagram: Minigrid Contribution Workflow**

```mermaid
graph TD
    A["Fork Repository"] --> B["Clone Fork"]
    B --> C["Create Feature Branch"]
    C --> D["Make Changes"]
    D --> E["Run Tests"]
    E --> F["Run Pre-commit Checks"]
    F --> G["Push Changes"]
    G --> H["Create Pull Request"]
    H --> I["Code Review"]
    I --> J["CI Checks Pass"]
    J --> K["Merge PR"]
    
    style A stroke-width:2px
    style K stroke-width:2px
```

Sources: [.github/workflows/pre-commit.yml:1-21]()

### Pre-commit Hooks

Minigrid uses pre-commit hooks to ensure code quality before submission. These hooks run automatically before each commit when installed.

**Diagram: Pre-commit System**

```mermaid
graph LR
    A["pre-commit"] -->|"Runs"| B["Code Formatters"]
    A -->|"Runs"| C["Linters"]
    A -->|"Runs"| D["Type Checkers"]
    
    B --> B1["black"]
    B --> B2["isort"]
    
    C --> C1["flake8"]
    
    D --> D1["pyright"]
    
    style A stroke-width:2px
```

The pre-commit configuration enforces:
- Code formatting with Black
- Import sorting with isort
- Type checking with pyright

Sources: [pyproject.toml:46-83](), [.github/workflows/pre-commit.yml:1-21]()

## Testing Framework

Minigrid uses pytest for testing. This section explains how to run and write tests.

### Running Tests

To run the test suite:

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_specific.py

# Run with verbose output
pytest -v
```

### Writing Tests

Tests should be placed in the `tests/` directory with filenames starting with `test_`. The project uses pytest fixtures and mocking capabilities from pytest-mock.

**Diagram: Testing Framework**

```mermaid
graph TD
    A["pytest"] --> B["Unit Tests"]
    A --> C["Integration Tests"]
    
    B --> D["test_core/"]
    B --> E["test_wrappers/"]
    
    C --> F["test_environments/"]
    
    G["pytest.ini_options"] --> A
    
    style A stroke-width:2px
```

Sources: [pyproject.toml:84-87]()

## Documentation System

Documentation is a critical part of Minigrid. This section explains how the documentation is generated and maintained.

### Documentation Structure

**Diagram: Documentation System**

```mermaid
graph TD
    A["docs/"] --> B["conf.py"]
    A --> C["index.md"]
    A --> D["environments/"]
    A --> E["api/"]
    A --> F["_scripts/"]
    
    F --> G["gen_gifs.py"]
    F --> H["gen_env_docs.py"]
    
    I["Sphinx Build"] --> J["HTML Documentation"]
    
    B --> I
    C --> I
    D --> I
    E --> I
    G --> D
    H --> D
    
    style A stroke-width:2px
    style I stroke-width:2px
```

### Building Documentation

To build the documentation locally:

```bash
# Install documentation dependencies
pip install -e ".[docs]"

# Build the documentation
cd docs
make html
```

The generated documentation will be in the `docs/_build/html/` directory.

## Code Standards

Minigrid follows specific coding standards to maintain code quality and consistency.

### Code Formatting

The project uses:
- **Black** for code formatting
- **isort** for import sorting with the following configuration:
  - Profile: black
  - Atomic mode: enabled
  - Add imports: `from __future__ import annotations`

### Type Checking

Minigrid uses pyright for type checking with a "basic" checking mode. Type annotations are encouraged for all new code.

**Diagram: Code Quality Tools**

```mermaid
graph TD
    A["Code Quality"] --> B["Formatting"]
    A --> C["Linting"]
    A --> D["Type Checking"]
    
    B --> E["black"]
    B --> F["isort"]
    
    C --> G["flake8"]
    
    D --> H["pyright"]
    
    I["pyproject.toml"] --> E
    I --> F
    I --> H
    
    style A stroke-width:2px
```

Sources: [pyproject.toml:46-83]()

## Contribution Guidelines

This section outlines the guidelines for contributing to Minigrid.

### Code of Conduct

Contributors to Minigrid are expected to follow the Farama Foundation Code of Conduct, which promotes:

- Being open to collaboration
- Focusing on community benefit
- Respecting differing viewpoints
- Showing empathy and respectfulness
- Gracefully accepting constructive criticism
- Using welcoming and inclusive language

### License

Minigrid is licensed under the MIT License. By contributing to the project, you agree to license your contributions under the same license.

**Table: Key Contribution Guidelines**

| Aspect | Guidelines |
|--------|------------|
| Code Style | Follow Black and isort formatting |
| Documentation | Update docs for new features/changes |
| Tests | Add tests for new functionality |
| Commits | Use clear, descriptive commit messages |
| Pull Requests | Link to relevant issues, describe changes |
| Code Review | Be respectful and constructive |

Sources: [CODE_OF_CONDUCT.rst:1-68](), [LICENSE:1-41]()

## Project Structure

Understanding the repository structure is essential for effective contributions.

**Diagram: Minigrid Repository Structure**

```mermaid
graph TD
    A["Minigrid Repository"] --> B["minigrid/"]
    A --> C["tests/"]
    A --> D["docs/"]
    A --> E["Configuration Files"]
    
    B --> B1["core/"]
    B --> B2["envs/"]
    B --> B3["wrappers.py"]
    B --> B4["minigrid_env.py"]
    
    B1 --> B1a["grid.py"]
    B1 --> B1b["world_object.py"]
    B1 --> B1c["mission.py"]
    
    B2 --> B2a["simple_envs.py"]
    B2 --> B2b["multiroom.py"]
    B2 --> B2c["babyai/"]
    
    E --> E1["pyproject.toml"]
    E --> E2[".pre-commit-config.yaml"]
    E --> E3["LICENSE"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style B1 stroke-width:2px
    style B2 stroke-width:2px
```

Sources: [pyproject.toml:30-44]()

By following these guidelines and understanding the project structure, you'll be well-equipped to contribute to the Minigrid project effectively.

---

# Page: Project Setup

# Project Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This document provides detailed instructions for setting up a development environment for the Minigrid project. It covers the necessary steps to clone the repository, install dependencies, and configure the development tools required for contributing to the codebase. For information about testing procedures, see [Testing Framework](#5.2), and for contribution guidelines, see [Contribution Guidelines](#5.4).

## Prerequisites

Before setting up the Minigrid project, ensure you have the following prerequisites installed:

- Python 3.8 or higher
- Git
- pip (Python package installer)
- Virtual environment tool (venv, conda, or similar)

## Repository Structure

The following diagram illustrates the key files and directories related to project setup and configuration:

```mermaid
graph TD
    subgraph "Repository Root"
        A["pyproject.toml"] --- B["setup.py"]
        A --- C[".pre-commit-config.yaml"]
        A --- D["README.md"]
        
        E["minigrid/"] --- F["__init__.py"]
        E --- G["core/"]
        E --- H["envs/"]
        
        I["tests/"] --- J["test_*.py files"]
        
        K[".github/"] --- L["workflows/"]
        L --- M["pre-commit.yml"]
        L --- N["build.yml"]
    end
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
```

Sources: [setup.py](), [pyproject.toml](), [.github/workflows/pre-commit.yml]()

## Installation Steps

### 1. Clone the Repository

```bash
git clone https://github.com/Farama-Foundation/Minigrid.git
cd Minigrid
```

### 2. Create and Activate a Virtual Environment

```bash
# Using venv
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Or using conda
conda create -n minigrid python=3.8
conda activate minigrid
```

### 3. Install Development Dependencies

There are different installation methods depending on your development needs:

```mermaid
flowchart TD
    Start["Start Installation"] --> Decision{"Installation Type"}
    Decision -->|"Basic Usage"| Basic["pip install -e ."]
    Decision -->|"Development"| Dev["pip install -e '.[testing]'"]
    Decision -->|"With WFC Extension"| WFC["pip install -e '.[wfc]'"]
    Decision -->|"Complete"| Complete["pip install -e '.[testing,wfc]'"]
    
    Basic --> End["Installation Complete"]
    Dev --> End
    WFC --> End
    Complete --> End
```

Sources: [pyproject.toml:30-32](), [setup.py]()

#### Basic Installation

For basic development:

```bash
pip install -e .
```

#### Testing Dependencies

To include testing dependencies:

```bash
pip install -e ".[testing]"
```

#### Optional Dependencies

The project offers additional optional dependencies for specific features:

| Optional Dependency | Purpose | Installation Command |
|---------------------|---------|----------------------|
| testing | For running tests | `pip install -e ".[testing]"` |
| wfc | For Wave Function Collapse | `pip install -e ".[wfc]"` |
| All extras | Install all optional dependencies | `pip install -e ".[testing,wfc]"` |

Sources: [pyproject.toml:30-32]()

## Project Configuration Files

Minigrid uses several configuration files to manage the project, dependencies, and development tools.

### Key Configuration Files

```mermaid
graph LR
    subgraph "Project Configuration Files"
        A["pyproject.toml"] --> B["Package Metadata"]
        A --> C["Build Configuration"]
        A --> D["Dependencies"]
        A --> E["Development Tools Config"]
        
        F["setup.py"] --> G["Installation Script"]
        
        H[".pre-commit-config.yaml"] --> I["Pre-commit Hooks"]
        
        J[".github/workflows/*.yml"] --> K["CI/CD Pipelines"]
    end
```

Sources: [pyproject.toml](), [setup.py](), [.github/workflows/pre-commit.yml]()

### pyproject.toml

The `pyproject.toml` file contains most of the project configuration:

1. **Build System Configuration**: Specifies setuptools as the build backend
   ```toml
   [build-system]
   requires = ["setuptools >= 61.0.0"]
   build-backend = "setuptools.build_meta"
   ```

2. **Project Metadata**: Name, description, authors, etc.

3. **Dependencies**: Required and optional dependencies
   ```toml
   dependencies = ["numpy>=1.18.0", "gymnasium>=0.28.1", "pygame>=2.4.0"]
   ```

4. **Optional Dependencies**: Additional packages for testing and other features
   ```toml
   [project.optional-dependencies]
   testing = ["pytest>=7.0.1", "pytest-mock>=3.10.0", "matplotlib>=3.0"]
   wfc = ["networkx", "imageio>=2.31.1"]
   ```

5. **Tool Configurations**: Settings for linters and testing tools
   - Black (code formatter)
   - isort (import sorter)
   - pyright (type checker)
   - pytest (testing framework)

Sources: [pyproject.toml:1-87]()

### setup.py

The `setup.py` file is a minimal setup script that:

1. Gets the package version from `minigrid/__init__.py`
2. Extracts a description from the README.md file
3. Calls the `setup()` function with these values

```python
setup(name="minigrid", version=get_version(), long_description=get_description())
```

Sources: [setup.py:1-38]()

## Setting Up Pre-commit Hooks

Minigrid uses pre-commit hooks to ensure code quality. These hooks run automatically before each commit to catch issues early.

### Installation and Configuration

1. Install pre-commit:
   ```bash
   pip install pre-commit
   ```

2. Set up the pre-commit hooks:
   ```bash
   pre-commit install
   ```

3. Verify installation:
   ```bash
   pre-commit --version
   ```

The pre-commit workflow runs the following process:

```mermaid
sequenceDiagram
    participant Developer
    participant Git as Git Hooks
    participant PreCommit as Pre-commit
    participant Linters as Linting Tools

    Developer->>Git: git commit
    Git->>PreCommit: Trigger pre-commit hooks
    PreCommit->>Linters: Run configured linters
    Linters-->>PreCommit: Return results
    
    alt Checks Pass
        PreCommit-->>Git: Allow commit
        Git-->>Developer: Commit successful
    else Checks Fail
        PreCommit-->>Git: Block commit
        Git-->>Developer: Show errors
        Developer->>Developer: Fix issues
        Developer->>Git: Try commit again
    end
```

Sources: [.github/workflows/pre-commit.yml:1-21]()

## Python Version Compatibility

Minigrid supports multiple Python versions, as specified in the project configuration:

| Python Version | Status |
|----------------|--------|
| 3.8            | Supported |
| 3.9            | Supported |
| 3.10           | Supported |
| 3.11           | Supported |
| 3.12           | Supported |
| < 3.8          | Not supported |

Sources: [pyproject.toml:11](), [pyproject.toml:18-24]()

## Development Dependencies

The project requires several dependencies for development, which can be categorized as follows:

```mermaid
graph TD
    subgraph "Minigrid Dependencies"
        Core["Core Dependencies"] --> A["numpy (≥1.18.0)"]
        Core --> B["gymnasium (≥0.28.1)"]
        Core --> C["pygame (≥2.4.0)"]
        
        Testing["Testing Dependencies"] --> D["pytest (≥7.0.1)"]
        Testing --> E["pytest-mock (≥3.10.0)"]
        Testing --> F["matplotlib (≥3.0)"]
        
        Optional["Optional Dependencies"] --> G["networkx (for WFC)"]
        Optional --> H["imageio (≥2.31.1) (for WFC)"]
        
        Dev["Development Tools"] --> I["pre-commit"]
        Dev --> J["black"]
        Dev --> K["isort"]
        Dev --> L["pyright"]
    end
```

Sources: [pyproject.toml:27-32](), [pyproject.toml:48-56]()

## Environment Variables and Configuration

Minigrid does not require specific environment variables for development, but you may need to set up environment-specific configurations for testing or running certain examples.

## Visual Studio Code Setup

For VS Code users, the following settings can enhance your development experience:

1. **Extensions**:
   - Python
   - Pylance
   - Black Formatter
   - isort

2. **Workspace Settings** (`.vscode/settings.json`):
   ```json
   {
     "python.linting.enabled": true,
     "python.formatting.provider": "black",
     "editor.formatOnSave": true,
     "editor.codeActionsOnSave": {
       "source.organizeImports": true
     },
     "python.testing.pytestEnabled": true
   }
   ```

## Common Issues and Troubleshooting

| Issue | Solution |
|-------|----------|
| Import errors after installation | Ensure you installed with `-e` flag for development mode |
| Pre-commit hooks failing | Run `pre-commit run --all-files` to identify issues |
| Type checking errors | Check the pyright configuration in pyproject.toml |
| Missing dependencies | Verify you installed the correct optional dependencies for your use case |

## Next Steps

After setting up your development environment:

1. Familiarize yourself with the codebase structure
2. Run the test suite to ensure everything is working
3. Check out the [Testing Framework](#5.2) documentation
4. Review the [Contribution Guidelines](#5.4) before making changes

Sources: [pyproject.toml](), [setup.py](), [.github/workflows/pre-commit.yml]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [pyproject.toml](pyproject.toml)

</details>



This document describes the testing infrastructure and practices in the Minigrid codebase. It covers the testing dependencies, configuration, and execution of tests, providing developers with the knowledge needed to run existing tests and contribute new ones.

## Overview

Minigrid uses pytest as its primary testing framework to ensure code quality and verify the functionality of the reinforcement learning environments. The testing setup is defined in the project configuration files and follows standard pytest conventions.

## Test Environment Setup

Minigrid defines its testing dependencies in the `pyproject.toml` file:

```mermaid
graph TD
    A["Testing Dependencies"] --> B["pytest>=7.0.1"]
    A --> C["pytest-mock>=3.10.0"]
    A --> D["matplotlib>=3.0"]
```

These dependencies serve the following purposes:
- **pytest**: Core testing framework
- **pytest-mock**: Provides mocking capabilities for unit tests
- **matplotlib**: Used for visualization tests and environment rendering verification

To set up your environment for running tests:

```bash
# Install Minigrid with testing dependencies
pip install -e ".[testing]"
```

Sources: [pyproject.toml:30-31]()

## Pytest Configuration

The project contains specific pytest configuration in `pyproject.toml`:

```mermaid
graph TD
    A["pytest.ini_options"] --> B["filterwarnings"]
    B --> C["ignore:.*step API.*:DeprecationWarning"]
```

This configuration suppresses deprecation warnings related to the old step API, which is planned for removal in a future update.

Sources: [pyproject.toml:84-87]()

## Test Organization and Patterns

While not explicitly shown in the provided files, Minigrid's tests likely follow standard pytest organization patterns. Based on the codebase architecture, tests are organized to mirror the package structure:

```mermaid
graph TD
    A["tests/"] --> B["Core Component Tests"]
    A --> C["Environment Tests"]
    A --> D["Wrapper Tests"]
    
    B --> B1["Grid Tests"]
    B --> B2["WorldObject Tests"]
    B --> B3["Action Tests"]
    
    C --> C1["Simple Environment Tests"]
    C --> C2["RoomGrid Environment Tests"]
    C --> C3["BabyAI Environment Tests"]
    
    D --> D1["Observation Wrapper Tests"]
    D --> D2["Reward Wrapper Tests"]
```

Common test categories in Minigrid would include:

| Test Category | Purpose | Example Test Cases |
|---------------|---------|-------------------|
| Environment Tests | Verify environment functionality | Initialization, reset, step behavior |
| Grid Tests | Test grid system functionality | Grid creation, object placement, visibility |
| World Object Tests | Test behavior of world objects | Object interactions, door opening, key usage |
| Wrapper Tests | Verify wrapper modifications | Observation transformations, reward modifications |
| Integration Tests | Test interactions between components | Full environment workflows |

## Running Tests

To run tests in the Minigrid codebase:

```bash
# Run all tests
pytest

# Run tests with verbose output
pytest -v

# Run a specific test file
pytest tests/path/to/test_file.py

# Run a specific test function
pytest tests/path/to/test_file.py::test_function_name

# Run tests matching a pattern
pytest -k "grid"
```

## Continuous Integration

Minigrid incorporates automated testing into its development workflow through GitHub Actions:

```mermaid
graph TD
    A["GitHub Repository"] --> B["Pull Request / Push to master"]
    B --> C["GitHub Actions"]
    C --> D["pre-commit Workflow"]
    D --> E["Code Quality Checks"]
    
    E --> F["Black (Formatting)"]
    E --> G["isort (Import Sorting)"]
    E --> H["pyright (Type Checking)"]
```

The pre-commit workflow runs on pull requests and pushes to the master branch, ensuring that code meets quality standards before being merged.

Sources: [.github/workflows/pre-commit.yml:1-21]()

## Writing Tests for Minigrid

When writing tests for Minigrid components, follow these guidelines:

### Environment Testing Pattern

```mermaid
graph TD
    A["Environment Test"] --> B["Setup Environment"]
    B --> C["Test Initialization"]
    B --> D["Test Reset"]
    B --> E["Test Step"]
    B --> F["Test Termination Conditions"]
    
    C --> C1["Verify Grid Dimensions"]
    C --> C2["Verify Object Placement"]
    
    D --> D1["Verify Initial Observation"]
    D --> D2["Verify Agent Position"]
    
    E --> E1["Verify State Transitions"]
    E --> E2["Verify Rewards"]
    E --> E3["Verify Observation"]
    
    F --> F1["Verify Success Conditions"]
    F --> F2["Verify Failure Conditions"]
```

Example test structure for an environment:

```python
def test_environment_initialization():
    env = MyEnvironment()
    assert env.grid.width == expected_width
    assert env.grid.height == expected_height

def test_environment_reset():
    env = MyEnvironment()
    obs, info = env.reset()
    assert obs is not None
    # Verify initial state

def test_environment_step():
    env = MyEnvironment()
    env.reset()
    obs, reward, terminated, truncated, info = env.step(some_action)
    # Verify state change, reward, etc.
```

### Test Assertions

Pytest provides rich assertion capabilities. For Minigrid tests, common assertions include:

| Assertion Type | Purpose | Example |
|----------------|---------|---------|
| Equality | Verify exact matches | `assert env.grid.width == 10` |
| Type Checking | Verify object types | `assert isinstance(obs, dict)` |
| Contains | Verify collection contents | `assert 'image' in obs` |
| Exception | Verify error handling | `with pytest.raises(ValueError): ...` |
| Approximate | Verify numerical values | `assert reward == pytest.approx(1.0)` |

## Best Practices

1. **Test Independence**: Ensure each test can run independently
2. **Reset State**: Always reset environments before testing
3. **Seed Control**: Set random seeds for deterministic testing
4. **Comprehensive Coverage**: Test both normal and edge cases
5. **Clear Naming**: Use descriptive test names that explain what's being tested

## Resources for Further Learning

- For project setup information, see [Project Setup](#5.1)
- For documentation system, see [Documentation System](#5.3)
- For contribution guidelines, see [Contribution Guidelines](#5.4)

Sources: [pyproject.toml:30-32](), [pyproject.toml:84-87](), [.github/workflows/pre-commit.yml:1-21]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-docs-dev.yml](.github/workflows/build-docs-dev.yml)
- [.github/workflows/build-docs-version.yml](.github/workflows/build-docs-version.yml)
- [.github/workflows/manual-build-docs-version.yml](.github/workflows/manual-build-docs-version.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [docs/404.md](docs/404.md)
- [docs/Makefile](docs/Makefile)
- [docs/README.md](docs/README.md)
- [docs/_scripts/gen_env_docs.py](docs/_scripts/gen_env_docs.py)
- [docs/_scripts/gen_envs_display.py](docs/_scripts/gen_envs_display.py)
- [docs/_scripts/gen_gifs.py](docs/_scripts/gen_gifs.py)
- [docs/_scripts/move_404.py](docs/_scripts/move_404.py)
- [docs/_scripts/utils.py](docs/_scripts/utils.py)
- [docs/_static/img/minigrid-github.png](docs/_static/img/minigrid-github.png)
- [docs/_static/img/minigrid-text.png](docs/_static/img/minigrid-text.png)
- [docs/conf.py](docs/conf.py)
- [docs/index.md](docs/index.md)
- [docs/make.bat](docs/make.bat)
- [docs/release_notes.md](docs/release_notes.md)
- [docs/requirements.txt](docs/requirements.txt)
- [minigrid/envs/__init__.py](minigrid/envs/__init__.py)
- [minigrid/envs/obstructedmaze_v1.py](minigrid/envs/obstructedmaze_v1.py)

</details>



This document provides a comprehensive explanation of how documentation is generated, structured, and maintained in the Minigrid project. It covers the documentation generation process, file organization, environment documentation automation, and deployment workflows.

## Documentation Structure

The Minigrid documentation is primarily written in Markdown with some reStructuredText files. It follows a specific organization to support automated environment documentation and versioned releases.

### Documentation File Organization

```mermaid
graph TD
    subgraph "Documentation File Structure"
        docs["docs/"] --> index["index.md"]
        docs --> conf["conf.py"]
        docs --> readme["README.md"]
        docs --> requirements["requirements.txt"]
        docs --> makefile["Makefile/make.bat"]
        docs --> content["content/"]
        docs --> api["api/"]
        docs --> environments["environments/"]
        docs --> scripts["_scripts/"]
        docs --> static["_static/"]
        
        scripts --> genEnvDocs["gen_env_docs.py"]
        scripts --> genGifs["gen_gifs.py"]
        scripts --> genEnvsDisplay["gen_envs_display.py"]
        scripts --> moveUtil["move_404.py"]
        scripts --> utils["utils.py"]
        
        static --> img["img/"]
        static --> videos["videos/"]
    end
```

Sources: [docs/README.md](), [docs/conf.py](), [docs/_scripts/gen_env_docs.py](), [docs/_scripts/gen_gifs.py](), [docs/_scripts/gen_envs_display.py](), [docs/_scripts/move_404.py](), [docs/_scripts/utils.py]()

The main components are:
- `index.md`: Main landing page for the documentation
- `conf.py`: Sphinx configuration file that defines document settings
- `requirements.txt`: Dependencies required for building the documentation
- `environments/`: Auto-generated documentation for each environment
- `_scripts/`: Automation scripts used in the documentation process
- `_static/`: Images, GIFs, and other static assets

## Documentation Build System

The Minigrid documentation is built using Sphinx, a powerful documentation generator. The build process combines manually written documentation with auto-generated content.

### Build Process Overview

```mermaid
flowchart TD
    subgraph "Source Files"
        markdown["Markdown Files"]
        docstrings["Environment Docstrings"]
        static["Static Assets"]
    end
    
    subgraph "Build Process"
        sphinx["Sphinx Build\n(sphinx-build)"]
        genEnv["Environment Doc Generator\n(gen_env_docs.py)"]
        genGifs["GIF Generator\n(gen_gifs.py)"]
        genDisplay["Display Generator\n(gen_envs_display.py)"]
    end
    
    docstrings --> genEnv
    genEnv --> envDocs["Environment Markdown Files"]
    envDocs --> sphinx
    
    markdown --> sphinx
    
    envRegister["Environment Registration"] --> genGifs
    genGifs --> videos["Environment GIFs"]
    videos --> sphinx
    
    envDocs --> genDisplay
    genDisplay --> displayHtml["Environment Display HTML"]
    displayHtml --> sphinx
    
    static --> sphinx
    
    sphinx --> html["HTML Documentation"]
    sphinx --> dirhtml["Directory HTML Structure"]
    
    dirhtml --> deploy["Deploy to GitHub Pages"]
```

Sources: [docs/conf.py](), [docs/Makefile](), [docs/README.md](), [docs/_scripts/gen_env_docs.py](), [docs/_scripts/gen_gifs.py](), [docs/_scripts/gen_envs_display.py]()

The build process involves several key steps:
1. Automated environment documentation generation from docstrings
2. GIF generation for visual environment demonstrations
3. Sphinx compilation of all documentation sources
4. HTML output organization and preparation for deployment

### Build Configuration

The Sphinx configuration in `conf.py` defines numerous settings for the documentation build:

```python
# Key Sphinx configuration settings
extensions = [
    "sphinx.ext.napoleon",
    "sphinx.ext.doctest",
    "sphinx.ext.autodoc",
    "sphinx.ext.githubpages",
    "sphinx.ext.viewcode",
    "myst_parser",
    "sphinx_github_changelog",
]

html_theme = "furo"  # Custom Farama theme based on Furo
html_title = "MiniGrid Documentation"
html_baseurl = "https://minigrid.farama.org/"
```

Sources: [docs/conf.py:39-47](), [docs/conf.py:73-75]()

## Environment Documentation Automation

A unique feature of the Minigrid documentation system is its automatic generation of environment documentation from Python code docstrings.

### Environment Documentation Generation Flow

```mermaid
flowchart LR
    subgraph "Environment Code"
        envClass["MiniGrid Environment Classes"]
        docstrings["Environment Docstrings"]
        metadata["Action & Observation Spaces"]
    end
    
    subgraph "Generation Process"
        genEnvDocs["gen_env_docs.py"]
        genGifs["gen_gifs.py"]
        genDisplay["gen_envs_display.py"]
    end
    
    subgraph "Output Documents"
        envMd["Environment Markdown Files"]
        gifFiles["Environment GIF Videos"]
        displayHtml["Environment Display HTML"]
    end
    
    envClass --> docstrings
    docstrings --> genEnvDocs
    metadata --> genEnvDocs
    genEnvDocs --> envMd
    
    envClass --> genGifs
    genGifs --> gifFiles
    
    envMd --> genDisplay
    genDisplay --> displayHtml
```

Sources: [docs/_scripts/gen_env_docs.py](), [docs/_scripts/gen_gifs.py](), [docs/_scripts/gen_envs_display.py](), [docs/_scripts/utils.py]()

The automated documentation pipeline:

1. **Extract Environment Information**: The `gen_env_docs.py` script scans the registered environments, instantiates them, and extracts:
   - Docstrings describing the environment
   - Action and observation space specifications
   - Environment metadata (IDs, entry points)

2. **Generate Markdown Files**: Creates standardized Markdown files for each environment with:
   - Environment title and description
   - GIF placeholder reference
   - Action and observation space details
   - Creation code example

3. **Generate Environment GIFs**: The `gen_gifs.py` script creates visual demonstrations by:
   - Instantiating each environment
   - Running random agents
   - Capturing frames and converting to GIFs
   - Saving to the `_static/videos/` directory

4. **Create Environment Displays**: The `gen_envs_display.py` script generates HTML grids for browsing environments.

### Environment Documentation Example

For each environment, the generation scripts create a Markdown file with this structure:

```
---
autogenerated:
title: Environment Name
---

# Environment Name

```{figure} /_static/videos/environment_type/EnvironmentName.gif
:alt: Environment Name
:width: 200px
```

|   |   |
|---|---|
| Action Space | `Discrete(n)` |
| Observation Space | `Dict(...)` |
| Creation | `gymnasium.make("MiniGrid-EnvName-v0")` |

Environment description from docstring...
```

Sources: [docs/_scripts/gen_env_docs.py:101-142]()

## Documentation Deployment System

The Minigrid documentation is automatically deployed to GitHub Pages through GitHub Actions workflows.

### Documentation Deployment Workflow

```mermaid
flowchart TD
    subgraph "Triggers"
        push["Push to Master Branch"]
        tag["Release Tag (v*.*.*)"]
        manual["Manual Trigger"]
    end
    
    subgraph "GitHub Actions Workflows"
        devWorkflow["build-docs-dev.yml"]
        versionWorkflow["build-docs-version.yml"]
        manualWorkflow["manual-build-docs-version.yml"]
    end
    
    subgraph "Build & Deploy Steps"
        install["Install Dependencies"]
        register["Register Environments"]
        genDocs["Generate Environment Docs"]
        genDisplay["Generate Environment Display"]
        buildSphinx["Build Sphinx Documentation"]
        move404["Fix 404 Page Links"]
        upload["Upload to GitHub Pages"]
    end
    
    push --> devWorkflow
    tag --> versionWorkflow
    manual --> manualWorkflow
    
    devWorkflow --> install
    versionWorkflow --> install
    manualWorkflow --> install
    
    install --> register
    register --> genDocs
    genDocs --> genDisplay
    genDisplay --> buildSphinx
    buildSphinx --> move404
    move404 --> upload
    
    upload --> mainFolder["main/ Directory"]
    upload --> versionFolder["Version Directory (v*.*.*)"]
```

Sources: [.github/workflows/build-docs-dev.yml](), [.github/workflows/build-docs-version.yml](), [.github/workflows/manual-build-docs-version.yml]()

The documentation deployment system uses three GitHub Actions workflows:

1. **Development Documentation** (`build-docs-dev.yml`):
   - Triggered by pushes to the master branch
   - Builds and deploys documentation to the `main/` directory
   - Represents the latest development version

2. **Release Documentation** (`build-docs-version.yml`):
   - Triggered by creating a release tag (v*.*.*)
   - Builds and deploys documentation to a versioned directory (e.g., `v1.2.0/`)
   - Also updates the default (root) documentation if it's the latest version

3. **Manual Documentation** (`manual-build-docs-version.yml`):
   - Manually triggered with version parameter
   - Allows deploying documentation for a specific version
   - Useful for backporting documentation changes

Each workflow follows the same basic steps:
1. Install dependencies from `docs/requirements.txt`
2. Register environments and install the package
3. Generate environment documentation and GIFs
4. Build the Sphinx documentation
5. Fix 404 page links
6. Upload to GitHub Pages with appropriate directory structure

Sources: [.github/workflows/build-docs-dev.yml:9-49](), [.github/workflows/build-docs-version.yml:8-63](), [.github/workflows/manual-build-docs-version.yml:14-76]()

## Documentation Requirements and Dependencies

The documentation system relies on several dependencies specified in the `docs/requirements.txt` file:

| Dependency | Purpose |
|------------|---------|
| sphinx | Core documentation generation engine |
| sphinx-notfound-page | Handles 404 pages |
| myst-parser | Enables Markdown processing for Sphinx |
| furo (Farama fork) | Documentation theme |
| moviepy | For GIF generation |
| pygame | For environment rendering |
| sphinx_github_changelog | Generates release notes |

Sources: [docs/requirements.txt]()

## Building Documentation Locally

To build the documentation locally for development or testing, you can follow these steps:

1. Install the required packages:
```bash
pip install -r docs/requirements.txt
pip install -e .
```

2. Generate the environment documentation:
```bash
python docs/_scripts/gen_env_docs.py
```

3. Build the documentation:
```bash
cd docs
make dirhtml
```

4. For automatic rebuilding during development:
```bash
cd docs
sphinx-autobuild -b dirhtml . _build
```

Sources: [docs/README.md:16-35]()

---

# Page: Contribution Guidelines

# Contribution Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-docs-dev.yml](.github/workflows/build-docs-dev.yml)
- [.github/workflows/build-docs-version.yml](.github/workflows/build-docs-version.yml)
- [.github/workflows/manual-build-docs-version.yml](.github/workflows/manual-build-docs-version.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [CODE_OF_CONDUCT.rst](CODE_OF_CONDUCT.rst)
- [LICENSE](LICENSE)
- [docs/LICENSE](docs/LICENSE)
- [minigrid/envs/__init__.py](minigrid/envs/__init__.py)
- [minigrid/envs/obstructedmaze_v1.py](minigrid/envs/obstructedmaze_v1.py)

</details>



This page outlines the process and standards for contributing to the Minigrid project. These guidelines help ensure that contributions are consistent, well-documented, and maintain the quality of the codebase. For information about project setup, see [Project Setup](#5.1), for testing procedures, see [Testing Framework](#5.2), and for documentation standards, see [Documentation System](#5.3).

## Code of Conduct

Minigrid is maintained by the Farama Foundation and follows the Farama Foundation Code of Conduct. All contributors are expected to uphold these standards when participating in the project.

### Key Principles

- **Be open and inclusive**: Welcome collaboration and different viewpoints
- **Be respectful**: Treat others with respect and courtesy
- **Focus on community benefit**: Work to improve the project for all users
- **Accept constructive criticism**: Be open to feedback on your contributions
- **Use welcoming language**: Foster an inclusive environment

Detailed guidance can be found in the project's Code of Conduct file.

Sources: [CODE_OF_CONDUCT.rst]()

## Licensing

Minigrid is licensed under the Apache License 2.0. By contributing to this project, you agree that your contributions will be licensed under the same license.

### Copyright Attribution

Contributors to the repository transfer copyright of their work to the Farama Foundation. Some code in the repository may have been taken from other open source projects and was originally released under the MIT or Apache 2.0 licenses, with copyright held by the original author.

Sources: [LICENSE](), [docs/LICENSE]()

## Contribution Workflow

The following diagram illustrates the general workflow for contributing to Minigrid:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Fork"]
    B --> C["Create Feature Branch"]
    C --> D["Make Changes"]
    D --> E["Run Tests"]
    E --> F["Update Documentation"]
    F --> G["Commit Changes"]
    G --> H["Push to Fork"]
    H --> I["Create Pull Request"]
    I --> J["Address Review Feedback"]
    J --> K["PR Merged"]

    style A fill:#f5f5f5,stroke:#333
    style K fill:#f5f5f5,stroke:#333
```

### Step-by-Step Contribution Process

1. **Fork the Repository**: Create your own fork of the Minigrid repository on GitHub
2. **Clone your Fork**: Clone the fork to your local machine
3. **Create a Feature Branch**: Create a branch for your specific feature or bugfix
4. **Make Changes**: Implement your changes following the coding standards
5. **Run Tests**: Ensure all tests pass with your changes
6. **Update Documentation**: Update documentation as necessary
7. **Commit Changes**: Make focused, descriptive commits
8. **Push to Fork**: Push your changes to your GitHub fork
9. **Create Pull Request**: Open a PR against the main Minigrid repository
10. **Address Review Feedback**: Respond to any comments and make requested changes
11. **PR Merged**: Once approved, your PR will be merged

Sources: [.github/workflows/build.yml]()

## Pull Request Guidelines

When submitting a pull request to Minigrid, please follow these guidelines:

### PR Requirements

- **Scope**: Keep PRs focused on a single issue or feature
- **Tests**: Include tests for new functionality
- **Documentation**: Update documentation for any changes to the API
- **Code Style**: Follow the existing code style of the project
- **Commit Messages**: Write clear, descriptive commit messages
- **Changelog**: Update the changelog if applicable

### Review Process

Pull requests are reviewed by maintainers who may request changes before merging. The review process ensures:

1. Code quality and adherence to project standards
2. Sufficient test coverage
3. Proper documentation
4. Compatibility with existing functionality

```mermaid
sequenceDiagram
    participant Contributor
    participant CI as "CI System"
    participant Reviewer as "Maintainer"
    participant Repository

    Contributor->>Repository: Submit PR
    Repository->>CI: Trigger tests
    CI->>Repository: Report test results
    Repository->>Reviewer: Notify of PR
    Reviewer->>Repository: Review code
    Repository->>Contributor: Feedback
    
    loop Until Approval
        Contributor->>Repository: Address feedback
        Repository->>CI: Re-run tests
        CI->>Repository: Report results
        Repository->>Reviewer: Review changes
    end
    
    Reviewer->>Repository: Approve PR
    Repository->>Repository: Merge PR
```

Sources: [.github/workflows/publish.yml]()

## Environment Registration

When contributing new environments to Minigrid, you must register them properly to make them available through the Gymnasium interface. The registration process connects your environment class to the overall Minigrid ecosystem.

### Environment Registration Process

```mermaid
flowchart LR
    A["Create Environment Class"] --> B["Implement Required Methods"]
    B --> C["Add to __init__.py"]
    C --> D["Register with Gymnasium"]
    D --> E["Document Environment"]
    
    style A fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
```

New environments should be added to the appropriate module within the `minigrid/envs/` directory and imported in the `minigrid/envs/__init__.py` file.

Sources: [minigrid/envs/__init__.py]()

## Documentation System

Documentation is a critical part of contributing to Minigrid. The project uses Sphinx for documentation generation and GitHub Actions for automatic building and publishing of documentation.

### Documentation Workflow

```mermaid
flowchart TD
    subgraph "Development Process"
        A["Update Code"] --> B["Update Docs"]
        B --> C["Generate Environment Docs"]
        C --> D["Build Documentation Locally"]
        D --> E["Commit Changes"]
    end
    
    subgraph "Automated Process"
        F["Push to GitHub"] --> G["GitHub Actions"]
        G --> H["Build Documentation"]
        H --> I["Generate Environment Docs"]
        I --> J["Publish to GitHub Pages"]
    end
    
    E --> F
    
    style A fill:#f5f5f5,stroke:#333
    style J fill:#f5f5f5,stroke:#333
```

The documentation system automatically generates environment documentation using scripts in the `docs/_scripts/` directory. When contributing new environments, ensure they are properly documented so they appear in the documentation.

Sources: [.github/workflows/build-docs-dev.yml](), [.github/workflows/build-docs-version.yml](), [.github/workflows/manual-build-docs-version.yml]()

## Release Process

Minigrid uses semantic versioning. Releases are created through GitHub and automatically published to PyPI via GitHub Actions.

### Release Workflow

The release process involves:

1. Creating a new tag following semantic versioning
2. Creating a GitHub release with release notes
3. Automated building and publishing to PyPI
4. Automated building and publishing of documentation for that version

```mermaid
flowchart LR
    A["Create GitHub Tag"] --> B["Create GitHub Release"]
    B --> C["Trigger Workflow"]
    C --> D["Build Package"]
    D --> E["Publish to PyPI"]
    C --> F["Build Documentation"]
    F --> G["Publish Docs Version"]
    
    style A fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
```

Sources: [.github/workflows/publish.yml](), [.github/workflows/build-docs-version.yml]()

## Environment Contribution Example

When contributing a new environment to Minigrid, you'll typically follow this pattern, as shown in the ObstructedMaze class:

```mermaid
classDiagram
    MiniGridEnv <|-- RoomGrid
    RoomGrid <|-- ObstructedMazeEnv
    ObstructedMazeEnv <|-- ObstructedMaze_Full_V1
    
    class MiniGridEnv {
        +_gen_grid()
        +step()
        +reset()
    }
    
    class RoomGrid {
        +add_door()
        +add_object()
        +place_agent()
    }
    
    class ObstructedMazeEnv {
        +add_locked_door()
        +add_key()
    }
    
    class ObstructedMaze_Full_V1 {
        +__init__()
        +_gen_grid()
    }
```

This environment extends existing classes and implements specific behavior for the new environment type. Your contribution should follow a similar pattern, building on the existing hierarchy.

Sources: [minigrid/envs/obstructedmaze_v1.py]()

## Checklist for Contributions

When submitting a contribution, ensure you've addressed these key areas:

| Category | Items to Check |
|----------|---------------|
| Code | - Follows code style<br>- Properly commented<br>- No unnecessary dependencies<br>- Optimized for performance |
| Tests | - Unit tests for new functionality<br>- Tests pass locally<br>- Edge cases covered |
| Documentation | - API documentation updated<br>- Example usage provided<br>- Environment documentation if applicable |
| Compatibility | - Backward compatible where possible<br>- Dependencies specified correctly |
| Environment (if applicable) | - Registered with Gymnasium<br>- Follows environment design patterns<br>- Includes reset() and step() implementations |

Following this checklist will help ensure your contribution can be reviewed and merged efficiently.