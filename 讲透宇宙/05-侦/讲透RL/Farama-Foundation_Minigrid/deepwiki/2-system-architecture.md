<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/Minigrid · page 2 System Architecture · fetched 2026-11-13 -->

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

