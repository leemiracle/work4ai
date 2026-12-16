<!-- source: DeepWiki mcp.deepwiki.com · repo semitable/robotic-warehouse · page 3 Core Environment · fetched 2026-11-13 -->

# Core Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [human_play.py](human_play.py)
- [rware/__init__.py](rware/__init__.py)
- [rware/warehouse.py](rware/warehouse.py)

</details>



This document provides a detailed overview of the core environment components and architecture in the RWARE (Robotic Warehouse) multi-agent reinforcement learning framework. It focuses on the fundamental classes, structures, and dynamics that power the simulation. For detailed information about environment types and registration, see [Environment Types and Registration](#3.2), and for visualization details, see [Visualization and Rendering](#4).

## Environment Overview

The core environment of RWARE simulates a warehouse where multiple agents (robots) navigate to collect shelves, deliver them to goal locations, and return them to storage. The environment is designed to be flexible and configurable, supporting different warehouse sizes, numbers of agents, observation types, and reward mechanisms.

```mermaid
classDiagram
    class Warehouse {
        +grid: np.ndarray
        +agents: List[Agent]
        +shelfs: List[Shelf]
        +request_queue: List[Shelf]
        +goals: List[Tuple[int, int]]
        +highways: np.ndarray
        +reset()
        +step(actions)
        +render()
    }
    
    class Entity {
        +id: int
        +x: int
        +y: int
        +prev_x: int
        +prev_y: int
    }
    
    class Agent {
        +dir: Direction
        +message: np.ndarray
        +carrying_shelf: Shelf
        +req_action: Action
        +has_delivered: bool
        +req_location()
        +req_direction()
    }
    
    class Shelf {
        +collision_layers
    }
    
    class Action {
        <<enumeration>>
        NOOP
        FORWARD
        LEFT
        RIGHT
        TOGGLE_LOAD
    }
    
    class Direction {
        <<enumeration>>
        UP
        DOWN
        LEFT
        RIGHT
    }
    
    class RewardType {
        <<enumeration>>
        GLOBAL
        INDIVIDUAL
        TWO_STAGE
    }
    
    class ObservationType {
        <<enumeration>>
        DICT
        FLATTENED
        IMAGE
        IMAGE_DICT
    }
    
    Entity <|-- Agent
    Entity <|-- Shelf
    Warehouse "1" *-- "many" Agent
    Warehouse "1" *-- "many" Shelf
    Agent "0..1" -- "0..1" Shelf : carries
    Agent -- Direction
    Agent -- Action : takes
    Warehouse -- RewardType : uses
    Warehouse -- ObservationType : provides
```

Sources: [rware/warehouse.py:73-140](), [rware/warehouse.py:31-56]()

## Warehouse Environment

The `Warehouse` class is the main environment class that implements the Gymnasium interface. It manages the grid, agents, shelves, and the interactions between them.

### Grid Structure

The warehouse environment consists of a 2D grid with the following properties:

- A grid of dimensions (height, width)
- Shelves placed at specific locations
- Highway paths for agent movement
- Goal locations where requested shelves must be delivered

The grid layout can be specified in two ways:
1. Using parameters (shelf_columns, column_height, shelf_rows)
2. Using a custom string layout where 'X' represents shelves, '.' represents highways, and 'g' represents goals

```mermaid
graph TD
    subgraph "Grid Visualization"
        A["Warehouse Grid<br>(2D Array)"]
        B["Layers"]
        C["_LAYER_AGENTS (0)"]
        D["_LAYER_SHELFS (1)"]
        
        A --> B
        B --> C
        B --> D
    end
    
    subgraph "Warehouse Layout"
        E["Standard Layout"]
        F["Custom Layout"]
        
        E --> G["Layout from Parameters<br>_make_layout_from_params()"]
        F --> H["Layout from String<br>_make_layout_from_str()"]
        
        G --> I["Grid with Shelf Columns and Highways"]
        H --> J["Grid with Custom Shelf and Goal Positions"]
    end
```

Sources: [rware/warehouse.py:294-349]()

### Key Components

The primary components of the warehouse environment are:

| Component | Description |
|-----------|-------------|
| `grid` | A 3D array with layers for agents and shelves |
| `agents` | List of Agent objects representing robots |
| `shelfs` | List of Shelf objects available for pickup |
| `request_queue` | List of Shelf objects that need to be delivered |
| `goals` | List of (x, y) coordinates where shelves must be delivered |
| `highways` | Binary grid indicating highway paths |

Sources: [rware/warehouse.py:140-146](), [rware/warehouse.py:235-255]()

## Agent and Shelf Interactions

Agents and Shelves are the primary entities in the environment. Both inherit from the `Entity` class, which provides basic attributes like position and ID.

### Agents

Agents are robots that can move around the warehouse, pick up shelves, and deliver them to goal locations. Key attributes of agents include:

- Position (x, y)
- Direction (UP, DOWN, LEFT, RIGHT)
- Action (NOOP, FORWARD, LEFT, RIGHT, TOGGLE_LOAD)
- Whether they are carrying a shelf
- Whether they have delivered a shelf (for TWO_STAGE rewards)

```python
# Available actions for agents
class Action(Enum):
    NOOP = 0        # Do nothing
    FORWARD = 1     # Move forward in current direction
    LEFT = 2        # Rotate left
    RIGHT = 3       # Rotate right
    TOGGLE_LOAD = 4 # Pick up or put down a shelf
```

Sources: [rware/warehouse.py:31-36](), [rware/warehouse.py:82-93]()

### Shelves

Shelves are objects that can be picked up by agents and delivered to goal locations. Key attributes include:

- Position (x, y)
- Whether it's in the request queue

Sources: [rware/warehouse.py:128-137]()

### Movement and Collision Resolution

The environment handles complex movement and collision scenarios through a graph-based approach:

1. Each agent requests a movement action
2. The environment builds a directed graph of requested movements
3. The graph is analyzed for cycles (indicating potential collisions)
4. Conflicts are resolved by prioritizing agents in the longest paths
5. Agents whose movements can't be resolved perform a NOOP action instead

This system ensures that agents can navigate efficiently while avoiding collisions with each other and with shelves.

```mermaid
flowchart TD
    subgraph "Movement Resolution Process"
        A["Agents Request Actions"] --> B["Build Movement Graph"]
        B --> C["Find Connected Components"]
        C --> D["For Each Component"]
        D --> E["Check for Cycles"]
        
        E -->|"Cycle Found"| F["Commit Agents in Cycle"]
        E -->|"No Cycle"| G["Find Longest Path"]
        G --> H["Commit Agents in Path"]
        
        F --> I["Execute Committed Movements"]
        H --> I
        I --> J["Cancel Uncommitted Movements"]
        J --> K["Update Agent Positions"]
    end
```

Sources: [rware/warehouse.py:804-901]()

## Action and Reward System

### Action Space

The action space for each agent is discrete with the following options:
- NOOP (0): Do nothing
- FORWARD (1): Move forward in the current direction
- LEFT (2): Rotate left
- RIGHT (3): Rotate right
- TOGGLE_LOAD (4): Pick up or put down a shelf

Sources: [rware/warehouse.py:31-36]()

### Reward Types

The environment supports three reward types:

| Reward Type | Description |
|-------------|-------------|
| GLOBAL | All agents receive the same reward when any agent delivers a shelf |
| INDIVIDUAL | Only the agent that delivers a shelf receives a reward |
| TWO_STAGE | Agents receive half the reward for delivering a shelf and half for returning it |

```mermaid
flowchart LR
    A["Shelf Delivered to Goal"] --> B{"Reward Type?"}
    
    B -->|"GLOBAL"| C["All Agents: +1.0"]
    B -->|"INDIVIDUAL"| D["Delivering Agent: +1.0"]
    B -->|"TWO_STAGE"| E["Delivering Agent: +0.5"]
    
    E --> F["Shelf Returned"]
    F --> G["Delivering Agent: +0.5"]
```

Sources: [rware/warehouse.py:46-49](), [rware/warehouse.py:878-927]()

## Observation System

The environment supports multiple observation types to accommodate different learning algorithms:

### Observation Types

1. **DICT**: Dictionary-based observations with agent and sensor information
2. **FLATTENED**: A flattened vector representation for compatibility with standard RL algorithms
3. **IMAGE**: Grid-based image observations for computer vision approaches
4. **IMAGE_DICT**: Combined image and feature vector observations

### Image Layer Types

When using image-based observations, the following layers can be included:

- SHELVES: Binary layer indicating shelf positions
- REQUESTS: Binary layer indicating requested shelves
- AGENTS: Binary layer indicating agent positions
- AGENT_DIRECTION: Layer indicating agent directions
- AGENT_LOAD: Binary layer indicating agents carrying shelves
- GOALS: Binary layer indicating goal locations
- ACCESSIBLE: Binary layer indicating accessible cells

```mermaid
flowchart TD
    A["Agent State"] --> B{"ObservationType"}
    
    B -->|"DICT"| C["Dictionary Observation<br>_get_default_obs()"]
    B -->|"FLATTENED"| D["Flattened Vector<br>_use_fast_obs()"]
    B -->|"IMAGE"| E["Image Observation<br>_make_img_obs()"]
    B -->|"IMAGE_DICT"| F["Image + Features<br>_use_image_dict_obs()"]
    
    E --> G["Image Layers"]
    G --> G1["SHELVES"]
    G --> G2["REQUESTS"]
    G --> G3["AGENTS"]
    G --> G4["AGENT_DIRECTION"]
    G --> G5["AGENT_LOAD"]
    G --> G6["GOALS"]
    G --> G7["ACCESSIBLE"]
    
    C --> H["Self Information<br>(location, direction, etc.)"]
    C --> I["Sensor Information<br>(nearby agents, shelves)"]
```

Sources: [rware/warehouse.py:52-55](), [rware/warehouse.py:59-71](), [rware/warehouse.py:352-742]()

## Environment Initialization and Reset

The environment is initialized with parameters that define its size, complexity, and behavior:

| Parameter | Description |
|-----------|-------------|
| `shelf_columns` | Number of columns in the warehouse |
| `column_height` | Height of each column |
| `shelf_rows` | Number of rows in the warehouse |
| `n_agents` | Number of agents in the environment |
| `sensor_range` | Observation range for each agent |
| `request_queue_size` | Number of simultaneously requested shelves |
| `max_inactivity_steps` | Maximum steps without delivery before termination |
| `max_steps` | Maximum steps per episode |
| `reward_type` | Type of reward (GLOBAL, INDIVIDUAL, TWO_STAGE) |
| `observation_type` | Type of observation (DICT, FLATTENED, IMAGE, IMAGE_DICT) |

When the environment is reset:
1. Agents and shelves are initialized
2. Agents are placed at random locations with random directions
3. Initial shelves are added to the request queue
4. The grid is recalculated to reflect the new state

Sources: [rware/warehouse.py:146-292](), [rware/warehouse.py:757-802]()

## Environment Step Function

The step function processes agent actions and updates the environment state:

1. Actions are collected from all agents
2. A movement graph is constructed to resolve collisions
3. Agent positions and directions are updated
4. Shelf pickups and deliveries are processed
5. Rewards are calculated based on the reward type
6. The grid state is recalculated
7. New observations are generated

```mermaid
sequenceDiagram
    participant Agents as "Agents"
    participant Warehouse as "Warehouse"
    participant Grid as "Grid State"
    
    Agents->>Warehouse: submit actions
    Warehouse->>Warehouse: build movement graph
    Warehouse->>Warehouse: resolve collisions
    Warehouse->>Warehouse: update agent positions
    Warehouse->>Warehouse: process shelf pickups/deliveries
    Warehouse->>Grid: recalculate grid
    Warehouse->>Warehouse: calculate rewards
    Warehouse->>Agents: return observations, rewards, done, info
```

Sources: [rware/warehouse.py:804-946]()

## Environment Registration

The RWARE environment provides a registration system that creates multiple pre-configured environment variants:

- Different warehouse sizes (tiny, small, medium, large)
- Different numbers of agents (1-19)
- Different observation types (flattened, image, image_dict)
- Different difficulty levels (easy, normal, hard)

Each environment variant is registered with Gymnasium and can be accessed using its unique ID, such as `rware-tiny-2ag-v2` or `rware-img-medium-6ag-hard-v2`.

Sources: [rware/__init__.py:7-39](), [rware/__init__.py:42-80]()

## Human Play Interface

The environment includes a human play interface that allows users to control agents interactively using keyboard inputs. This is useful for debugging and understanding the environment dynamics.

Key bindings:
- Arrow keys: Move and rotate the current agent
- P/L: Pick up or drop a shelf
- TAB: Switch between agents
- R: Reset the environment
- H: Show help

Sources: [human_play.py:1-185]()

## Summary

The core environment of RWARE provides a flexible and realistic multi-agent warehouse simulation with:

- Configurable sizes, layouts, and parameters
- Multiple observation and reward types
- Complex movement and collision dynamics
- A comprehensive registration system for environment variants

This serves as a foundation for developing and evaluating multi-agent reinforcement learning algorithms in cooperative tasks.

---

