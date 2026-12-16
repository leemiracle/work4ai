# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [human_play.py](human_play.py)
- [rware/warehouse.py](rware/warehouse.py)
- [setup.py](setup.py)

</details>



The Robotic Warehouse (RWARE) environment is a multi-agent reinforcement learning simulation designed to model a warehouse where multiple robots collaborate to deliver requested goods. Inspired by real-world warehouse automation systems, RWARE provides a configurable platform for developing and benchmarking multi-agent reinforcement learning algorithms on cooperative tasks.

This page provides a high-level overview of the RWARE environment, its core components, and key features. For more specific details about the environment implementation, configuration options, or usage examples, please refer to the corresponding wiki pages.

## Core Components and Architecture

RWARE is built around several key components that work together to create a challenging multi-agent environment:

```mermaid
classDiagram
    class Warehouse {
        +grid
        +agents[]
        +shelfs[]
        +request_queue
        +goals[]
        +reset()
        +step(actions)
        +render()
        +_make_obs()
        +_recalc_grid()
    }
    
    class Agent {
        +x, y
        +dir: Direction
        +carrying_shelf
        +has_delivered
        +req_location()
        +req_direction()
    }
    
    class Shelf {
        +x, y
        +collision_layers
    }
    
    class Entity {
        +id
        +x, y
        +prev_x, prev_y
    }
    
    class Direction {
        "UP = 0"
        "DOWN = 1"
        "LEFT = 2"
        "RIGHT = 3"
    }
    
    class Action {
        "NOOP = 0"
        "FORWARD = 1"
        "LEFT = 2"
        "RIGHT = 3"
        "TOGGLE_LOAD = 4"
    }
    
    class RewardType {
        "GLOBAL = 0"
        "INDIVIDUAL = 1"
        "TWO_STAGE = 2"
    }
    
    class ObservationType {
        "DICT = 0"
        "FLATTENED = 1"
        "IMAGE = 2"
        "IMAGE_DICT = 3"
    }
    
    Warehouse "1" *-- "many" Agent
    Warehouse "1" *-- "many" Shelf
    Warehouse -- RewardType
    Warehouse -- ObservationType
    Entity <|-- Agent
    Entity <|-- Shelf
    Agent -- Direction
    Agent "0..1" -- "0..1" Shelf : carries
    Agent -- Action : takes
```

Sources: [rware/warehouse.py:31-137]()

The environment architecture follows the Gymnasium API interface, providing standardized methods for interacting with the environment:

```mermaid
sequenceDiagram
    participant Agent as "RL Agent/Human"
    participant Gym as "Gymnasium Interface"
    participant Warehouse as "Warehouse Environment"
    participant Renderer as "Rendering System"
    
    Agent->>Gym: gym.make("rware-size-Nag-v2")
    Gym->>Warehouse: Create environment
    
    Agent->>Gym: env.reset()
    Gym->>Warehouse: reset()
    Warehouse->>Warehouse: Initialize agents, shelves, request queue
    Warehouse->>Warehouse: _recalc_grid()
    Warehouse->>Agent: Initial observations, info
    
    loop Environment Steps
        Agent->>Gym: env.step(actions)
        Gym->>Warehouse: step(actions)
        Warehouse->>Warehouse: Process agent actions
        Warehouse->>Warehouse: Resolve collisions
        Warehouse->>Warehouse: Update agent/shelf positions
        Warehouse->>Warehouse: Check shelf deliveries
        Warehouse->>Warehouse: Calculate rewards
        Warehouse->>Warehouse: _recalc_grid()
        Warehouse->>Warehouse: _make_obs()
        Warehouse->>Agent: observations, rewards, done, truncated, info
        
        opt Rendering
            Agent->>Gym: env.render()
            Gym->>Warehouse: render()
            Warehouse->>Renderer: render(env)
            Renderer->>Agent: Visual output
        end
    end
    
    Agent->>Gym: env.close()
```

Sources: [rware/warehouse.py:747-961]()

## Environment Structure

The warehouse environment consists of a grid where agents (robots) can move around, pick up shelves, and deliver them to goal locations. The grid layout can be either generated automatically based on size parameters or created with a custom layout.

### Warehouse Layout

A typical warehouse has the following structure:

```
shelf
columns
    vv
----------
-XX-XX-XX-        ^
-XX-XX-XX-  Column Height
-XX-XX-XX-        v
----------
-XX----XX-   <\
-XX----XX-   <- Shelf Rows
-XX----XX-   </
----------
----GG----
```

Where:
- `X`: Shelf locations
- `G`: Goal positions where agents are rewarded for delivering requested shelves
- `-`: Highway/corridor spaces where agents can move freely

The warehouse grid is represented internally as a multi-layer array:
- Layer 0: Contains agent positions
- Layer 1: Contains shelf positions

Sources: [rware/warehouse.py:171-195](), [rware/warehouse.py:11-15]()

## Agent Actions and Dynamics

Agents in the RWARE environment have a discrete action space with 5 possible actions:

| Action | Description |
|--------|-------------|
| NOOP | Do nothing |
| FORWARD | Move forward in the current direction |
| LEFT | Turn left (rotate 90° counter-clockwise) |
| RIGHT | Turn right (rotate 90° clockwise) |
| TOGGLE_LOAD | Pick up or put down a shelf |

Sources: [rware/warehouse.py:31-36]()

### Movement and Collision Dynamics

The environment implements realistic movement dynamics:
- Agents can only move in the direction they are facing
- Agents can move under shelves when not carrying anything
- Agents carrying shelves must use corridors (highways)
- Collisions between agents are resolved using a graph-based approach that prioritizes movement flows

```mermaid
flowchart TD
    subgraph "Collision Resolution System"
        A["Create Movement Graph"] --> B["Find Weakly Connected Components"]
        B --> C["Check For Cycles in Each Component"]
        
        C --> D{"Component Has Cycle?"}
        D -->|"Yes"| E["Commit All Agents in Cycle"]
        D -->|"No"| F["Find Longest Path in Component"]
        F --> G["Commit Agents Along Longest Path"]
        
        E & G --> H["Failed Agents Perform NOOP"]
        H --> I["Update Agent and Shelf Positions"]
    end
```

Sources: [rware/warehouse.py:802-902]()

## Observation System

The RWARE environment supports multiple observation types to accommodate different learning approaches:

```mermaid
flowchart TD
    A["Agent State"] --> B{"ObservationType"}
    
    B -->|"DICT"| C["Dictionary Observation"]
    B -->|"FLATTENED"| D["Flattened Vector"]
    B -->|"IMAGE"| E["Image Observation"]
    B -->|"IMAGE_DICT"| F["Image Dictionary"]
    
    C --> G["self: agent properties"]
    C --> H["sensors: nearby entities"]
    
    E --> I["Image Layers"]
    I --> I1["SHELVES"]
    I --> I2["REQUESTS"]
    I --> I3["AGENTS"]
    I --> I4["AGENT_DIRECTION"]
    I --> I5["AGENT_LOAD"]
    I --> I6["GOALS"]
    I --> I7["ACCESSIBLE"]
    
    D --> J["1D Vector"]
    
    F --> K["image + feature vector"]
```

The observation is partially observable - each agent can only observe a limited area around it (defined by `sensor_range`).

Sources: [rware/warehouse.py:52-70](), [rware/warehouse.py:352-427](), [rware/warehouse.py:722-744]()

## Reward System

RWARE supports three different reward mechanisms to encourage different cooperative behaviors:

| Reward Type | Description |
|-------------|-------------|
| GLOBAL | All agents receive the same reward (1.0) when any agent delivers a requested shelf |
| INDIVIDUAL | Only the agent that delivers a requested shelf receives a reward (1.0) |
| TWO_STAGE | Agents receive 0.5 reward for delivering a shelf and 0.5 for returning it to a valid location |

The reward signal is sparse by design, creating a challenging exploration problem for learning algorithms.

Sources: [rware/warehouse.py:46-49](), [rware/warehouse.py:919-927]()

## Environment Variants and Configuration

RWARE provides multiple pre-configured environments with varying difficulty levels:

```mermaid
graph TD
    subgraph "Environment Variants"
        V1["rware-tiny-2ag-v2"]
        V2["rware-small-4ag-v2"]
        V3["rware-medium-6ag-v2"]
        V4["rware-large-8ag-v2"]
        
        V5["rware-tiny-2ag-easy-v2"]
        V6["rware-small-4ag-hard-v2"]
    end
    
    subgraph "Size Parameters"
        S1["tiny (10x11)"]
        S2["small (10x20)"]
        S3["medium (16x20)"]
        S4["large (16x29)"]
    end
    
    subgraph "Difficulty Parameters"
        D1["default (R = N)"]
        D2["easy (R = 2N)"]
        D3["hard (R = N/2)"]
    end
    
    V1 --> S1
    V2 --> S2
    V3 --> S3
    V4 --> S4
    
    V1 --> D1
    V5 --> D2
    V6 --> D3
```

Where:
- N = number of agents
- R = number of requested shelves

Additional parameters can be customized for more specific requirements:
- `sensor_range`: How far agents can observe (default: 1)
- `msg_bits`: Communication bits for each agent (default: 0)
- `max_steps`: Maximum episode length
- `observation_type`: Type of observation (DICT, FLATTENED, IMAGE, IMAGE_DICT)

Sources: [README.md:75-133]()

## Basic Usage

The RWARE environment can be used like any other Gymnasium environment:

```python
import gymnasium as gym
import rware

# Create the environment
env = gym.make("rware-tiny-2ag-v2")

# Reset the environment
obs, info = env.reset()

# Step through the environment
for _ in range(100):
    actions = env.action_space.sample()  # random actions
    obs, rewards, done, truncated, info = env.step(actions)
    env.render()  # visualize (optional)
    
    if done or truncated:
        break

# Close the environment
env.close()
```

For interactive exploration, the environment also provides a human play interface:

```bash
python human_play.py --env rware-tiny-2ag-v2
```

This interface allows users to directly control agents using keyboard commands, which is useful for understanding environment dynamics and debugging.

Sources: [README.md:149-198](), [human_play.py:1-185]()

## Related Pages

For more detailed information about specific aspects of the environment, please refer to the following pages:

- Installation and Setup [#2](#2)
- Core Environment Components [#3](#3)
- Visualization and Rendering [#4](#4)
- Utilities for Multi-Agent Learning [#5](#5)
- Usage Examples [#6](#6)

Sources: [README.md:17-31]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [human_play.py](human_play.py)
- [setup.py](setup.py)

</details>



This document provides a comprehensive guide to installing the Robotic Warehouse (RWARE) environment and setting it up for use in multi-agent reinforcement learning applications. For details about the core environment components after installation, see [Core Environment](#3).

## Purpose

The RWARE package provides a simulated multi-robot warehouse environment designed for reinforcement learning research. This guide will help you:

1. Install the RWARE package and its dependencies
2. Configure the environment with appropriate parameters
3. Set up the environment for basic interaction
4. Understand basic usage patterns

## Installation Options

There are two primary methods to install the RWARE environment:

### 1. Installing via PyPI

The simplest way to install RWARE is using the Python Package Index (PyPI):

```bash
pip install rware
```

This method installs the stable release version without requiring access to the source code.

### 2. Installing from Source

For development purposes or if you wish to modify the code, you can install directly from the GitHub repository:

```bash
git clone git@github.com:uoe-agents/robotic-warehouse.git
cd robotic-warehouse
pip install -e .
```

The `-e` flag installs the package in development mode, allowing you to modify the source code without needing to reinstall.

Sources: [README.md:135-147]()

## Dependencies

RWARE has the following dependencies that will be automatically installed:

```mermaid
graph TD
    RWARE["RWARE Package"]
    Numpy["numpy"]
    Gymnasium["gymnasium"]
    Pyglet["pyglet < 2"]
    Networkx["networkx"]
    
    RWARE --> Numpy
    RWARE --> Gymnasium
    RWARE --> Pyglet
    RWARE --> Networkx
```

These dependencies serve the following purposes:
- **numpy**: For numerical operations and array handling
- **gymnasium**: For the reinforcement learning environment interface
- **pyglet**: For rendering and visualization
- **networkx**: For graph operations in environment dynamics

Sources: [setup.py:24-29]()

## Environment Configuration

### Creating an Environment

After installation, you can create an RWARE environment using Gymnasium's standard interface:

```python
import gymnasium as gym
import rware  # Required import for registration

env = gym.make("rware-tiny-2ag-v2")
```

You can also use the direct form without explicitly importing `rware`:

```python
import gymnasium as gym
env = gym.make("rware:rware-tiny-2ag-v2")
```

The `rware:` prefix tells Gymnasium to automatically import the package.

Sources: [README.md:150-166]()

### Environment Naming Convention

The RWARE environment follows a specific naming convention that encodes several parameters:

```mermaid
graph LR
    EnvID["Environment ID"]
    Prefix["rware"]
    Size["Size: tiny/small/medium/large"]
    Agents["Agents: Xag (X = number)"]
    Difficulty["Difficulty: easy/hard (optional)"]
    Version["Version: v2"]
    
    EnvID --> Prefix
    EnvID --> Size
    EnvID --> Agents
    EnvID --> Difficulty
    EnvID --> Version
```

Examples:
- `rware-tiny-2ag-v2`: Tiny map with 2 agents
- `rware-small-4ag-v2`: Small map with 4 agents
- `rware-medium-6ag-hard-v2`: Medium map with 6 agents and hard difficulty

The difficulty modifier affects the number of requested shelves:
- Default: Number of shelves equals number of agents
- Easy: Number of shelves is double the number of agents
- Hard: Number of shelves is half the number of agents

Sources: [README.md:84-98]()

### Custom Parameters

You can customize environment parameters beyond the defaults by passing them to `gym.make()`:

```python
env = gym.make(
    "rware-tiny-2ag-v2", 
    sensor_range=3,     # Default is 1
    request_queue_size=6  # Default is number of agents
)
```

Other configurable parameters include:
- `sensor_range`: How far agents can sense (default: 1)
- `request_queue_size`: Number of requested shelves
- `max_steps`: Maximum episode length
- `reward_type`: Type of reward function
- `layout`: Custom warehouse layout

Sources: [README.md:99-129]()

## Basic Usage

Once you've created an environment, you can interact with it using standard Gymnasium functions:

```mermaid
sequenceDiagram
    participant User as User Code
    participant Gym as Gymnasium
    participant RWARE as RWARE Environment
    
    User->>Gym: gym.make("rware-tiny-2ag-v2")
    Gym->>RWARE: Create environment instance
    Gym->>User: Return environment
    
    User->>RWARE: env.reset()
    RWARE->>User: observations, info
    
    loop Episode Steps
        User->>RWARE: env.step(actions)
        RWARE->>User: observations, rewards, done, truncated, info
        
        User->>RWARE: env.render()
        RWARE->>User: visualization
    end
    
    User->>RWARE: env.close()
```

### Accessing Environment Properties

The environment exposes several properties that provide information about its structure:

```python
# Number of agents
n_agents = env.n_agents  # e.g., 2

# Action space (tuple of Discrete spaces)
action_space = env.action_space  # e.g., Tuple(Discrete(5), Discrete(5))

# Observation space (tuple of Box spaces)
observation_space = env.observation_space  # e.g., Tuple(Box(...), Box(...))
```

Sources: [README.md:167-173]()

### Interaction Loop

A typical interaction loop with the environment looks like this:

```python
# Reset the environment to get initial observations
observations, info = env.reset()

done = False
truncated = False
while not (done or truncated):
    # Select actions (example: random)
    actions = env.action_space.sample()
    
    # Step through the environment
    next_observations, rewards, done, truncated, info = env.step(actions)
    
    # Update observations
    observations = next_observations
    
    # Optionally render the environment
    env.render()

# Close the environment when done
env.close()
```

Key points to note:
- `observations` is a tuple containing one observation per agent
- `rewards` is a list with one reward per agent
- `done` is a single boolean indicating episode termination
- `truncated` indicates if episode was cut short (e.g., by reaching max steps)
- `info` is a dictionary with additional information

Sources: [README.md:174-197]()

## Human Play Interface

RWARE provides a script to interactively play and explore the environment, which is useful for understanding environment dynamics and debugging.

### Running the Human Play Script

You can run the human play interface by executing the `human_play.py` script:

```bash
python human_play.py --env rware-tiny-2ag-v2
```

Optional arguments:
- `--env`: Environment name (default: "rware-tiny-2ag-v2")
- `--max_steps`: Maximum steps per episode (default: 500)
- `--display_info`: Display agent info at each step

Sources: [human_play.py:1-44](), [README.md:200-208]()

### Controls

The human play interface supports the following controls:

| Key | Action |
|-----|--------|
| Up Arrow | Move current agent forward |
| Left/Right Arrow | Rotate current agent left/right |
| P/L | Pickup/drop shelf |
| SPACE | Do nothing (NOOP) |
| TAB | Change the current agent |
| R | Reset the environment |
| H | Show help |
| D | Toggle display of agent info |
| ESC | Exit |

This interface allows you to control one agent at a time and observe how the environment responds to different actions.

Sources: [human_play.py:5-15](), [README.md:211-220]()

### Agent-Environment Interaction Diagram

```mermaid
flowchart TD
    subgraph "Human Play Interface"
        KeyPress["Key Press Events"]
        ActionSelection["Action Selection"]
        AgentSelection["Agent Selection"]
        EnvReset["Environment Reset"]
        InfoDisplay["Information Display"]
    end
    
    subgraph "RWARE Environment"
        WarehouseEnv["Warehouse Environment"]
        Renderer["Environment Renderer"]
        AgentState["Agent State"]
        RewardCalc["Reward Calculation"]
    end
    
    KeyPress --> ActionSelection
    KeyPress --> AgentSelection
    KeyPress --> EnvReset
    KeyPress --> InfoDisplay
    
    ActionSelection --> WarehouseEnv
    WarehouseEnv --> RewardCalc
    WarehouseEnv --> AgentState
    WarehouseEnv --> Renderer
    AgentState --> InfoDisplay
    RewardCalc --> InfoDisplay
    Renderer --> Human["Human User"]
    Human --> KeyPress
```

This diagram illustrates the interaction between a human user and the RWARE environment through the human play interface.

Sources: [human_play.py:47-179]()

## Troubleshooting

### Common Installation Issues

1. **Pyglet Version Conflicts**: RWARE requires `pyglet < 2`. If you encounter rendering issues, check your pyglet version with `pip show pyglet` and downgrade if necessary.

2. **Gymnasium API Changes**: As noted in the README, RWARE has been updated to use the new Gymnasium API. If you're using code written for older versions, you'll need to update:
   - Old: `obss = env.reset()` → New: `obss, info = env.reset()`
   - Old: `obss, rewards, dones, info = env.step(actions)` → New: `obss, rewards, done, truncated, info = env.step(actions)`

Sources: [README.md:9-14]()

### Environment Verification

To verify your installation works correctly, you can run this simple test:

```python
import gymnasium as gym
import rware

# Create environment
env = gym.make("rware-tiny-2ag-v2")

# Reset and take one step
observations, info = env.reset()
next_observations, rewards, done, truncated, info = env.step(env.action_space.sample())

# Render to verify visualization works
env.render()

# Close environment
env.close()

print("Installation successful!")
```

If this runs without errors, your RWARE installation is working correctly.

## Next Steps

After completing the installation and basic setup, you may want to explore:

1. The [Core Environment](#3) for details about the warehouse environment components
2. [Environment Types and Registration](#3.2) to understand the different environment configurations
3. [Observation Space](#3.5) for details about the different observation types
4. [Usage Examples](#6) for more comprehensive usage examples

---

# Page: Core Environment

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

# Page: Warehouse Environment

# Warehouse Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rware/warehouse.py](rware/warehouse.py)
- [tests/test_env.py](tests/test_env.py)

</details>



This document provides a detailed explanation of the Warehouse environment class, which is the core component of the Robotic Warehouse (RWARE) codebase. The Warehouse class simulates a grid-based warehouse where multiple agents navigate, collect shelves, and deliver them to goal locations.

For information about how different environment variants are registered, see [Environment Types and Registration](#3.2). For details about agent movement and shelf interactions, see [Agent and Shelf Interactions](#3.3).

## 1. Overview

The Warehouse environment is a multi-agent reinforcement learning environment that simulates a warehouse with robots navigating through a grid to pick up shelves and deliver them to designated goal locations. The environment provides different observation types, reward systems, and configurable parameters for various research scenarios.

```mermaid
classDiagram
    class Warehouse {
        +grid
        +agents[]
        +shelfs[]
        +request_queue
        +goals[]
        +reset()
        +step(actions)
        +render()
        +_make_obs()
        +_recalc_grid()
    }
    
    class Entity {
        +id
        +x, y
        +prev_x, prev_y
    }
    
    class Agent {
        +dir: Direction
        +carrying_shelf
        +has_delivered
        +req_action
        +message
        +req_location()
        +req_direction()
    }
    
    class Shelf {
        +in_requested_queue
    }
    
    class Direction {
        <<enumeration>>
        UP
        DOWN
        LEFT
        RIGHT
    }
    
    class Action {
        <<enumeration>>
        NOOP
        FORWARD
        LEFT
        RIGHT
        TOGGLE_LOAD
    }
    
    Warehouse "1" *-- "many" Agent
    Warehouse "1" *-- "many" Shelf
    Entity <|-- Agent
    Entity <|-- Shelf
    Agent -- Direction
    Agent "0..1" -- "0..1" Shelf : carries
    Agent -- Action : takes
```

Sources: [rware/warehouse.py:73-139](), [rware/warehouse.py:140-145]()

## 2. Environment Configuration

The Warehouse environment can be configured with various parameters to adjust the complexity and characteristics of the simulation.

### 2.1 Grid Structure

The warehouse grid consists of:
- Shelves arranged in columns and rows
- Highways (corridors) between shelves for agent movement
- Goal positions where shelves need to be delivered

The grid can be generated automatically based on parameters or defined using a custom layout string.

```mermaid
graph TD
    subgraph "Warehouse Grid Structure"
        A["Grid"] --> B["Shelf Locations"]
        A --> C["Highways"]
        A --> D["Goal Locations"]
        
        E["_LAYER_AGENTS (0)"] --> A
        F["_LAYER_SHELFS (1)"] --> A
    end
    
    subgraph "Default Layout"
        G["shelf_columns"] --> H["Width = (2+1)*shelf_columns+1"]
        I["column_height"] --> J["Height = (column_height+1)*shelf_rows+2"]
        K["shelf_rows"] --> J
    end
    
    subgraph "Custom Layout"
        L["layout string"] --> M["X: Shelf location"]
        L --> N[".: Highway"]
        L --> O["g: Goal location"]
    end
```

Sources: [rware/warehouse.py:294-327](), [rware/warehouse.py:328-350]()

### 2.2 Configuration Parameters

The Warehouse constructor accepts the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `shelf_columns` | int | Number of columns in the warehouse |
| `column_height` | int | Column height in the warehouse |
| `shelf_rows` | int | Number of rows in the warehouse |
| `n_agents` | int | Number of agents in the environment |
| `msg_bits` | int | Number of bits for communication between agents |
| `sensor_range` | int | Range of agent observations (in cells) |
| `request_queue_size` | int | Number of shelves simultaneously requested |
| `max_inactivity_steps` | Optional[int] | Episode ends after this many steps without delivery |
| `max_steps` | Optional[int] | Maximum number of steps per episode |
| `reward_type` | RewardType | How rewards are distributed (GLOBAL, INDIVIDUAL, TWO_STAGE) |
| `layout` | Optional[str] | Custom warehouse layout (optional) |
| `observation_type` | ObservationType | Type of observations (DICT, FLATTENED, IMAGE, IMAGE_DICT) |
| `image_observation_layers` | List[ImageLayer] | Layers to include in image observations |
| `image_observation_directional` | bool | Whether image observations should be rotated to agent's perspective |
| `normalised_coordinates` | bool | Whether coordinates should be normalized with respect to grid size |
| `render_mode` | str | Rendering mode ("human", "rgb_array") |

Sources: [rware/warehouse.py:146-233]()

## 3. Entities

The environment contains two main types of entities: Agents and Shelves.

### 3.1 Entity Base Class

The `Entity` class is the base class for both `Agent` and `Shelf` entities. It provides basic properties such as position and identity.

```python
class Entity:
    def __init__(self, id_: int, x: int, y: int):
        self.id = id_
        self.prev_x = None
        self.prev_y = None
        self.x = x
        self.y = y
```

Sources: [rware/warehouse.py:73-80]()

### 3.2 Agents

Agents are the active entities in the warehouse that can navigate the grid, pick up shelves, and deliver them to goal locations.

```python
class Agent(Entity):
    def __init__(self, x: int, y: int, dir_: Direction, msg_bits: int):
        # ... initialization ...
        self.dir = dir_  # Current direction the agent is facing
        self.message = np.zeros(msg_bits)  # Communication message
        self.req_action: Optional[Action] = None  # Requested action
        self.carrying_shelf: Optional[Shelf] = None  # Currently carried shelf
        self.canceled_action = None
        self.has_delivered = False  # Whether the agent has delivered a shelf
```

Key methods:
- `req_location(grid_size)`: Returns the location the agent would move to if it takes the requested action
- `req_direction()`: Returns the direction the agent would face after taking the requested action

Sources: [rware/warehouse.py:82-126]()

### 3.3 Shelves

Shelves are the passive entities that agents need to collect and deliver to goal locations.

```python
class Shelf(Entity):
    def __init__(self, x, y):
        # ... initialization ...
```

Shelves are stored in the environment's `shelfs` list, and a subset of them is in the `request_queue`, which represents the shelves that need to be delivered to goal locations.

Sources: [rware/warehouse.py:128-138]()

## 4. Environment Dynamics

### 4.1 State Representation

The environment state is represented by a 3D grid with two layers:
- `_LAYER_AGENTS` (0): Contains agent IDs at their respective positions
- `_LAYER_SHELFS` (1): Contains shelf IDs at their respective positions

```mermaid
graph TB
    subgraph "Environment State"
        A["Grid (3D array)"]
        B["_LAYER_AGENTS (0)"] --> A
        C["_LAYER_SHELFS (1)"] --> A
    end
    
    subgraph "Important Lists"
        D["agents: List[Agent]"]
        E["shelfs: List[Shelf]"]
        F["request_queue: List[Shelf]"]
        G["goals: List[Tuple[int, int]]"]
    end
    
    subgraph "Helper Maps"
        H["highways: 2D binary array"]
    end
    
    D --> A
    E --> A
    F --> A
```

The state is updated in the `_recalc_grid()` method, which is called after agents move or the environment is reset.

Sources: [rware/warehouse.py:749-756]()

### 4.2 Actions

Agents can perform the following actions:

| Action | Description |
|--------|-------------|
| `NOOP` | No operation |
| `FORWARD` | Move one step forward in the current direction |
| `LEFT` | Turn left (90 degrees counter-clockwise) |
| `RIGHT` | Turn right (90 degrees clockwise) |
| `TOGGLE_LOAD` | Pick up or put down a shelf |

Sources: [rware/warehouse.py:31-36]()

### 4.3 Environment Steps

The environment step function processes agent actions, updates the environment state, and returns observations, rewards, and other information.

```mermaid
flowchart TD
    A["step(actions)"] --> B["Process agent actions"]
    B --> C["Resolve movement conflicts"]
    C --> D["Update agent positions"]
    D --> E["Update shelf positions"]
    E --> F["Check shelf deliveries"]
    F --> G["Calculate rewards"]
    G --> H["Update inactivity counter"]
    H --> I["Check termination conditions"]
    I --> J["Generate new observations"]
    J --> K["Return obs, rewards, done, truncated, info"]
```

The key steps in the process are:

1. Assign requested actions to agents
2. Resolve movement conflicts using a directed graph
3. Execute the resolved actions
4. Update agent and shelf positions
5. Check for successful shelf deliveries
6. Calculate rewards
7. Check termination conditions
8. Generate new observations

Sources: [rware/warehouse.py:804-946]()

### 4.4 Movement Conflict Resolution

The environment uses a graph-based approach to resolve movement conflicts:

1. Create a directed graph where nodes are positions and edges represent agent movements
2. Find weakly connected components in the graph
3. For each component, find cycles or longest paths to determine which agents can move
4. Agents that cannot move safely have their FORWARD action changed to NOOP

This ensures that agents don't collide and prevents deadlocks.

Sources: [rware/warehouse.py:822-876]()

## 5. Observations

The Warehouse environment supports four observation types:

### 5.1 Observation Types

| Type | Description |
|------|-------------|
| `DICT` | Dictionary with self information and sensor readings |
| `FLATTENED` | Flattened vector representation of the dictionary observation |
| `IMAGE` | Image-like representation of the environment from agent's perspective |
| `IMAGE_DICT` | Combination of image representation and feature vector |

Sources: [rware/warehouse.py:52-56]()

### 5.2 Dictionary Observation Structure

Dictionary observations contain:

```
{
  "self": {
    "location": [x, y],
    "carrying_shelf": [0/1],
    "direction": 0-3,
    "on_highway": [0/1]
  },
  "sensors": [
    {
      "has_agent": [0/1],
      "direction": 0-3,
      "local_message": [msg_bits],
      "has_shelf": [0/1],
      "shelf_requested": [0/1]
    },
    ...  # One entry for each cell in sensor range
  ]
}
```

Sources: [rware/warehouse.py:429-503](), [rware/warehouse.py:598-719]()

### 5.3 Image Observation Structure

Image observations consist of multiple layers, each representing different aspects of the environment:

```mermaid
graph TD
    subgraph "Image Observation Layers"
        A["SHELVES"] --> B["Binary layer indicating shelves"]
        C["REQUESTS"] --> D["Binary layer indicating requested shelves"]
        E["AGENTS"] --> F["Binary layer indicating agents"]
        G["AGENT_DIRECTION"] --> H["Layer indicating agent directions"]
        I["AGENT_LOAD"] --> J["Binary layer indicating agents with load"]
        K["GOALS"] --> L["Binary layer indicating goal locations"]
        M["ACCESSIBLE"] --> N["Binary layer indicating accessible cells"]
    end
```

The image size is `(1 + 2 * sensor_range, 1 + 2 * sensor_range)` centered on the agent's position. If `image_observation_directional` is True, the image is rotated to align with the agent's direction.

Sources: [rware/warehouse.py:59-71](), [rware/warehouse.py:352-395](), [rware/warehouse.py:527-596]()

## 6. Rewards

The environment supports three reward types:

| Type | Description |
|------|-------------|
| `GLOBAL` | All agents receive the same reward when any shelf is delivered |
| `INDIVIDUAL` | Only the agent that delivers a shelf receives a reward |
| `TWO_STAGE` | Agents receive half the reward when they deliver a shelf and half when they return from the goal |

```mermaid
flowchart TD
    A["Shelf delivered to goal?"] -->|Yes| B["Determine reward type"]
    B -->|GLOBAL| C["All agents get reward of 1.0"]
    B -->|INDIVIDUAL| D["Agent that delivered gets reward of 1.0"]
    B -->|TWO_STAGE| E["Agent that delivered gets reward of 0.5\nand marked as has_delivered=True"]
    A -->|No| F["No reward"]
    
    G["Agent with has_delivered=True\ndrops shelf at non-highway location?"] -->|Yes, and TWO_STAGE reward| H["Agent gets additional reward of 0.5"]
```

Sources: [rware/warehouse.py:46-49](), [rware/warehouse.py:878-927]()

## 7. Episode Termination

Episodes can terminate under two conditions:

1. **Inactivity**: If no shelf is delivered for `max_inactivity_steps`
2. **Time limit**: If the episode reaches `max_steps`

```python
if (
    self.max_inactivity_steps
    and self._cur_inactive_steps >= self.max_inactivity_steps
) or (self.max_steps and self._cur_steps >= self.max_steps):
    done = True
else:
    done = False
```

Sources: [rware/warehouse.py:934-941]()

## 8. Environment Initialization and Reset

### 8.1 Initialization

When the Warehouse environment is created, it:
1. Creates the grid layout (either from parameters or custom layout)
2. Sets up action and observation spaces
3. Initializes internal data structures

### 8.2 Environment Reset

When `reset()` is called, the environment:
1. Resets counters
2. Creates shelves at non-highway locations
3. Randomly places agents on the grid
4. Randomly selects shelves for the request queue
5. Recalculates the grid
6. Returns initial observations

```python
def reset(self, seed=None, options=None):
    # Reset counters
    Shelf.counter = 0
    Agent.counter = 0
    self._cur_inactive_steps = 0
    self._cur_steps = 0
    
    # Make shelves at non-highway locations
    # Spawn agents at random locations
    # Set up request queue
    # Recalculate grid
    
    return tuple([self._make_obs(agent) for agent in self.agents]), self._get_info()
```

Sources: [rware/warehouse.py:757-802]()

## 9. Example Usage

Here's a simple example of how to create and use the Warehouse environment:

```python
from rware.warehouse import Warehouse, RewardType, ObservationType

# Create a warehouse environment
env = Warehouse(
    shelf_columns=3,        # 3 columns of shelves
    column_height=8,        # Height of each column
    shelf_rows=3,           # 3 rows of shelves
    n_agents=4,             # 4 agents
    msg_bits=0,             # No communication
    sensor_range=1,         # Agents can observe 1 cell in each direction
    request_queue_size=5,   # 5 shelves requested at a time
    max_inactivity_steps=100,  # Episode ends after 100 steps without delivery
    max_steps=500,          # Episode ends after 500 steps
    reward_type=RewardType.GLOBAL,  # Global reward
    observation_type=ObservationType.FLATTENED  # Flattened observations
)

# Reset environment
observations, info = env.reset()

# Step through the environment
for _ in range(500):
    actions = env.action_space.sample()  # Random actions
    observations, rewards, done, truncated, info = env.step(actions)
    env.render()  # Visualize the environment
    
    if done or truncated:
        observations, info = env.reset()

env.close()
```

Sources: [rware/warehouse.py:1043-1054]()

## 10. Testing

The Warehouse environment has comprehensive test coverage to ensure correct functionality:

- Grid size and layout generation
- Action and observation space verification
- Reward calculation
- Inactivity and maximum step termination
- Observation consistency
- Reproducibility with fixed seeds

The tests ensure that the environment behaves as expected under various configurations.

Sources: [tests/test_env.py:42-69](), [tests/test_env.py:71-146](), [tests/test_env.py:149-333](), [tests/test_env.py:336-403]()

---

# Page: Environment Types and Registration

# Environment Types and Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [human_play.py](human_play.py)
- [rware/__init__.py](rware/__init__.py)

</details>



## Overview

This page documents the different environment configurations available in the RWARE (Robotic Warehouse) package and how they are registered with the Gymnasium framework. The RWARE environment offers extensive configurability through various parameters such as warehouse size, agent count, difficulty level, observation types, and more. 

For information about the core Warehouse environment implementation, see [Warehouse Environment](#3.1). For details on how observations are structured and configured, see [Observation Space](#3.5).

## Environment Naming Scheme

RWARE uses a consistent naming scheme for its registered environments, making it easy to select environments with specific configurations.

```mermaid
flowchart LR
    subgraph "Environment ID Structure"
        direction TB
        id1["rware"] --> id2["size"] --> id3["agents"] --> id4["difficulty"] --> id5["version"]
        id1 --- prefix["Prefix"]
        id2 --- size["tiny/small/medium/large"]
        id3 --- agents["XagX = X agents"]
        id4 --- diff["optional: -easy/-hard"]
        id5 --- ver["v2"]
    end
```

The naming convention follows this pattern: `rware-<size>-<agents>ag<difficulty>-v2`

For example:
- `rware-tiny-2ag-v2`: Tiny warehouse with 2 agents at normal difficulty
- `rware-small-4ag-v2`: Small warehouse with 4 agents at normal difficulty
- `rware-medium-6ag-hard-v2`: Medium warehouse with 6 agents at hard difficulty

For environments with specialized observation types (like image-based observations), additional prefixes are added:
- `rware-img-small-4ag-v2`: Image-based observations
- `rware-imgdict-medium-3ag-v2`: Image dictionary observations

Sources: [rware/__init__.py:1-39](). [README.md:85-98]().

## Warehouse Sizes and Difficulty Levels

RWARE environments come in four predefined sizes and three difficulty levels.

### Sizes

Each size specifies the number of shelf rows and columns in the warehouse layout:

| Size   | Shelf Rows | Shelf Columns | Description                   |
|--------|------------|---------------|-------------------------------|
| tiny   | 1          | 3             | Smallest warehouse (10x11)    |
| small  | 2          | 3             | Small warehouse (10x20)       |
| medium | 2          | 5             | Medium warehouse (16x20)      |
| large  | 3          | 5             | Largest warehouse (16x29)     |

### Difficulty Levels

Difficulty affects the number of requested shelves:

| Difficulty | Modifier | Request Queue Size | Description                                |
|------------|----------|-------------------|--------------------------------------------|
| easy       | 2        | 2N                | Twice as many requested shelves as agents  |
| normal     | 1        | N                 | Same number of requested shelves as agents |
| hard       | 0.5      | N/2               | Half as many requested shelves as agents   |

Where N is the number of agents. Fewer requested shelves (hard difficulty) makes the task more challenging due to reward sparsity.

Sources: [rware/__init__.py:7-14](). [README.md:75-82]().

## Registration Process

The environment registration process in RWARE uses three main registration functions:

```mermaid
flowchart TD
    subgraph "Registration System"
        direction TB
        params["Environment Parameters"] --> combinations["Parameter Combinations"]
        combinations --> registration["Registration Functions"]
        
        registration --> default["Default Registration"]
        registration --> image["image_registration()"]
        registration --> full["full_registration()"]
        
        default --> gym["Gymnasium Registry"]
        image --> gym
        full --> gym
        
        gym --> instantiation["gym.make(environment_id)"]
    end
```

1. **Default Registration** (Always executed)
   - Registers standard environments with variations in size, agent count, and difficulty
   - Uses `ObservationType.FLATTENED` for observations
   - Sensor range fixed at 1
   - Creates environment IDs like `rware-tiny-2ag-v2`

2. **Image Registration** (Optional)
   - Registers environments with image-based observations
   - Adds options for directional observations
   - Creates environment IDs like `rware-img-tiny-2ag-v2`

3. **Full Registration** (Optional)
   - Registers a comprehensive set of environment variations
   - Includes all combinations of parameters (sizes, difficulties, observation types, sensor ranges)
   - Allows for custom column heights and reward types
   - Creates more detailed environment IDs like `rware-img-3s-tiny-8h-2ag-easy-v2`

Sources: [rware/__init__.py:16-176]().

## Registry Implementation

The environment registration is implemented in `rware/__init__.py` using Python's `itertools.product` to generate all possible parameter combinations. Each combination is then registered with Gymnasium using `register()`.

Here's an example of how the basic registration works:

```python
# For each combination of size, difficulty, and agent count
for size, diff, agents in _perms:
    register(
        id=f"rware-{size}-{agents}ag{diff}-v2",
        entry_point="rware.warehouse:Warehouse",
        kwargs={
            "column_height": 8,
            "shelf_rows": _sizes[size][0],
            "shelf_columns": _sizes[size][1],
            "n_agents": agents,
            "request_queue_size": int(agents * _difficulty[diff]),
            # ... other parameters ...
        },
    )
```

This approach ensures that users can easily access predefined environment configurations without having to specify all parameters manually.

Sources: [rware/__init__.py:22-39]().

## Observation Types

RWARE supports multiple observation types, which can be specified when registering environments:

```mermaid
flowchart TD
    subgraph "Observation Types"
        direction LR
        obs["ObservationType"] --> flattened["FLATTENED: Default vector representation"]
        obs --> image["IMAGE: Grid-based image representation"]
        obs --> imagedict["IMAGE_DICT: Combined image and vector features"]
        obs --> dict["DICT: Dictionary with agent state and sensor readings"]
    end
```

| Observation Type | Description | Environment ID Example |
|------------------|-------------|------------------------|
| FLATTENED        | Default vector observation | `rware-tiny-2ag-v2` |
| IMAGE            | Grid-based image representation | `rware-img-tiny-2ag-v2` |
| IMAGE_DICT       | Combined image and vector features | `rware-imgdict-tiny-2ag-v2` |
| DICT             | Dictionary of agent state and sensor readings | (Only available through custom creation) |

For image-based observations, an additional parameter controls whether the observations are directional (`-Nd` suffix indicates non-directional observations).

Sources: [rware/__init__.py:42-80](). [README.md:56-61]().

## Additional Parameters

Beyond the basic parameters exposed in environment IDs, RWARE environments support several additional parameters:

### Sensor Range

The sensor range defines how far agents can observe in the environment:

```python
# Default is 1 (3x3 grid centered on agent)
env = gym.make("rware-tiny-2ag-v2", sensor_range=3)  # 7x7 grid centered on agent
```

In full registration, this is specified in the environment ID with a suffix like `-3s` for a sensor range of 3.

### Reward Types

RWARE supports three reward types:

| Reward Type | Description |
|-------------|-------------|
| INDIVIDUAL  | Each agent receives rewards for its own actions (default) |
| GLOBAL      | All agents receive the same reward based on team performance |
| TWO_STAGE   | Combined individual and global rewards |

In full registration, this is specified in the environment ID with a suffix like `-indiv`, `-global`, or `-twostage`.

Sources: [rware/__init__.py:129-133](). [README.md:72-73]().

## Custom Environment Creation

While predefined environments cover many use cases, custom environments can be created by passing additional parameters to `gym.make()`:

```python
import gymnasium as gym
import rware

# Create environment with custom parameters
env = gym.make(
    "rware-tiny-2ag-v2",  # Base environment
    sensor_range=3,        # Increase sensor range
    request_queue_size=6,  # Custom request queue size
    max_steps=1000,        # Longer episodes
)
```

### Custom Layout

Users can also define a custom warehouse layout:

```python
layout = """
.......
...x...
..x.x..
.x...x.
..x.x..
...x...
.g...g.
"""
env = gym.make("rware-tiny-2ag-v2", layout=layout)
```

Where:
- `x` represents shelf locations
- `g` represents goal locations
- `.` represents empty spaces

Sources: [README.md:101-129]().

## Using Registered Environments

Once registered, environments can be created using the standard Gymnasium interface:

```python
import gymnasium as gym
import rware

# Create environment
env = gym.make("rware-tiny-2ag-v2")

# Get environment info
n_agents = env.n_agents
action_space = env.action_space
observation_space = env.observation_space

# Interact with environment
observations, info = env.reset()
actions = env.action_space.sample()
observations, rewards, done, truncated, info = env.step(actions)
```

Sources: [README.md:152-197]().

---

# Page: Agent and Shelf Interactions

# Agent and Shelf Interactions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rware/warehouse.py](rware/warehouse.py)
- [tests/test_movement.py](tests/test_movement.py)

</details>



This document explains how agents (robots) move and interact with shelves within the RWARE (Robotic Warehouse) environment. It covers agent movement mechanics, shelf handling operations, and how the environment resolves movement conflicts and collisions.

For information about reward mechanisms when agents deliver shelves to goal locations, see [Reward System](#3.4). For details about the environment's observation space, see [Observation Space](#3.5).

## 1. Agent and Shelf Basics

The RWARE environment simulates a multi-agent warehouse setting where robots (agents) navigate a grid world to pick up, transport, and deliver shelves to designated goal locations.

```mermaid
classDiagram
    class Agent {
        +x, y: int
        +dir: Direction
        +carrying_shelf: Shelf
        +has_delivered: bool
        +req_action: Action
        +collision_layers
        +req_location()
        +req_direction()
    }
    
    class Shelf {
        +x, y: int
        +in_request_queue: bool
        +collision_layers
    }
    
    class Direction {
        <<enum>>
        UP = 0
        DOWN = 1
        LEFT = 2
        RIGHT = 3
    }
    
    class Action {
        <<enum>>
        NOOP = 0
        FORWARD = 1
        LEFT = 2
        RIGHT = 3
        TOGGLE_LOAD = 4
    }
    
    Agent "0..1" -- "0..1" Shelf : carries
    Agent -- Direction : has
    Agent -- Action : performs
```

Sources: [rware/warehouse.py:31-137]()

Both agents and shelves are positioned on a grid and have collision properties. Agents can face in one of four directions and perform five possible actions. The `carrying_shelf` attribute establishes a link between an agent and a shelf when the agent picks it up.

## 2. Agent Movement

Agents can move around the warehouse according to their facing direction. Movement is governed by the `Action` enumeration, collision rules, and the environment's grid boundaries.

### 2.1 Basic Movement

When an agent takes the `FORWARD` action, it attempts to move one cell in its current facing direction. The target location is calculated by the `req_location` method:

```mermaid
flowchart TD
    A["Agent at (x,y)"] --> B{"Direction?"}
    B -->|"UP"| C["Move to (x, y-1)"]
    B -->|"DOWN"| D["Move to (x, y+1)"]
    B -->|"LEFT"| E["Move to (x-1, y)"]
    B -->|"RIGHT"| F["Move to (x+1, y)"]
    C & D & E & F --> G["Check grid boundaries"]
    G --> H["Final target location"]
```

Sources: [rware/warehouse.py:102-116](), [tests/test_movement.py:50-99]()

Movements are constrained by the grid boundaries. If an agent attempts to move beyond the grid's edge, it remains in place.

### 2.2 Directional Control

Agents can change their facing direction using `LEFT` and `RIGHT` actions:

```mermaid
flowchart LR
    UP["Direction.UP"] -->|"RIGHT"| RIGHT["Direction.RIGHT"]
    RIGHT -->|"RIGHT"| DOWN["Direction.DOWN"]
    DOWN -->|"RIGHT"| LEFT["Direction.LEFT"]
    LEFT -->|"RIGHT"| UP
    
    UP2["Direction.UP"] -->|"LEFT"| LEFT2["Direction.LEFT"]
    LEFT2 -->|"LEFT"| DOWN2["Direction.DOWN"]
    DOWN2 -->|"LEFT"| RIGHT2["Direction.RIGHT"]
    RIGHT2 -->|"LEFT"| UP2
```

Sources: [rware/warehouse.py:118-125](), [tests/test_movement.py:389-498]()

The `req_direction` method implements this rotation logic, using a wrapped list of directions to handle the circular nature of direction changes.

## 3. Agent-Shelf Interactions

Agents can pick up, carry, and put down shelves using the `TOGGLE_LOAD` action.

### 3.1 Picking Up Shelves

When an agent is at the same position as a shelf and performs the `TOGGLE_LOAD` action, it picks up the shelf if it's not already carrying one:

```mermaid
sequenceDiagram
    participant A as Agent
    participant W as Warehouse
    participant S as Shelf
    
    A->>W: Perform TOGGLE_LOAD at (x,y)
    W->>W: Check if shelf exists at (x,y)
    W->>W: Check if agent is not carrying a shelf
    W->>A: Set carrying_shelf to shelf
    W->>S: Link shelf to agent
```

Sources: [rware/warehouse.py:889-893](), [tests/test_movement.py:565-598]()

### 3.2 Carrying Shelves

When an agent is carrying a shelf, the shelf moves along with the agent:

```mermaid
sequenceDiagram
    participant A as Agent
    participant S as Shelf
    participant W as Warehouse
    
    A->>W: Perform FORWARD action
    W->>A: Move to new position (x',y')
    W->>W: Check if agent is carrying a shelf
    W->>S: Update shelf position to (x',y')
    W->>W: Recalculate grid state
```

Sources: [rware/warehouse.py:884-886](), [tests/test_movement.py:502-562]()

### 3.3 Putting Down Shelves

Agents can put down shelves by performing the `TOGGLE_LOAD` action while carrying a shelf. However, shelves can only be placed on non-highway cells:

```mermaid
sequenceDiagram
    participant A as Agent
    participant W as Warehouse
    
    A->>W: Perform TOGGLE_LOAD while carrying shelf
    W->>W: Check if current cell is not a highway
    W-->>A: If not highway, set carrying_shelf to None
    Note over W,A: Agent can now move freely without the shelf
```

Sources: [rware/warehouse.py:893-899](), [tests/test_movement.py:599-620]()

## 4. Collision Resolution

The RWARE environment implements a sophisticated collision resolution system that handles various complex movement scenarios.

### 4.1 Collision Types

Several types of collisions can occur in the environment:

1. **Static Obstacles**: Agents colliding with walls or grid boundaries
2. **Agent-Agent Collisions**: Agents attempting to move to the same location
3. **Head-on Collisions**: Agents moving in opposite directions toward each other
4. **Chain Movements**: Multiple agents moving in sequence
5. **Circular Movements**: Agents forming a cycle of movement

Sources: [tests/test_movement.py:116-165](), [tests/test_movement.py:168-246]()

### 4.2 Graph-Based Collision Resolution

The environment uses a directed graph representation to resolve movement conflicts:

```mermaid
flowchart TD
    A["Create DiGraph G"] --> B["For each agent, add edge from current to target position"]
    B --> C["Identify weakly connected components"]
    C --> D["For each component, find cycles or longest paths"]
    D --> E["Commit successful movements"]
    E --> F["Failed agents perform NOOP instead"]
    
    subgraph "Cycle Detection"
    G["Find cycle in component"] --> H["Commit all agents in cycle"]
    end
    
    subgraph "Path Resolution"
    I["Find longest path in DAG"] --> J["Commit all agents in path"]
    end
    
    D --> G
    D --> I
```

Sources: [rware/warehouse.py:823-876]()

When agents request movements, the environment:

1. Creates a directed graph where nodes are positions and edges represent movement requests
2. Identifies weakly connected components in the graph
3. For each component, tries to find cycles (circular movements)
4. If there are no cycles, finds the longest path in the directed acyclic graph (DAG)
5. Commits the movements of agents in identified cycles or longest paths
6. Failed movements (agents not committed) are converted to NOOP actions

This approach elegantly handles complex scenarios like chain movements and circular rotations.

### 4.3 Movement Priorities and Constraints

Several rules govern movement priority:

1. An agent carrying a shelf cannot move to a location occupied by another shelf
2. Two agents cannot occupy the same position
3. In case of head-on collisions, neither agent moves
4. Chain movements succeed when there's no blocking condition at the end of the chain

Sources: [rware/warehouse.py:829-846](), [tests/test_movement.py:247-386]()

## 5. Examples of Complex Interactions

The following examples illustrate the complex interaction patterns that can emerge in the RWARE environment.

### 5.1 Circular Rotation

```mermaid
flowchart TD
    subgraph "Before Movement"
        A1["Agent1 →"] --> P1["(3,25)"]
        A2["Agent2 ↑"] --> P2["(4,25)"]
        A3["Agent3 ←"] --> P3["(4,24)"] 
        A4["Agent4 ↓"] --> P4["(3,24)"]
    end
    
    subgraph "Movement Requests"
        P1 --> TP2["(4,25)"]
        P2 --> TP3["(4,24)"]
        P3 --> TP4["(3,24)"]
        P4 --> TP1["(3,25)"]
    end
    
    subgraph "After Movement"
        A1r["Agent1 →"] --> TP2
        A2r["Agent2 ↑"] --> TP3
        A3r["Agent3 ←"] --> TP4
        A4r["Agent4 ↓"] --> TP1
    end
```

In this example, four agents form a circular pattern and all try to move simultaneously. The environment detects this as a cycle in the movement graph and allows all four agents to move, resulting in a circular rotation.

Sources: [tests/test_movement.py:312-344]()

### 5.2 Chain Movement with Carrying Shelves

```mermaid
flowchart TD
    subgraph "Before Movement"
        A1["Agent1 → + Shelf1"] --> P1["(3,25)"]
        A2["Agent2 → + Shelf2"] --> P2["(4,25)"]
    end
    
    subgraph "Movement Requests"
        P1 --> TP2["(4,25)"]
        P2 --> TP3["(5,25)"]
    end
    
    subgraph "After Movement"
        A1r["Agent1 → + Shelf1"] --> TP2
        A2r["Agent2 → + Shelf2"] --> TP3
    end
```

In this example, two agents carrying shelves form a chain. The environment allows both movements to succeed, resulting in the agents and their shelves shifting one position to the right.

Sources: [tests/test_movement.py:537-562]()

## 6. Implementation Details

### 6.1 Collision Layers

Both agents and shelves have collision layers that determine how they interact with the grid:

```
_LAYER_AGENTS = 0
_LAYER_SHELFS = 1
```

An agent without a shelf only occupies the agent layer, while an agent carrying a shelf occupies both the agent and shelf layers.

Sources: [rware/warehouse.py:11-14](), [rware/warehouse.py:95-100](), [rware/warehouse.py:136-137]()

### 6.2 Grid Recalculation

After agent movements and shelf interactions, the environment recalculates the grid state:

```mermaid
sequenceDiagram
    participant W as Warehouse
    participant A as Agents
    participant S as Shelves
    
    W->>W: Reset grid to all zeros
    W->>S: For each shelf, update grid[SHELF_LAYER, shelf.y, shelf.x]
    W->>A: For each agent, update grid[AGENT_LAYER, agent.y, agent.x]
```

This ensures that the grid always reflects the current state of all entities in the environment.

Sources: [rware/warehouse.py:749-755]()

## 7. Summary

Agent and shelf interactions in the RWARE environment are governed by well-defined rules:
- Agents can move in four directions and change their orientation
- Agents can pick up, carry, and put down shelves
- Complex movement patterns are resolved using a graph-based approach
- The environment handles various collision scenarios including head-on collisions, chain movements, and circular rotations

The combination of these mechanics creates a rich, complex environment for multi-agent reinforcement learning, where agents must learn to coordinate their movements and shelf handling to efficiently deliver requested shelves to goal locations.

---

# Page: Reward System

# Reward System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rware/warehouse.py](rware/warehouse.py)
- [tests/test_goals.py](tests/test_goals.py)

</details>



This document outlines the reward system used in the Robotic Warehouse (RWARE) environment. It describes the different reward types available, how rewards are calculated, and the reward distribution mechanisms. For information about the agent and shelf interactions that drive these rewards, see [Agent and Shelf Interactions](#3.3).

## Overview

The RWARE environment implements a flexible reward system to support different reinforcement learning approaches. Rewards are primarily granted when agents successfully deliver requested shelves to goal locations. The system offers three distinct reward types that shape agent behavior differently: global, individual, and two-stage rewards.

```mermaid
flowchart TD
    A["Agent delivers requested shelf to goal"] --> B{"Determine reward type"}
    B -->|"RewardType.GLOBAL"| C["All agents receive full reward"]
    B -->|"RewardType.INDIVIDUAL"| D["Only delivering agent receives reward"]
    B -->|"RewardType.TWO_STAGE"| E["Delivering agent receives partial reward"]
    E --> F["Agent unloads shelf (not on highway)"]
    F --> G["Agent receives remaining reward"]
```

Sources: [rware/warehouse.py:46-49](), [rware/warehouse.py:904-927]()

## Reward Types

The RWARE environment defines three reward types through the `RewardType` enum:

```mermaid
classDiagram
    class RewardType {
        <<enumeration>>
        GLOBAL
        INDIVIDUAL
        TWO_STAGE
    }
    
    class Warehouse {
        +reward_type: RewardType
        +step(actions): tuple
        -_calculate_rewards(): array
    }
    
    RewardType <-- Warehouse : uses
```

Sources: [rware/warehouse.py:46-49](), [rware/warehouse.py:157]()

### Global Rewards

When using `RewardType.GLOBAL`, all agents receive the same reward when any agent successfully delivers a requested shelf to a goal location. This encourages cooperative behavior as all agents benefit from any successful delivery.

| Scenario | Reward Distribution |
|----------|---------------------|
| Agent delivers requested shelf | All agents receive +1.0 |
| No delivery occurs | All agents receive 0 |

Sources: [rware/warehouse.py:919-920](), [tests/test_goals.py:114-124]()

### Individual Rewards

With `RewardType.INDIVIDUAL`, only the agent that successfully delivers a requested shelf to a goal location receives a reward. This creates a more competitive environment where agents are incentivized to make deliveries themselves.

| Scenario | Reward Distribution |
|----------|---------------------|
| Agent delivers requested shelf | Delivering agent receives +1.0, others receive 0 |
| No delivery occurs | All agents receive 0 |

Sources: [rware/warehouse.py:922-923](), [tests/test_goals.py:127-138]()

### Two-Stage Rewards

The `RewardType.TWO_STAGE` option splits the reward into two parts, encouraging agents to complete the full delivery cycle. When an agent delivers a shelf to a goal location, they receive half the reward (0.5). They then receive the remaining half (0.5) when they subsequently unload the shelf in a non-highway location.

| Scenario | Reward Distribution |
|----------|---------------------|
| Agent delivers requested shelf | Delivering agent receives +0.5, others receive 0 |
| Agent unloads delivered shelf (not on highway) | Agent receives additional +0.5, others receive 0 |
| Agent unloads shelf without delivery | No reward |

Sources: [rware/warehouse.py:895-898](), [rware/warehouse.py:925-927](), [tests/test_goals.py:156-184]()

## Reward Calculation Process

The reward calculation occurs within the `step` method of the `Warehouse` class. The process follows these stages:

```mermaid
sequenceDiagram
    participant A as "Agent(s)"
    participant W as "Warehouse.step()"
    participant G as "Goal Location"
    participant RQ as "Request Queue"
    
    A->>W: Submit action(s)
    W->>W: Process movements and actions
    W->>G: Check for delivered shelves
    
    alt Shelf delivered to goal
        G->>W: Report delivery
        W->>RQ: Remove delivered shelf from queue
        W->>RQ: Add new random shelf to queue
        
        alt RewardType.GLOBAL
            W->>A: Reward all agents (+1.0)
        else RewardType.INDIVIDUAL
            W->>A: Reward delivering agent only (+1.0)
        else RewardType.TWO_STAGE
            W->>A: Mark agent as "has_delivered"
            W->>A: Reward delivering agent (+0.5)
            note over A,W: Later, when agent unloads shelf...
            A->>W: TOGGLE_LOAD action (not on highway)
            W->>A: Additional reward (+0.5)
        end
    end
    
    W->>A: Return observations, rewards, done, truncated, info
```

Sources: [rware/warehouse.py:804-946]()

## Implementation Details

### Delivery Detection

The environment detects successful deliveries by checking if:
1. A shelf is at a goal location
2. The shelf was in the request queue

When a delivery is detected:
- The shelf is removed from the request queue
- A new random shelf is added to the request queue
- Rewards are distributed according to the reward type
- The environment's inactivity counter is reset

```python
# Pseudo-code for delivery detection
for goal_location in self.goals:
    shelf_id = self.grid[_LAYER_SHELFS, goal_location.x, goal_location.y]
    if shelf_id and self.shelfs[shelf_id - 1] in self.request_queue:
        # A shelf was successfully delivered
        # Calculate and distribute rewards
        # Replace the shelf in the request queue
```

Sources: [rware/warehouse.py:904-933]()

### Reward Distribution Logic

The reward distribution logic depends on the configured reward type:

| Reward Type | Implementation Logic |
|-------------|----------------------|
| GLOBAL | `rewards += 1` (all agents receive +1) |
| INDIVIDUAL | `rewards[agent_id - 1] += 1` (only delivering agent receives +1) |
| TWO_STAGE | `self.agents[agent_id - 1].has_delivered = True` and `rewards[agent_id - 1] += 0.5` |

For the two-stage reward, the second half is granted when the agent performs a `TOGGLE_LOAD` action while carrying a shelf and not on a highway, and has the `has_delivered` flag set:

```python
# Pseudo-code for two-stage reward second part
if agent.req_action == Action.TOGGLE_LOAD and agent.carrying_shelf:
    if not self._is_highway(agent.x, agent.y):
        agent.carrying_shelf = None
        if agent.has_delivered and self.reward_type == RewardType.TWO_STAGE:
            rewards[agent.id - 1] += 0.5
        agent.has_delivered = False
```

Sources: [rware/warehouse.py:889-899](), [rware/warehouse.py:919-927]()

## Reward System in Environment Initialization

When creating a warehouse environment, the reward type must be specified as part of the environment configuration:

```python
# Example of environment initialization with different reward types
env_global = Warehouse(..., reward_type=RewardType.GLOBAL, ...)
env_individual = Warehouse(..., reward_type=RewardType.INDIVIDUAL, ...)
env_two_stage = Warehouse(..., reward_type=RewardType.TWO_STAGE, ...)
```

The reward type remains constant throughout the environment's lifecycle and cannot be changed after initialization.

Sources: [rware/warehouse.py:146-170](), [tests/test_goals.py:16-96]()

## Typical Reward Scenarios

```mermaid
flowchart TD
    subgraph "Global Reward"
        G1["Agent 1 delivers shelf"] --> G2["All agents get +1.0"]
    end
    
    subgraph "Individual Reward"
        I1["Agent 1 delivers shelf"] --> I2["Agent 1 gets +1.0"]
        I3["Agent 2 does nothing"] --> I4["Agent 2 gets 0"]
    end
    
    subgraph "Two-Stage Reward"
        T1["Agent 1 delivers shelf"] --> T2["Agent 1 gets +0.5"]
        T2 --> T3["Agent 1 unloads shelf\n(not on highway)"]
        T3 --> T4["Agent 1 gets additional +0.5"]
    end
```

Sources: [tests/test_goals.py:104-184]()

---

# Page: Observation Space

# Observation Space

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rware/warehouse.py](rware/warehouse.py)
- [tests/test_env.py](tests/test_env.py)

</details>



This document provides a comprehensive overview of the observation space in the Robotic Warehouse (RWARE) environment. The observation space defines what each agent can perceive about the environment, which is crucial for agent decision-making. The RWARE environment offers multiple observation types to accommodate various reinforcement learning approaches.

## Observation Types Overview

The RWARE environment supports four distinct observation types, each providing a different representation of the environment state to the agents:

```mermaid
flowchart TD
    A["ObservationType"]
    A --> B["DICT"]
    A --> C["FLATTENED"]
    A --> D["IMAGE"]
    A --> E["IMAGE_DICT"]
    
    B -->|"Structured"| F["Dictionary Format"]
    C -->|"Vector"| G["Flattened Vector"]
    D -->|"Visual"| H["Image Layers"]
    E -->|"Hybrid"| I["Image + Features"]
    
    F -->|"Contains"| J["Self Information<br>Sensor Information"]
    G -->|"Flattened version of"| F
    H -->|"Contains"| K["Multiple Binary Layers"]
    I -->|"Combines"| H
    I -->|"With"| L["Feature Vector"]

    classDef default stroke-width:2px;
```

Sources: [rware/warehouse.py:52-56]()

The observation type is specified during environment initialization through the `observation_type` parameter, which accepts one of the `ObservationType` enum values.

## Dictionary Observations (DICT)

The dictionary observation type provides a structured representation of what an agent can perceive. It is implemented by the `_use_slow_obs()` method and consists of two main components:

```mermaid
classDiagram
    class DictionaryObservation {
        +self: SelfObservation
        +sensors: List~SensorObservation~
    }
    
    class SelfObservation {
        +location: [x, y]
        +carrying_shelf: boolean
        +direction: Direction
        +on_highway: boolean
    }
    
    class SensorObservation {
        +has_agent: boolean
        +direction: Direction
        +local_message: List~boolean~ [optional]
        +has_shelf: boolean
        +shelf_requested: boolean
    }
    
    DictionaryObservation "1" -- "(1+2*sensor_range)²" SensorObservation : contains
    DictionaryObservation "1" -- "1" SelfObservation : contains
```

Sources: [rware/warehouse.py:429-503]()

The dictionary observation includes:

1. **Self Information**:
   - `location`: The agent's [x, y] coordinates (either absolute or normalized)
   - `carrying_shelf`: Whether the agent is carrying a shelf
   - `direction`: The agent's facing direction
   - `on_highway`: Whether the agent is on a highway cell

2. **Sensor Information**:
   - For each cell within the agent's sensor range, information about:
     - Presence of agents (`has_agent`)
     - Direction of agents (`direction`)
     - Messages from agents (`local_message`) if `msg_bits > 0`
     - Presence of shelves (`has_shelf`)
     - Whether shelves are requested (`shelf_requested`)

The size of the sensor field depends on the `sensor_range` parameter, covering a square area of (1 + 2 × sensor_range)² cells centered on the agent.

## Flattened Observations (FLATTENED)

The flattened observation type converts the dictionary observation into a one-dimensional vector, making it compatible with standard reinforcement learning algorithms that expect fixed-size vector inputs.

```mermaid
flowchart TD
    A["Dictionary Observation"]
    B["Flattened Vector"]
    
    A -->|"_use_fast_obs() flattens"| B
    
    subgraph "Flattened Vector Structure"
        C["Agent Position<br>[x, y]"]
        D["Agent Status<br>carrying_shelf"]
        E["Agent Direction<br>One-hot encoded"]
        F["On Highway<br>Boolean"]
        G["Sensor Information<br>For each (1+2*sensor_range)² cells"]
    end
    
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
    
    subgraph "Per Sensor Cell Info"
        H["Agent Present<br>Boolean"]
        I["Agent Direction<br>One-hot encoded"]
        J["Agent Message<br>msg_bits values"]
        K["Shelf Present<br>Boolean"]
        L["Shelf Requested<br>Boolean"]
    end
    
    G --> H
    G --> I
    G --> J
    G --> K
    G --> L
```

Sources: [rware/warehouse.py:505-522](), [rware/warehouse.py:631-674]()

The flattening process is handled by the `_VectorWriter` class, which sequentially writes each component of the observation to a fixed-size vector. This process is essential for performance optimization, as dictionary operations can be computationally expensive during training.

## Image Observations (IMAGE)

The image observation type represents the environment as a multi-channel image, where each channel corresponds to a specific aspect of the environment.

```mermaid
classDiagram
    class ImageObservation {
        +channels: List~ImageLayer~
        +shape: (n_channels, 1+2*sensor_range, 1+2*sensor_range)
    }
    
    class ImageLayer {
        <<enumeration>>
        SHELVES
        REQUESTS
        AGENTS
        AGENT_DIRECTION
        AGENT_LOAD
        GOALS
        ACCESSIBLE
    }
    
    ImageObservation "1" -- "*" ImageLayer : contains
```

Sources: [rware/warehouse.py:59-71](), [rware/warehouse.py:352-388]()

Each image layer represents a different aspect of the environment:

| Layer            | Description                                                  | Values                  |
|------------------|--------------------------------------------------------------|-------------------------|
| SHELVES          | Locations of shelves (including carried ones)                | Binary (0 or 1)         |
| REQUESTS         | Locations of requested shelves                               | Binary (0 or 1)         |
| AGENTS           | Locations of agents                                          | Binary (0 or 1)         |
| AGENT_DIRECTION  | Directions of agents                                         | Integer (1-4)           |
| AGENT_LOAD       | Which agents are carrying shelves                            | Binary (0 or 1)         |
| GOALS            | Locations of goal/delivery positions                         | Binary (0 or 1)         |
| ACCESSIBLE       | Cells that are accessible (not occupied by other agents)     | Binary (0 or 1)         |

Image observations can be either directional (rotated to align with the agent's orientation) or global (fixed north-up orientation), depending on the `image_observation_directional` parameter.

## Image Dictionary Observations (IMAGE_DICT)

The image dictionary observation type combines image observations with a feature vector containing essential agent-specific information.

```mermaid
flowchart TD
    A["Image Dictionary Observation"]
    A --> B["Image Observation<br>Multi-channel image"]
    A --> C["Feature Vector"]
    
    C --> D["Direction<br>One-hot encoded"]
    C --> E["On Highway<br>Boolean"]
    C --> F["Carrying Shelf<br>Boolean"]
```

Sources: [rware/warehouse.py:390-427](), [rware/warehouse.py:726-742]()

This hybrid approach allows agents to benefit from both the spatial awareness provided by image observations and the concise feature representation of key agent states.

## Observation Creation Process

The observation creation follows a specific pipeline depending on the selected observation type:

```mermaid
flowchart TD
    A["Environment step()"]
    A --> B["_make_obs() for each agent"]
    
    B --> C{Observation Type?}
    
    C -->|"IMAGE"| D["_make_img_obs()"]
    C -->|"IMAGE_DICT"| E["_make_img_obs() + Feature Vector"]
    C -->|"DICT/FLATTENED"| F["_get_default_obs()"]
    
    F --> G{fast_obs?}
    G -->|"Yes"| H["Flatten using _VectorWriter"]
    G -->|"No"| I["Return dictionary"]
    
    D --> J["Create image layers"]
    D --> K["Crop to agent's sensor range"]
    D --> L["Rotate if directional"]
    
    E --> M["Combine image with features"]
```

Sources: [rware/warehouse.py:722-744]()

## Sensor Range Impact

The `sensor_range` parameter significantly affects the size and information content of the observations:

```mermaid
flowchart TD
    A["Sensor Range = 1"] --> B["3×3 grid<br>9 sensor locations"]
    A["Sensor Range = 1"] --> C["9×9×channels image size"]
    
    D["Sensor Range = 2"] --> E["5×5 grid<br>25 sensor locations"]
    D["Sensor Range = 2"] --> F["13×13×channels image size"]
    
    G["Sensor Range = 3"] --> H["7×7 grid<br>49 sensor locations"]
    G["Sensor Range = 3"] --> I["17×17×channels image size"]
    
    J["Larger Sensor Range"] --> K["More information"]
    J --> L["Larger observation space"]
    J --> M["Higher computational cost"]
```

Sources: [rware/warehouse.py:597-630]()

A larger sensor range provides agents with more information about their surroundings but also increases the dimensionality of the observation space, which can make learning more challenging.

## Coordinate Normalization

The environment offers an option to normalize the coordinates in observations through the `normalised_coordinates` parameter:

```mermaid
flowchart TD
    A{normalised_coordinates}
    A -->|"True"| B["x = agent.x / (grid_size[1] - 1)<br>y = agent.y / (grid_size[0] - 1)"]
    A -->|"False"| C["x = agent.x<br>y = agent.y"]
    
    B --> D["Coordinates in [0, 1]"]
    C --> E["Absolute coordinates"]
```

Sources: [rware/warehouse.py:636-641](), [rware/warehouse.py:678-683]()

Normalized coordinates can help with training stability and generalization across different environment sizes.

## Technical Implementation Notes

The observation space is implemented through several key methods in the `Warehouse` class:

1. **Initialization**: During environment creation, the appropriate observation space is set up based on the `observation_type` parameter.

2. **Observation Creation**:
   - `_make_obs()`: Main entry point for creating observations
   - `_get_default_obs()`: Creates dictionary or flattened observations
   - `_make_img_obs()`: Creates image-based observations

3. **Observation Space Methods**:
   - `_use_slow_obs()`: Sets up dictionary observation space
   - `_use_fast_obs()`: Sets up flattened observation space
   - `_use_image_obs()`: Sets up image observation space
   - `_use_image_dict_obs()`: Sets up image dictionary observation space

The observation space configuration is part of the environment's specification and remains fixed throughout an episode.

Sources: [rware/warehouse.py:146-292]()

## Conclusion

The RWARE environment provides a flexible observation space that can be adapted to various reinforcement learning approaches. The choice of observation type depends on the specific needs of the learning algorithm and the complexity of the task at hand:

- **DICT**: Best for algorithms that can process structured data or when interpretability is important
- **FLATTENED**: Ideal for standard RL algorithms expecting vector inputs
- **IMAGE**: Suitable for visual-based approaches like convolutional neural networks
- **IMAGE_DICT**: Offers a hybrid approach combining visual and feature information

Understanding the observation space is crucial for designing effective agents that can navigate the warehouse environment and complete tasks efficiently.

---

# Page: Visualization and Rendering

# Visualization and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/img/collision1.gif](docs/img/collision1.gif)
- [docs/img/collision2.gif](docs/img/collision2.gif)
- [docs/img/collision3.gif](docs/img/collision3.gif)
- [docs/img/rware-1.png](docs/img/rware-1.png)
- [docs/img/rware.png](docs/img/rware.png)
- [rware/rendering.py](rware/rendering.py)
- [rware/warehouse.py](rware/warehouse.py)

</details>



## Purpose and Scope

This page documents the visualization and rendering system of the RWARE (Robotic Warehouse) environment. It explains how the environment is visually represented, the components responsible for rendering, and how to customize or extend the visualization. The document covers both the real-time rendering for human viewing and the image-based observation systems used for agent training.

For information about the core environment mechanics, see [Core Environment](#3). For information about observation spaces in general, see [Observation Space](#3.5).

## Rendering System Overview

The RWARE environment uses Pyglet, an OpenGL-based library, to render the warehouse environment. The rendering system visualizes the grid, agents, shelves, and goal locations, providing a clear representation of the environment state.

```mermaid
flowchart TD
    subgraph "Environment"
        Warehouse["Warehouse Class"]
        ImageLayers["ImageLayer Enum"]
    end
    
    subgraph "Rendering"
        Viewer["Viewer Class"]
        RenderMethods["Drawing Methods"]
    end
    
    Warehouse -- "creates if needed" --> Viewer
    Warehouse -- "calls with self" --> Viewer
    ImageLayers -- "used by" --> Warehouse
    Viewer -- "contains" --> RenderMethods
    RenderMethods -- "draw_grid()" --> Grid
    RenderMethods -- "draw_shelfs()" --> Shelves
    RenderMethods -- "draw_agents()" --> Agents
    RenderMethods -- "draw_goals()" --> Goals
```

The rendering system consists of a `Viewer` class that is instantiated when the environment's `render()` method is called. The viewer is responsible for creating the display window and drawing the environment components.

Sources: [rware/warehouse.py:948-956](), [rware/rendering.py:87-111]()

## Rendering Components and Process

The rendering system follows a specific process to visualize the environment:

```mermaid
sequenceDiagram
    participant Env as Warehouse Environment
    participant Viewer as Viewer Class
    participant Pyglet as Pyglet/OpenGL
    
    Env->>Env: Check if renderer exists
    Env->>Viewer: Create Viewer if needed
    Env->>Viewer: Call render(self, return_rgb_array)
    Viewer->>Pyglet: Clear window
    Viewer->>Pyglet: Draw grid
    Viewer->>Pyglet: Draw goals
    Viewer->>Pyglet: Draw shelves
    Viewer->>Pyglet: Draw agents
    
    alt return_rgb_array=True
        Viewer->>Pyglet: Get buffer
        Viewer->>Viewer: Convert to numpy array
        Viewer-->>Env: Return numpy array
    else return_rgb_array=False
        Viewer-->>Env: Return isopen status
    end
```

### The Viewer Class

The `Viewer` class is responsible for managing the rendering window and drawing the environment components. It is initialized with the size of the grid world and handles the OpenGL rendering context.

Key methods include:
- `render(env, return_rgb_array)`: Main rendering method that draws all components
- `_draw_grid()`: Draws the grid lines
- `_draw_shelfs(env)`: Draws the shelves in the environment
- `_draw_goals(env)`: Draws the goal positions
- `_draw_agents(env)`: Draws the agents and their directions

Sources: [rware/rendering.py:87-111](), [rware/rendering.py:121-139]()

### Drawing Components

#### Grid

The grid is drawn as a series of horizontal and vertical lines. The grid size is determined by the environment configuration.

Sources: [rware/rendering.py:141-178]()

#### Shelves

Shelves are drawn as colored squares. Requested shelves (those that need to be delivered) are drawn with a different color.

```mermaid
flowchart TD
    Shelf["Shelf"]
    ShelfNormal["Normal Shelf (DARKSLATEBLUE)"]
    ShelfRequested["Requested Shelf (TEAL)"]
    
    Shelf -- "in request_queue?" --> Decision{In Request Queue?}
    Decision -- "Yes" --> ShelfRequested
    Decision -- "No" --> ShelfNormal
```

Sources: [rware/rendering.py:180-209]()

#### Goals

Goals are drawn as colored boxes with a "G" label. These represent the delivery locations where agents need to bring the requested shelves.

Sources: [rware/rendering.py:211-256]()

#### Agents

Agents are drawn as circles with a line indicating their direction. The color of the agent changes depending on whether it is carrying a shelf.

```mermaid
flowchart TD
    Agent["Agent"]
    Circle["Draw Circle"]
    Direction["Draw Direction Line"]
    AgentNormal["Normal Agent (DARKORANGE)"]
    AgentLoaded["Loaded Agent (RED)"]
    
    Agent -- "draw base" --> Circle
    Agent -- "carrying_shelf?" --> Decision{Carrying Shelf?}
    Decision -- "Yes" --> AgentLoaded
    Decision -- "No" --> AgentNormal
    Agent -- "draw direction" --> Direction
```

Sources: [rware/rendering.py:258-333]()

## Image Observations

In addition to the visual rendering for human viewers, the RWARE environment also provides image-based observations that can be used for training agents. These observations are configured through the `observation_type` and `image_observation_layers` parameters.

### Image Observation Types

The environment supports several observation types related to images:
- `ObservationType.IMAGE`: Returns pure image observations
- `ObservationType.IMAGE_DICT`: Returns a dictionary with both image data and feature vectors

### Image Layers

The `ImageLayer` enum defines the possible layers that can be included in image observations:

```mermaid
classDiagram
    class ImageLayer {
        <<enumeration>>
        SHELVES
        REQUESTS
        AGENTS
        AGENT_DIRECTION
        AGENT_LOAD
        GOALS
        ACCESSIBLE
    }
    
    class ObservationType {
        <<enumeration>>
        DICT
        FLATTENED
        IMAGE
        IMAGE_DICT
    }
    
    ObservationType -- ImageLayer : uses for IMAGE types
```

Each layer represents different information about the environment:
- `SHELVES`: Binary layer showing shelf positions
- `REQUESTS`: Binary layer showing requested shelf positions
- `AGENTS`: Binary layer showing agent positions
- `AGENT_DIRECTION`: Shows agent directions as numerical values
- `AGENT_LOAD`: Binary layer showing which agents are carrying shelves
- `GOALS`: Binary layer showing goal/delivery locations
- `ACCESSIBLE`: Binary layer showing accessible cells

Sources: [rware/warehouse.py:59-71](), [rware/warehouse.py:352-396]()

### Image Observation Generation

When image observations are enabled, the environment generates them through the `_make_img_obs` method. This method creates global observation layers and then extracts the portion relevant to each agent's sensor range.

```mermaid
flowchart TD
    MakeObs["_make_obs()"]
    DecideType{"Observation Type?"}
    MakeImg["_make_img_obs()"]
    MakeImgDict["Image Dict Processing"]
    DefaultObs["_get_default_obs()"]
    
    MakeObs --> DecideType
    DecideType -- "IMAGE" --> MakeImg
    DecideType -- "IMAGE_DICT" --> MakeImgDict
    DecideType -- "DICT/FLATTENED" --> DefaultObs
    MakeImgDict --> MakeImg
    MakeImgDict --> FeatureVector["Create Feature Vector"]
```

For directional observations, the image is rotated to match the agent's orientation, providing a more intuitive representation of the agent's perspective.

Sources: [rware/warehouse.py:527-596](), [rware/warehouse.py:722-744]()

## Customization and Extension

### Render Modes

The environment supports two render modes:
- `"human"`: Renders to a window for human viewing
- `"rgb_array"`: Returns an RGB array of the rendered scene

You can set the render mode when creating the environment:

```python
env = gym.make("rware-tiny-2ag-v2", render_mode="human")
```

### Global Image Observations

For obtaining a global view of the environment, the `get_global_image` method can be used. This allows retrieval of specific image layers for the entire environment.

```python
# Get a global image with specific layers
global_image = env.get_global_image(
    image_layers=[ImageLayer.SHELVES, ImageLayer.GOALS],
    recompute=True
)
```

Sources: [rware/warehouse.py:966-983]()

## Integration with Environment

The rendering system is integrated with the environment through the `render` method of the `Warehouse` class. This method creates a `Viewer` instance if one doesn't exist and then calls the viewer's `render` method with the environment as an argument.

```mermaid
classDiagram
    class Warehouse {
        +grid
        +agents
        +shelfs
        +goals
        +renderer
        +render_mode
        +render()
        +close()
    }
    
    class Viewer {
        +window
        +grid_size
        +icon_size
        +render(env, return_rgb_array)
        +close()
        -_draw_grid()
        -_draw_shelfs(env)
        -_draw_goals(env)
        -_draw_agents(env)
    }
    
    Warehouse "1" --> "0..1" Viewer : creates and uses
```

When the environment is closed, the `close` method ensures that the rendering window is also closed.

Sources: [rware/warehouse.py:948-956](), [rware/warehouse.py:958-960]()

## Example Usage

Here's an example of how to use the rendering system in a typical reinforcement learning loop:

```python
import gymnasium as gym

# Create environment with human render mode
env = gym.make("rware-tiny-2ag-v2", render_mode="human")
obs, info = env.reset()

for _ in range(1000):
    actions = [env.action_space.sample()[0] for _ in range(env.n_agents)]
    obs, rewards, done, truncated, info = env.step(actions)
    
    # Render the environment
    env.render()
    
    if done:
        obs, info = env.reset()

env.close()
```

For obtaining image observations, you would create the environment with the appropriate observation type:

```python
from rware.warehouse import ObservationType, ImageLayer

env = gym.make(
    "rware-tiny-2ag-v2",
    observation_type=ObservationType.IMAGE,
    image_observation_layers=[
        ImageLayer.SHELVES,
        ImageLayer.AGENTS,
        ImageLayer.GOALS
    ]
)
```

Sources: [rware/warehouse.py:262-289](), [rware/warehouse.py:352-396]()

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rware/utils/__init__.py](rware/utils/__init__.py)
- [rware/utils/spaces.py](rware/utils/spaces.py)
- [rware/utils/wrappers.py](rware/utils/wrappers.py)

</details>



This page provides a comprehensive overview of the utility components in the RWARE (Robotic Warehouse) codebase that enhance the environment's functionality. The utilities include specialized multi-agent spaces and wrappers that facilitate the handling of observations and actions in multi-agent reinforcement learning scenarios. For information about the core environment components, see [Core Environment](#3).

## Overview of Utility Components

The RWARE utilities consist of two main categories:
1. Multi-agent space definitions that handle observations and actions for multiple agents
2. Wrappers that transform observations and actions between different formats

These components are designed to make the multi-agent environment more flexible and compatible with various reinforcement learning algorithms.

```mermaid
graph TD
    subgraph "Utility Components"
        MASpaces["MultiAgentSpaces<br>(spaces.py)"]
        Wrappers["Observation/Action Wrappers<br>(wrappers.py)"]
    end
    
    subgraph "Multi-Agent Spaces"
        MAOS["MultiAgentObservationSpace"]
        MAAS["MultiAgentActionSpace"]
    end
    
    subgraph "Wrappers"
        FA["FlattenAgents"]
        DA["DictAgents"]
        FSAO["FlattenSAObservation"]
    end
    
    MASpaces --> MAOS
    MASpaces --> MAAS
    Wrappers --> FA
    Wrappers --> DA
    Wrappers --> FSAO
    
    subgraph "Core Environment"
        Warehouse["Warehouse Environment"]
    end
    
    MAOS --> Warehouse: "defines observation space"
    MAAS --> Warehouse: "defines action space"
    Warehouse --> FA: "wrapped by"
    Warehouse --> DA: "wrapped by"
    Warehouse --> FSAO: "wrapped by"
```

*RWARE Utility Components and Their Relationships*

Sources: [rware/utils/__init__.py](), [rware/utils/spaces.py](), [rware/utils/wrappers.py]()

## Multi-Agent Spaces

The Multi-Agent Spaces module provides specialized space definitions for multi-agent reinforcement learning environments. These classes extend Python's list type and implement the necessary methods to be compatible with the Gymnasium API.

### MultiAgentObservationSpace

This class manages observation spaces for multiple agents in the environment. It extends the Python list class and contains a list of observation spaces, one for each agent.

Key features:
- Validates that each element is a Gymnasium space object
- Provides a `sample()` method that samples from each agent's observation space
- Implements a `contains()` method to check if observations are valid for each agent

### MultiAgentActionSpace

This class manages action spaces for multiple agents. Similar to the observation space, it extends the Python list class and contains a list of action spaces, one for each agent.

Key features:
- Validates that each element is a Gymnasium space object
- Provides a `sample()` method that samples from each agent's action space

```mermaid
classDiagram
    class list {
        +append()
        +extend()
        +__getitem__()
        +__iter__()
    }
    
    class MultiAgentObservationSpace {
        +__init__(ma_space)
        +sample()
        +contains(obs)
    }
    
    class MultiAgentActionSpace {
        +__init__(ma_space)
        +sample()
    }
    
    class gym.spaces.Space {
        +sample()
        +contains(x)
    }
    
    list <|-- MultiAgentObservationSpace
    list <|-- MultiAgentActionSpace
    MultiAgentObservationSpace o-- "many" gym.spaces.Space
    MultiAgentActionSpace o-- "many" gym.spaces.Space
```

*Multi-Agent Spaces Class Structure*

Sources: [rware/utils/spaces.py:4-34]()

## Wrappers

The RWARE environment includes several wrappers that modify the observation and action spaces to make them compatible with different reinforcement learning algorithms. These wrappers transform the native multi-agent representations into formats that are easier to process.

### FlattenAgents

This wrapper transforms the multi-agent observation and action space into a single flattened representation. It's useful for algorithms that don't natively support multi-agent environments.

Key features:
- Flattens the action space into a single `MultiDiscrete` space
- Concatenates agent observations into a single vector
- Aggregates rewards into a single scalar value

### DictAgents

This wrapper transforms the list-based observation and action spaces into dictionary-based representations, with keys like "agent_0", "agent_1", etc. This is useful for algorithms that expect dictionary-based inputs.

Key features:
- Converts list observations to dictionaries with agent-specific keys
- Expects dictionary-based actions and converts them to lists
- Returns dictionary-based rewards and done flags

### FlattenSAObservation

This observation wrapper flattens the structure of each individual agent's observation without combining them. It's useful when each agent's observation has a complex structure that needs to be simplified.

Key features:
- Transforms each agent's observation into a flattened vector
- Maintains the separate observations for each agent
- Compatible with algorithms that expect vector observations

```mermaid
graph TD
    subgraph "Raw Environment"
        RawObs["List of Agent Observations"]
        RawAct["List of Agent Actions"]
    end
    
    subgraph "FlattenAgents Wrapper"
        FA["FlattenAgents"]
        FA_Out["Single Concatenated Observation Vector"]
        FA_Act["Single MultiDiscrete Action"]
    end
    
    subgraph "DictAgents Wrapper"
        DA["DictAgents"]
        DA_Out["Dictionary of Agent Observations"]
        DA_Act["Dictionary of Agent Actions"]
    end
    
    subgraph "FlattenSAObservation Wrapper"
        FSAO["FlattenSAObservation"]
        FSAO_Out["List of Flattened Observations"]
    end
    
    RawObs --> FA
    FA --> FA_Out
    RawAct --> FA
    FA --> FA_Act
    
    RawObs --> DA
    DA --> DA_Out
    RawAct --> DA
    DA --> DA_Act
    
    RawObs --> FSAO
    FSAO --> FSAO_Out
    
    classDef wrapper fill:#f9f9f9,stroke:#333;
    classDef data fill:#f9f9f9,stroke:#333;
    
    class FA,DA,FSAO wrapper;
    class RawObs,RawAct,FA_Out,FA_Act,DA_Out,DA_Act,FSAO_Out data;
```

*RWARE Wrapper Transformations*

Sources: [rware/utils/wrappers.py:9-108]()

### Wrapper Class Structure

```mermaid
classDiagram
    class gym.Wrapper {
        +env
        +__init__(env)
        +reset(**kwargs)
        +step(action)
    }
    
    class gym.ObservationWrapper {
        +env
        +__init__(env)
        +observation(observation)
    }
    
    class FlattenAgents {
        +__init__(env)
        +reset(**kwargs)
        +step(action)
    }
    
    class DictAgents {
        +reset(**kwargs)
        +step(action)
    }
    
    class FlattenSAObservation {
        +__init__(env)
        +observation(observation)
    }
    
    gym.Wrapper <|-- FlattenAgents
    gym.Wrapper <|-- DictAgents
    gym.ObservationWrapper <|-- FlattenSAObservation
```

*RWARE Wrapper Class Hierarchy*

Sources: [rware/utils/wrappers.py:9-108]()

## Usage Examples

Here are examples of how to use these utilities with the RWARE environment:

### Using Multi-Agent Spaces

Multi-agent spaces are automatically used by the Warehouse environment, but you can also create them manually:

```python
from gymnasium import spaces
from rware.utils.spaces import MultiAgentObservationSpace, MultiAgentActionSpace

# Create observation spaces for 3 agents
agent_obs_spaces = [spaces.Box(low=-1, high=1, shape=(4,)) for _ in range(3)]
ma_obs_space = MultiAgentObservationSpace(agent_obs_spaces)

# Create action spaces for 3 agents
agent_action_spaces = [spaces.Discrete(5) for _ in range(3)]
ma_action_space = MultiAgentActionSpace(agent_action_spaces)

# Sample from spaces
sample_obs = ma_obs_space.sample()
sample_actions = ma_action_space.sample()
```

### Using Wrappers

Wrappers can be applied to the environment to transform observations and actions:

```python
import gymnasium as gym
from rware.utils.wrappers import FlattenAgents, DictAgents, FlattenSAObservation

# Create and wrap environment with FlattenAgents
env = gym.make("rware-tiny-2ag-v2")
flat_env = FlattenAgents(env)
obs, info = flat_env.reset()
# obs is now a single flattened vector

# Create and wrap environment with DictAgents
env = gym.make("rware-tiny-2ag-v2")
dict_env = DictAgents(env)
obs, info = dict_env.reset()
# obs is now a dictionary with keys "agent_0", "agent_1"

# Create and wrap environment with FlattenSAObservation
env = gym.make("rware-tiny-2ag-v2")
flat_sa_env = FlattenSAObservation(env)
obs, info = flat_sa_env.reset()
# Each agent's observation is now a flattened vector
```

### Wrapper Interactions

The table below summarizes how each wrapper transforms observations and actions:

| Wrapper | Input Observation | Output Observation | Input Action | Output Action | Reward Handling |
|---------|-------------------|-------------------|--------------|---------------|-----------------|
| FlattenAgents | List of agent observations | Single concatenated vector | Single vector or MultiDiscrete | Split into list of agent actions | Sum of all agent rewards |
| DictAgents | List of agent observations | Dictionary with agent keys | Dictionary with agent keys | List of agent actions | Dictionary with agent keys |
| FlattenSAObservation | List of agent observations | List of flattened vectors | N/A (observation only) | N/A (observation only) | Unchanged |

Sources: [rware/utils/wrappers.py:9-108]()

## Integration with Environment

The utility components integrate with the main RWARE environment as follows:

1. The environment uses `MultiAgentObservationSpace` and `MultiAgentActionSpace` to define its observation and action spaces.
2. Wrappers can be applied to the environment to transform these spaces according to the needs of different algorithms.
3. The environment's step and reset methods return observations in a format compatible with these spaces, which can then be transformed by wrappers.

```mermaid
sequenceDiagram
    participant Agent as "RL Algorithm"
    participant Wrapper as "Wrapper"
    participant Env as "Warehouse Environment"
    participant Spaces as "MultiAgentSpaces"
    
    Agent->>Wrapper: reset()
    Wrapper->>Env: reset()
    Env->>Spaces: sample() or empty observation
    Spaces-->>Env: List of agent observations
    Env-->>Wrapper: List of agent observations
    Wrapper-->>Agent: Transformed observations
    
    Agent->>Wrapper: step(transformed_action)
    Wrapper->>Env: step(original_format_action)
    Env->>Env: Process actions
    Env-->>Wrapper: List of observations, rewards, done flags
    Wrapper-->>Agent: Transformed observations, rewards, done flags
```

*Interaction Flow Between Components*

Sources: [rware/utils/spaces.py:4-34](), [rware/utils/wrappers.py:9-108]()

## Summary

The RWARE utility components provide essential functionality for handling multi-agent reinforcement learning scenarios:

1. **Multi-Agent Spaces** define the structure for observations and actions in multi-agent environments, extending the Gymnasium spaces API.

2. **Wrappers** transform observations and actions between different formats to accommodate various reinforcement learning algorithms:
   - `FlattenAgents` for single-agent algorithms
   - `DictAgents` for algorithms expecting dictionary-based inputs
   - `FlattenSAObservation` for simplifying complex observation structures

These utilities make the RWARE environment more flexible and compatible with a wider range of reinforcement learning approaches, especially in the context of multi-agent systems.

---

# Page: Multi-Agent Spaces

# Multi-Agent Spaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rware/utils/__init__.py](rware/utils/__init__.py)
- [rware/utils/spaces.py](rware/utils/spaces.py)
- [tests/test_wrappers.py](tests/test_wrappers.py)

</details>



## Purpose and Scope

This document details the multi-agent observation and action spaces used in the RWARE (Robotic Warehouse) environment. These specialized space classes handle multiple agents' observations and actions within a reinforcement learning framework. For information about the observation types and configurations, see [Observation Space](#3.5). For details on wrappers that modify these spaces, see [Wrappers](#5.2).

## Overview

The RWARE environment uses custom space classes to handle the multi-agent nature of the warehouse problem. These classes extend the standard Gymnasium spaces to support multiple agents, allowing for coherent sampling, validation, and manipulation of multi-agent observations and actions.

```mermaid
classDiagram
    class "list" {
        +append()
        +extend()
        +__getitem__()
    }
    
    class "MultiAgentObservationSpace" {
        +__init__(ma_space)
        +sample()
        +contains(obs)
    }
    
    class "MultiAgentActionSpace" {
        +__init__(ma_space)
        +sample()
    }
    
    class "gym.spaces.Space" {
        +sample()
        +contains()
    }
    
    list <|-- "MultiAgentObservationSpace"
    list <|-- "MultiAgentActionSpace"
    "gym.spaces.Space" .. "MultiAgentObservationSpace" : contains
    "gym.spaces.Space" .. "MultiAgentActionSpace" : contains
```

**Class Inheritance Diagram: Multi-Agent Spaces**

Sources: [rware/utils/spaces.py:1-34]()

## Multi-Agent Spaces in System Context

The multi-agent spaces provide a critical interface between the Warehouse environment and the agents' decision-making processes:

```mermaid
flowchart TD
    subgraph "Warehouse Environment"
        W["Warehouse"]
    end
    
    subgraph "Observation/Action Interface"
        MAOS["MultiAgentObservationSpace"]
        MAAS["MultiAgentActionSpace"]
    end
    
    subgraph "Agent Processing"
        A1["Agent 1"]
        A2["Agent 2"]
        A3["Agent N"]
    end
    
    subgraph "Wrappers"
        FA["FlattenAgents"]
        DA["DictAgents"]
    end
    
    W -->|"generates observations"| MAOS
    MAOS -->|"individual observations"| A1 & A2 & A3
    A1 & A2 & A3 -->|"individual actions"| MAAS
    MAAS -->|"processes actions"| W
    
    MAOS -.->|"can be transformed by"| FA & DA
    MAAS -.->|"can be transformed by"| FA & DA
```

**System Context Diagram: Multi-Agent Spaces Role**

Sources: [rware/utils/spaces.py:1-34](), [tests/test_wrappers.py:6-8]()

## MultiAgentObservationSpace

This class manages observation spaces for multiple agents in the environment. It inherits from Python's built-in `list` class and contains Gymnasium space objects for each agent.

### Class Definition

| Method | Description |
|--------|-------------|
| `__init__(ma_space)` | Constructor that validates all elements are Gymnasium spaces |
| `sample()` | Returns a list of sampled observations, one from each agent's space |
| `contains(obs)` | Checks if an observation is valid for each agent's respective space |

### Implementation Details

The `MultiAgentObservationSpace` class ensures that each element in the list is a valid Gymnasium space object. When sampling, it produces a list where each element is a sample from the corresponding agent's observation space. The `contains` method validates that each observation component is valid for its respective agent's space.

```python
# Example usage:
spaces = [gym.spaces.Box(...) for _ in range(num_agents)]
ma_obs_space = MultiAgentObservationSpace(spaces)
observations = ma_obs_space.sample()  # Returns a list of observations
```

Sources: [rware/utils/spaces.py:4-22](), [rware/utils/__init__.py:1]()

## MultiAgentActionSpace

Similar to the observation space counterpart, this class manages action spaces for multiple agents. It also inherits from `list` and contains Gymnasium space objects.

### Class Definition

| Method | Description |
|--------|-------------|
| `__init__(ma_space)` | Constructor that validates all elements are Gymnasium spaces |
| `sample()` | Returns a list of sampled actions, one from each agent's space |

### Implementation Details

The `MultiAgentActionSpace` follows the same pattern as the observation space but specialized for actions. When sampling, it produces a list where each element is a sample from the corresponding agent's action space.

```python
# Example usage:
spaces = [gym.spaces.Discrete(5) for _ in range(num_agents)]
ma_action_space = MultiAgentActionSpace(spaces)
actions = ma_action_space.sample()  # Returns a list of actions
```

Sources: [rware/utils/spaces.py:24-34](), [rware/utils/__init__.py:1]()

## Integration with the Warehouse Environment

In the RWARE environment, these multi-agent spaces are used to define the observation and action spaces for the agents. The environment instantiates these spaces during initialization and uses them for interactions with agents.

```mermaid
sequenceDiagram
    participant W as Warehouse
    participant MAOS as MultiAgentObservationSpace
    participant MAAS as MultiAgentActionSpace
    participant A as Agents
    
    W->>MAOS: Create with agent observation spaces
    W->>MAAS: Create with agent action spaces
    
    loop Environment Steps
        W->>W: Process environment state
        W->>MAOS: Generate observations
        MAOS->>A: Provide agent-specific observations
        A->>MAAS: Select actions from action space
        MAAS->>W: Pass actions to environment
        W->>W: Update environment state
    end
```

**Sequence Diagram: Multi-Agent Spaces in Environment Loop**

Sources: [rware/utils/spaces.py:1-34]()

## Usage with Wrappers

The RWARE environment includes wrappers that can transform the observation and action spaces to different formats:

- `FlattenAgents`: Converts the multi-agent space into a flattened single agent space
- `DictAgents`: Converts the multi-agent space into a dictionary format

When applying these wrappers, the underlying multi-agent spaces are modified or reinterpreted to fit the wrapper's requirements:

```mermaid
flowchart TD
    subgraph "Original Spaces"
        MAOS["MultiAgentObservationSpace"]
        MAAS["MultiAgentActionSpace"]
    end
    
    subgraph "Wrapped Spaces"
        FA["FlattenAgents"]
        DA["DictAgents"]
    end
    
    MAOS & MAAS -->|"wrapped by"| FA
    MAOS & MAAS -->|"wrapped by"| DA
    
    FA -->|"produces"| FO["Flattened Observation/Action"]
    DA -->|"produces"| DO["Dictionary Observation/Action"]
```

**Diagram: Multi-Agent Spaces and Wrappers**

Sources: [tests/test_wrappers.py:6-7](), [tests/test_wrappers.py:36-69]()

## Summary

The multi-agent spaces in RWARE provide essential abstractions for handling multiple agents in a reinforcement learning setting. By extending the Gymnasium space classes, they maintain compatibility with standard RL algorithms while adding support for multi-agent scenarios. These custom spaces handle the complexity of managing multiple observation and action spaces, allowing for more intuitive development of multi-agent reinforcement learning algorithms with the RWARE environment.

Sources: [rware/utils/spaces.py:1-34](), [rware/utils/__init__.py:1]()

---

# Page: Wrappers

# Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rware/utils/wrappers.py](rware/utils/wrappers.py)
- [tests/test_wrappers.py](tests/test_wrappers.py)

</details>



This document details the available wrappers in the RWARE (Robotic Warehouse) environment. Wrappers provide a convenient way to modify the observation and action spaces of the environment without changing the core implementation. They are particularly useful for adapting the multi-agent environment to work with various reinforcement learning algorithms that might expect different input/output formats.

For information about the underlying observation and action spaces, see [Multi-Agent Spaces](#5.1).

## Overview of Available Wrappers

The RWARE environment provides three main wrappers:

1. `FlattenAgents` - Converts multi-agent observations and actions into a single flattened representation
2. `DictAgents` - Transforms observations and actions into a dictionary format with agent IDs as keys
3. `FlattenSAObservation` - Flattens single-agent observations without affecting the action space

```mermaid
graph TD
    subgraph "Wrappers System"
        W1["FlattenAgents<br>Flattens multi-agent observation/action"]
        W2["DictAgents<br>Converts to dictionary format"]
        W3["FlattenSAObservation<br>Flattens single-agent observation"]
    end

    E["Warehouse Environment"] --> W1
    E --> W2
    E --> W3

    W1 --> RL1["Single-Agent RL Algorithms"]
    W2 --> RL2["Dictionary-based Multi-Agent RL"]
    W3 --> RL3["Flattened-Observation Algorithms"]
```

Sources: [rware/utils/wrappers.py:1-109]()

## Wrapper Classes and Functionality

### FlattenAgents

The `FlattenAgents` wrapper converts a multi-agent environment into a single-agent environment by flattening both observations and actions. This is useful when you want to apply single-agent reinforcement learning algorithms to a multi-agent environment.

```mermaid
flowchart LR
    subgraph "Before FlattenAgents"
        O1["Observation Agent 1"]
        O2["Observation Agent 2"]
        A1["Action Agent 1"]
        A2["Action Agent 2"]
        R1["Reward Agent 1"]
        R2["Reward Agent 2"]
    end

    subgraph "After FlattenAgents"
        OF["Flattened Observation Vector"]
        AF["Flattened Action Vector"]
        RF["Scalar Reward (Sum)"]
    end

    O1 & O2 --> OF
    A1 & A2 --> AF
    R1 & R2 --> RF
```

Key functionalities:
- Flattens the observation space into a single vector
- Transforms the action space into a `MultiDiscrete` space (or `Discrete` for single-agent)
- Sums individual agent rewards into a single scalar reward
- Handles done and truncated flags appropriately

Implementation details:
- Constructor modifies the action and observation spaces [rware/utils/wrappers.py:9-23]()
- `reset()` method flattens the initial observations [rware/utils/wrappers.py:25-32]()
- `step()` method splits actions for individual agents and then flattens resulting observations [rware/utils/wrappers.py:34-48]()

Usage example:
```python
from rware.warehouse import Warehouse
from rware.utils.wrappers import FlattenAgents

# Create a multi-agent environment
env = Warehouse(3, 8, 3, 2, 0, 1, 5)

# Apply the FlattenAgents wrapper
env = FlattenAgents(env)

# Now interact with it as a single-agent environment
obs, info = env.reset()
action = env.action_space.sample()
next_obs, reward, done, truncated, info = env.step(action)
```

Sources: [rware/utils/wrappers.py:9-48](), [tests/test_wrappers.py:36-63]()

### DictAgents

The `DictAgents` wrapper transforms the environment's interface to use dictionaries with agent IDs as keys. This format is commonly used in multi-agent reinforcement learning libraries.

```mermaid
flowchart LR
    subgraph "Before DictAgents"
        O["Observations: [obs1, obs2, ...]"]
        A["Actions: [act1, act2, ...]"]
        R["Rewards: [rew1, rew2, ...]"]
        D["Done: boolean"]
        T["Truncated: boolean"]
    end

    subgraph "After DictAgents"
        OD["Observations: {'agent_0': obs1, 'agent_1': obs2, ...}"]
        AD["Actions: {'agent_0': act1, 'agent_1': act2, ...}"]
        RD["Rewards: {'agent_0': rew1, 'agent_1': rew2, ...}"]
        DD["Done: {'agent_0': done, 'agent_1': done, ...}"]
        TD["Truncated: {'agent_0': truncated, 'agent_1': truncated, ...}"]
    end

    O --> OD
    A --> AD
    R --> RD
    D --> DD
    T --> TD
```

Key functionalities:
- Transforms list-based observations into dictionaries with agent identifiers
- Expects actions as dictionaries and converts them back to lists for the base environment
- Returns rewards and done/truncated flags as dictionaries
- Uses zero-padded agent IDs to ensure consistent sorting (e.g., 'agent_01', 'agent_02')

Implementation details:
- `reset()` method converts observations to a dictionary [rware/utils/wrappers.py:52-55]()
- `step()` method handles dictionary-based actions and converts outputs to dictionaries [rware/utils/wrappers.py:57-80]()

Usage example:
```python
from rware.warehouse import Warehouse
from rware.utils.wrappers import DictAgents

# Create a multi-agent environment
env = Warehouse(3, 8, 3, 2, 0, 1, 5)

# Apply the DictAgents wrapper
env = DictAgents(env)

# Now interact using dictionary interfaces
obs, info = env.reset()
# obs = {'agent_0': [...], 'agent_1': [...]}

action = {'agent_0': 0, 'agent_1': 1}  # Example actions
next_obs, reward, done, truncated, info = env.step(action)
# next_obs = {'agent_0': [...], 'agent_1': [...]}
# reward = {'agent_0': 0.0, 'agent_1': 0.0}
# done = {'agent_0': False, 'agent_1': False}
```

Sources: [rware/utils/wrappers.py:51-80](), [tests/test_wrappers.py:66-69]()

### FlattenSAObservation

The `FlattenSAObservation` wrapper specifically flattens the observation space without affecting the action space. This is useful when you need simpler, vector-based observations while maintaining the original action structure.

```mermaid
flowchart LR
    subgraph "Before FlattenSAObservation"
        O1["Structured Observation 1"]
        O2["Structured Observation 2"]
    end

    subgraph "After FlattenSAObservation"
        OF1["Flattened Vector 1"]
        OF2["Flattened Vector 2"]
    end

    O1 --> OF1
    O2 --> OF2

    note["Only observations are flattened<br>Action space remains unchanged"]
```

Key functionalities:
- Inherits from Gymnasium's `ObservationWrapper` class
- Flattens each agent's observation independently
- Maintains the original multi-agent structure (not combining agents)
- Handles complex observation spaces by converting them to flat vectors

Implementation details:
- Constructor creates new Box observation spaces for each agent [rware/utils/wrappers.py:86-102]()
- `observation()` method performs the flattening transformation [rware/utils/wrappers.py:104-108]()

Usage example:
```python
from rware.warehouse import Warehouse
from rware.utils.wrappers import FlattenSAObservation

# Create a multi-agent environment
env = Warehouse(3, 8, 3, 2, 0, 1, 5)

# Apply the FlattenSAObservation wrapper
env = FlattenSAObservation(env)

# The observations will be flattened, but the action space remains the same
obs, info = env.reset()
# obs will be a list of flattened vectors, one per agent
```

Sources: [rware/utils/wrappers.py:83-108]()

## Wrapper Usage Patterns

### Combining Wrappers

Wrappers can be composed to achieve more complex transformations. The order of application matters, as each wrapper operates on the output of the previous one.

```mermaid
graph TD
    E["Base Warehouse Environment"]
    W1["FlattenSAObservation"]
    W2["FlattenAgents"]
    
    E --> W1 --> W2 --> RL["RL Algorithm"]
    
    note["Wrapper order matters:<br>Inner wrappers are applied first"]
```

### Common Usage Scenarios

| Scenario | Recommended Wrapper(s) | Notes |
|----------|------------------------|-------|
| Single-agent RL algorithms | `FlattenAgents` | Converts multi-agent to single-agent |
| Multi-agent RL with dictionary interface | `DictAgents` | Formats observations and actions as dictionaries |
| Complex observations with standard algorithms | `FlattenSAObservation` | Simplifies observations while maintaining action structure |
| Standard RL libraries requiring vector inputs | `FlattenSAObservation` + `FlattenAgents` | Complete flattening of the environment |

## Practical Considerations

When using wrappers, keep in mind:

1. Observation and action space modifications affect your agent's neural network architecture
2. Some wrappers change the reward structure (e.g., `FlattenAgents` sums all rewards)
3. The done and truncated signals can be handled differently between wrappers
4. The correct order of wrappers can simplify your agent implementation

Sources: [rware/utils/wrappers.py:1-109](), [tests/test_wrappers.py:1-69]()

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [human_play.py](human_play.py)
- [rware/warehouse.py](rware/warehouse.py)

</details>



This page provides practical examples and guidance for using the RWARE (Robotic Warehouse) environment in reinforcement learning applications. It covers basic environment usage, human gameplay interaction, and more advanced usage patterns. For a more detailed explanation of environment parameters and configurations, see [Environment Types and Registration](#3.2). For details on the observation space and reward system, see [Observation Space](#3.5) and [Reward System](#3.4) respectively.

## Basic Usage

The RWARE environment is designed to be compatible with the Gymnasium framework, making it straightforward to use for reinforcement learning tasks. Below are basic usage patterns for creating and interacting with the environment.

### Environment Creation

Creating an RWARE environment is similar to creating any other Gymnasium environment:

```python
import gymnasium as gym
import rware

# Create a tiny warehouse with 2 agents
env = gym.make("rware-tiny-2ag-v2")

# Or directly without explicitly importing rware
env = gym.make("rware:rware-tiny-2ag-v2")
```

You can also specify additional parameters when creating the environment:

```python
# Create a small warehouse with 4 agents, larger sensor range, and more requested shelves
env = gym.make("rware-small-4ag-v2", sensor_range=3, request_queue_size=6)
```

Sources: [README.md:91-107]()

### Environment Information

Once created, you can access information about the environment:

```python
# Number of agents
n_agents = env.n_agents  # e.g., 2

# Action space (tuple with one space per agent)
action_space = env.action_space  # e.g., Tuple(Discrete(5), Discrete(5))

# Observation space (tuple with one space per agent)
observation_space = env.observation_space
```

Sources: [README.md:168-173]()

### Basic Interaction Loop

The following diagram illustrates the basic interaction loop between an agent and the RWARE environment:

**Basic RWARE Environment Interaction Cycle**
```mermaid
sequenceDiagram
    participant Agent as "Agent(s)"
    participant Env as "Warehouse Environment"
    
    Agent->>Env: gym.make("rware-tiny-2ag-v2")
    Env-->>Agent: env
    
    Agent->>Env: env.reset()
    Env-->>Agent: observations, info
    
    loop Interaction
        Agent->>Agent: Select actions
        Agent->>Env: env.step(actions)
        Env->>Env: Process actions
        Env->>Env: Update state
        Env->>Env: Calculate rewards
        Env-->>Agent: observations, rewards, done, truncated, info
        
        opt Visualization
            Agent->>Env: env.render()
            Env-->>Agent: Visual output
        end
        
        alt if done or truncated
            Agent->>Env: env.reset()
            Env-->>Agent: observations, info
        end
    end
    
    Agent->>Env: env.close()
```

Sources: [README.md:179-197](), [rware/warehouse.py:757-803](), [rware/warehouse.py:804-946]()

### Environment Reset and Step

To interact with the environment, you use the `reset()` and `step()` methods:

```python
# Reset the environment
observations, info = env.reset()

# Take a step in the environment
actions = env.action_space.sample()  # e.g., (1, 0) for 2 agents
next_observations, rewards, done, truncated, info = env.step(actions)

# rewards is a list with one value per agent
print(rewards)  # e.g., [0.0, 0.0]

# done is a boolean indicating if the episode is complete
print(done)  # e.g., False
```

Sources: [README.md:179-187](), [rware/warehouse.py:757-803](), [rware/warehouse.py:804-946]()

### Available Environment Configurations

The following table shows some of the available pre-configured environments:

| Environment ID | Description |
|----------------|-------------|
| rware-tiny-2ag-v2 | Tiny warehouse (10x11) with 2 agents |
| rware-small-4ag-v2 | Small warehouse (10x20) with 4 agents |
| rware-medium-6ag-v2 | Medium warehouse (16x20) with 6 agents |
| rware-large-4ag-v2 | Large warehouse (16x29) with 4 agents |
| rware-tiny-2ag-easy-v2 | Tiny warehouse, 2 agents, more shelves requested (2N) |
| rware-medium-6ag-hard-v2 | Medium warehouse, 6 agents, fewer shelves requested (N/2) |

Sources: [README.md:84-98]()

## Environment Components and Interaction

Understanding the relationship between key components of the environment is essential for effective use. The following diagram illustrates the main classes and enumerations involved in the RWARE environment:

**RWARE Environment Components and Interactions**
```mermaid
classDiagram
    class Warehouse {
        +n_agents
        +grid
        +agents[]
        +shelfs[]
        +request_queue
        +goals[]
        +reset()
        +step(actions)
        +render()
    }
    
    class Agent {
        +x, y
        +dir: Direction
        +carrying_shelf
        +has_delivered
        +req_action
    }
    
    class Shelf {
        +x, y
        +in_requested_queue
    }
    
    class Action {
        <<enumeration>>
        NOOP(0)
        FORWARD(1)
        LEFT(2)
        RIGHT(3)
        TOGGLE_LOAD(4)
    }
    
    class Direction {
        <<enumeration>>
        UP(0)
        DOWN(1)
        LEFT(2)
        RIGHT(3)
    }
    
    class RewardType {
        <<enumeration>>
        GLOBAL(0)
        INDIVIDUAL(1)
        TWO_STAGE(2)
    }
    
    class ObservationType {
        <<enumeration>>
        DICT(0)
        FLATTENED(1)
        IMAGE(2)
        IMAGE_DICT(3)
    }
    
    Warehouse "1" *-- "many" Agent
    Warehouse "1" *-- "many" Shelf
    Warehouse --> RewardType
    Warehouse --> ObservationType
    Agent --> Direction
    Agent --> Action: "takes"
    Agent "0..1" --> "0..1" Shelf: "carries"
```

Sources: [rware/warehouse.py:31-56](), [rware/warehouse.py:73-137](), [rware/warehouse.py:140-958]()

## Human Play Interface

The repository includes a dedicated script for interacting with the environment as a human player. This is useful for understanding environment dynamics and debugging agent behavior.

### Running Human Play

To interact with the environment directly, you can use the `human_play.py` script:

```bash
python human_play.py --env rware-tiny-2ag-v2
```

You can also specify additional parameters:

```bash
python human_play.py --env rware-small-4ag-v2 --max_steps 1000 --display_info
```

Sources: [README.md:200-206](), [human_play.py:1-186]()

### Human Play Controls

The following table lists the available controls for the human play interface:

| Key | Action |
|-----|--------|
| Up Arrow | Move current agent forward |
| Left/Right Arrow | Rotate current agent left/right |
| P/L | Pickup/drop shelf |
| SPACE | Do nothing |
| TAB | Change the current agent |
| R | Reset the environment |
| H | Show help |
| D | Toggle display of agent info |
| ESC | Exit |

Sources: [README.md:211-221](), [human_play.py:5-14](), [human_play.py:77-86]()

**Human Play Interaction Flow**
```mermaid
flowchart TB
    Start["human_play.py"]
    Init["Initialize Environment\nInteractiveRWAREEnv"]
    Reset["Reset Environment\nenv.reset()"]
    Render["Render Environment\nenv.render()"]
    KeyboardInput["Capture Keyboard Input\n_key_press()"]
    ProcessAction["Process Action\nAction.FORWARD, Action.LEFT, etc."]
    ExecuteAction["Execute Action\nenv.step(actions)"]
    DisplayInfo["Display Information\n_display_info()"]
    End["Close Environment\nenv.close()"]
    
    Start --> Init
    Init --> Reset
    Reset --> Render
    Render --> KeyboardInput
    
    KeyboardInput --> |"Movement Keys"| ProcessAction
    KeyboardInput --> |"TAB"| ChangeAgent["Change Current Agent"]
    KeyboardInput --> |"R"| ResetEnv["Reset Environment"]
    KeyboardInput --> |"ESC"| End
    KeyboardInput --> |"H"| ShowHelp["Show Help"]
    KeyboardInput --> |"D"| ToggleInfo["Toggle Display Info"]
    
    ProcessAction --> ExecuteAction
    ChangeAgent --> Render
    ResetEnv --> Reset
    ShowHelp --> Render
    ToggleInfo --> Render
    
    ExecuteAction --> |"if display_info"| DisplayInfo
    ExecuteAction --> |"if done"| Reset
    ExecuteAction --> Render
    
    DisplayInfo --> Render
```

Sources: [human_play.py:47-179]()

## Advanced Usage Examples

### Custom Warehouse Layouts

You can create environments with custom layouts using the `layout` parameter:

```python
import gymnasium as gym
import rware

# Define a custom layout where:
# '.' represents highways
# 'x' represents shelf locations
# 'g' represents goal locations
layout = """
.......
...x...
..x.x..
.x...x.
..x.x..
...x...
.g...g.
"""

# Create environment with the custom layout
env = gym.make("rware:rware-tiny-2ag-v2", layout=layout)
```

Sources: [README.md:109-130]()

### Observation Types

The RWARE environment supports different observation types that can be specified when creating the environment. The following diagram illustrates the relationships between different observation types:

**RWARE Observation Types Hierarchy**
```mermaid
flowchart TD
    ObsType["ObservationType Enum"]
    ObsType --> DICT["DICT (0)"]
    ObsType --> FLATTENED["FLATTENED (1)"]
    ObsType --> IMAGE["IMAGE (2)"]
    ObsType --> IMAGE_DICT["IMAGE_DICT (3)"]
    
    DICT --> DictObs["Dictionary Observation\n- self: location, direction, etc.\n- sensors: nearby agents/shelves"]
    FLATTENED --> FlatObs["Flattened Vector\n- Converted from Dictionary"]
    IMAGE --> ImgObs["Image Observation\n- Shelves, Agents, Goals as channels"]
    IMAGE_DICT --> ImgDictObs["Image + Feature Vector\n- Combined observation"]
    
    subgraph "Image Layers"
        ImgLayers["ImageLayer Enum"]
        ImgLayers --> SHELVES["SHELVES (0)"]
        ImgLayers --> REQUESTS["REQUESTS (1)"]
        ImgLayers --> AGENTS["AGENTS (2)"]
        ImgLayers --> AGENT_DIRECTION["AGENT_DIRECTION (3)"]
        ImgLayers --> AGENT_LOAD["AGENT_LOAD (4)"]
        ImgLayers --> GOALS["GOALS (5)"]
        ImgLayers --> ACCESSIBLE["ACCESSIBLE (6)"]
    end
    
    ImgObs -.-> ImgLayers
    ImgDictObs -.-> ImgLayers
```

Sources: [rware/warehouse.py:52-71](), [rware/warehouse.py:352-417]()

### Working with Observations

Depending on the observation type, you'll receive different data structures. Here's how to work with each type:

```python
# Dictionary observation (ObservationType.DICT)
observations, _ = env.reset()
for agent_idx, obs in enumerate(observations):
    agent_location = obs["self"]["location"]
    agent_direction = obs["self"]["direction"]
    agent_carrying = obs["self"]["carrying_shelf"]
    
    # Access sensor data (nearby agents and shelves)
    for sensor_idx, sensor in enumerate(obs["sensors"]):
        has_agent = sensor["has_agent"]
        has_shelf = sensor["has_shelf"]
        shelf_requested = sensor["shelf_requested"]

# Flattened observation (ObservationType.FLATTENED)
# Already a vector, can be directly used in most RL algorithms

# Image observation (ObservationType.IMAGE)
# Contains image layers as specified in image_observation_layers

# Image dictionary observation (ObservationType.IMAGE_DICT)
for agent_idx, obs in enumerate(observations):
    image_data = obs["image"]  # Image layers
    feature_data = obs["features"]  # Feature vector
```

Sources: [rware/warehouse.py:598-744]()

### Example: Complete Training Loop

Here's an example of a complete training loop using the RWARE environment:

```python
import gymnasium as gym
import numpy as np
import rware

# Create the environment
env = gym.make("rware-tiny-2ag-v2")
n_agents = env.n_agents

# Initialize parameters
episodes = 1000
max_steps = 200

for episode in range(episodes):
    # Reset the environment
    observations, _ = env.reset()
    episode_rewards = np.zeros(n_agents)
    
    for step in range(max_steps):
        # Sample random actions (replace with your agent's policy)
        actions = env.action_space.sample()
        
        # Take a step in the environment
        next_observations, rewards, done, truncated, info = env.step(actions)
        
        # Update observations
        observations = next_observations
        
        # Accumulate rewards
        episode_rewards += np.array(rewards)
        
        # Optional: render the environment
        env.render()
        
        # Check if episode is done
        if done or truncated:
            break
    
    print(f"Episode {episode+1}, Rewards: {episode_rewards}")

# Close the environment
env.close()
```

Sources: [README.md:152-197](), [rware/warehouse.py:1043-1054]()

## Common Patterns and Best Practices

### Working with Multi-Agent Environments

Since RWARE is a multi-agent environment, it's important to handle the multi-agent aspects appropriately:

1. **Action Selection**: Provide actions for all agents in each step
2. **Observation Processing**: Process observations for each agent separately
3. **Reward Allocation**: Handle rewards based on the chosen reward type (global, individual, or two-stage)

### Handling Sparse Rewards

The RWARE environment can have sparse rewards, especially in larger warehouses or with fewer requested shelves. Some strategies to handle this:

1. **Curriculum Learning**: Start with smaller, easier environments and gradually increase difficulty
2. **Reward Shaping**: Add auxiliary rewards for intermediate steps (e.g., getting closer to requested shelves)
3. **Exploration Strategies**: Use exploration techniques like intrinsic motivation or count-based exploration

### Visualization and Debugging

To visualize and debug your agent's behavior:

1. Use `env.render()` to visualize the environment during training
2. Use the human play interface to understand environment dynamics
3. Print intermediate observations and actions to debug agent behavior

```python
# Example of debugging output
observations, _ = env.reset()
for agent_idx, obs in enumerate(observations):
    print(f"Agent {agent_idx} observation: {obs}")

actions = env.action_space.sample()
print(f"Actions: {actions}")

next_observations, rewards, done, truncated, info = env.step(actions)
print(f"Rewards: {rewards}")
print(f"Done: {done}")
print(f"Info: {info}")
```

Sources: [README.md:152-197](), [rware/warehouse.py:1043-1054]()

---

This page provides examples and guidance for using the RWARE environment in reinforcement learning applications. For more detailed information about specific components, refer to the related wiki pages listed at the beginning of this document.

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [human_play.py](human_play.py)
- [rware/__init__.py](rware/__init__.py)
- [rware/warehouse.py](rware/warehouse.py)

</details>



This page explains how to get started with the RWARE (Robotic Warehouse) environment, including creating environments, understanding their parameters, and the basic interaction cycle. For more advanced usage patterns and environment customization, see [Environment Types and Registration](#3.2) and [Observation Space](#3.5).

## Creating an Environment

RWARE environments follow the Gymnasium API and can be created using the standard `gym.make()` function.

```python
import gymnasium as gym
import rware

# Create a tiny warehouse environment with 2 agents
env = gym.make("rware-tiny-2ag-v2")

# Alternatively, specify the package directly
env = gym.make("rware:rware-tiny-2ag-v2")
```

### Environment Naming Convention

Environment names follow a structured pattern that specifies the environment's configuration:

```
rware-<size>-<num_agents>ag[-<difficulty>]-v2
```

Where:
- `<size>`: Environment size (tiny, small, medium, large)
- `<num_agents>`: Number of agents (e.g., 2ag for 2 agents)
- `<difficulty>` (optional): Difficulty level (-easy, -hard)
- `v2`: Version number (currently v2 for Gymnasium compatibility)

Examples:
- `rware-tiny-2ag-v2`: Tiny warehouse with 2 agents, normal difficulty
- `rware-small-4ag-v2`: Small warehouse with 4 agents, normal difficulty
- `rware-medium-6ag-hard-v2`: Medium warehouse with 6 agents, hard difficulty

Sources: [rware/__init__.py:22-39](), [README.md:85-98]()

### Custom Parameters

You can customize environment parameters by passing additional arguments to `gym.make()`:

```python
# Create environment with extended sensor range and larger request queue
env = gym.make("rware-tiny-2ag-v2", 
               sensor_range=3,
               request_queue_size=6)
```

Sources: [README.md:100-107]()

### Custom Layout

For more specialized scenarios, you can define a custom warehouse layout:

```python
layout = """
.......
...x...
..x.x..
.x...x.
..x.x..
...x...
.g...g.
"""
env = gym.make("rware:rware-tiny-2ag-v2", layout=layout)
```

Where:
- `.` represents a highway (empty space)
- `x` represents a shelf location
- `g` represents a goal location

Sources: [README.md:109-129](), [rware/warehouse.py:328-350]()

## Basic Interaction Cycle

The RWARE environment follows the standard Gymnasium interaction cycle:

```mermaid
sequenceDiagram
    participant Agent as "Your Code"
    participant Env as "RWARE Environment"
    
    Agent->>Env: gym.make("rware-tiny-2ag-v2")
    Env-->>Agent: Environment instance
    
    Agent->>Env: env.reset()
    Env-->>Agent: (observations, info)
    
    loop Episode
        Agent->>Agent: Decide actions based on observations
        Agent->>Env: env.step(actions)
        Env-->>Agent: (next_observations, rewards, done, truncated, info)
        
        Agent->>Env: env.render()
        Env-->>Agent: Visual output
        
        alt If done or truncated
            Agent->>Env: env.reset()
            Env-->>Agent: (observations, info)
        end
    end
    
    Agent->>Env: env.close()
```

Sources: [README.md:178-197](), [rware/warehouse.py:757-946]()

### Key Environment Methods

1. **Reset**: Initialize the environment at the beginning of an episode
   ```python
   observations, info = env.reset()
   # observations is a tuple with one observation per agent
   ```

2. **Step**: Execute actions and advance the environment
   ```python
   actions = env.action_space.sample()  # Get random actions
   next_obs, rewards, done, truncated, info = env.step(actions)
   # rewards is a list with one reward per agent
   # done is a single boolean indicating if the episode is complete
   ```

3. **Render**: Visualize the current state
   ```python
   env.render()  # Display the environment
   ```

4. **Close**: Clean up resources
   ```python
   env.close()  # Close the environment
   ```

Sources: [README.md:178-197](), [rware/warehouse.py:757-946]()

## Understanding Spaces

### Accessing Basic Properties

```python
# Number of agents in the environment
n_agents = env.n_agents  # e.g., 2

# Action space (one space per agent)
action_space = env.action_space  # e.g., Tuple(Discrete(5), Discrete(5))

# Observation space (one space per agent)
observation_space = env.observation_space
```

Sources: [README.md:168-176]()

### Action Space

Each agent has a discrete action space with the following actions:

| Action Value | Enum         | Description                        |
|--------------|--------------|----------------------------------- |
| 0            | NOOP         | No operation                       |
| 1            | FORWARD      | Move forward in current direction  |
| 2            | LEFT         | Turn left (rotate counter-clockwise)|
| 3            | RIGHT        | Turn right (rotate clockwise)      |
| 4            | TOGGLE_LOAD  | Load/unload shelf                  |

Example of using actions:
```python
# Import action enum if needed
from rware.warehouse import Action

# Create action array (one action per agent)
actions = [Action.FORWARD.value, Action.RIGHT.value]  # For 2 agents
next_obs, rewards, done, truncated, info = env.step(actions)
```

Sources: [rware/warehouse.py:31-36](), [README.md:49-54]()

### Observation Space

The observation type depends on how the environment was configured:

1. **Dictionary Observation** (default)
   - Contains structured information about agent's state and surroundings
   - Includes agent location, direction, shelf status, etc.

2. **Flattened Observation**
   - A 1D vector representation of the dictionary observation

3. **Image Observation**
   - Grid-based representation of the warehouse
   - Multiple channels for different entity types (shelves, agents, etc.)

4. **Image Dictionary Observation**
   - Combination of image observation and feature vector

The observation content also depends on the agent's sensor range, which determines how far each agent can "see" around itself.

Sources: [rware/warehouse.py:52-56](), [rware/warehouse.py:352-427]()

## Environment Components

```mermaid
classDiagram
    class Warehouse {
        +int n_agents
        +List~Agent~ agents
        +List~Shelf~ shelfs
        +List~Shelf~ request_queue
        +reset()
        +step(actions)
        +render()
    }
    
    class Agent {
        +int x, y
        +Direction dir
        +Shelf carrying_shelf
        +Action req_action
        +req_location()
        +req_direction()
    }
    
    class Shelf {
        +int x, y
        +bool in_request_queue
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
    
    Warehouse "1" *-- "n" Agent: contains
    Warehouse "1" *-- "m" Shelf: contains
    Agent "0..1" -- "0..1" Shelf: carries
    Agent --> Action: uses
    Agent --> Direction: has
```

Sources: [rware/warehouse.py:31-140]()

## Complete Example

Here's a complete example that demonstrates basic usage of the RWARE environment:

```python
import gymnasium as gym
import numpy as np
import rware

# Create a tiny warehouse environment with 2 agents
env = gym.make("rware-tiny-2ag-v2", render_mode="human")

# Reset the environment to get initial observations
observations, info = env.reset()

# Run for a fixed number of steps
for _ in range(100):
    # Select random actions for each agent
    actions = env.action_space.sample()
    
    # Execute actions in the environment
    next_observations, rewards, done, truncated, info = env.step(actions)
    
    # Render the environment
    env.render()
    
    # Print rewards
    print(f"Rewards: {rewards}")
    
    # Check if episode is done
    if done or truncated:
        print("Episode finished")
        observations, info = env.reset()
    else:
        observations = next_observations

# Close the environment
env.close()
```

Sources: [README.md:149-197](), [rware/warehouse.py:1043-1054]()

## Human Play Mode

For better understanding the environment dynamics, you can also play it manually using the human play mode:

```bash
python human_play.py --env rware-tiny-2ag-v2
```

Controls:
- Arrow keys: Move and rotate the selected agent
- P/L: Pickup/drop shelf
- TAB: Switch between agents
- R: Reset the environment
- H: Show help

See [Human Play](#6.2) for more details on this interactive mode.

Sources: [README.md:200-221](), [human_play.py:1-185]()

---

# Page: Human Play

# Human Play

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [human_play.py](human_play.py)
- [rware/warehouse.py](rware/warehouse.py)

</details>



This document explains how to use the Human Play feature of the RWARE environment, which allows users to interactively control agents in the Robotic Warehouse simulation. Using the Human Play mode is an excellent way to understand the environment dynamics, test strategies, and debug agent behaviors.

## Purpose and Scope

The Human Play mode provides an interactive interface for users to manually control agents in the RWARE environment one at a time. It allows for:

- Direct control of agent actions (movement, rotation, shelf manipulation)
- Switching between agents
- Real-time visualization of the environment
- Tracking rewards and episode progress

For information about the core environment, see [Core Environment](#3), and for basic usage of the environment in reinforcement learning applications, see [Basic Usage](#6.1).

## How to Run Human Play

You can start the Human Play mode by running the `human_play.py` script from the command line:

```bash
python human_play.py --env rware-tiny-2ag-v2
```

The script accepts the following command line arguments:

| Argument | Description | Default |
|----------|-------------|---------|
| `--env` | The name of the RWARE environment to use | `rware-tiny-2ag-v2` |
| `--max_steps` | Maximum number of steps per episode | `500` |
| `--display_info` | Flag to display agent information after each step | `False` |

Sources: [human_play.py:16-44](), [README.md:200-220]()

## Interface and Controls

The Human Play interface uses keyboard controls to interact with the environment. The following controls are available:

| Key | Action |
|-----|--------|
| Up Arrow | Move the current agent forward |
| Left/Right Arrow | Rotate the current agent left/right |
| P/L | Pickup/drop shelf (toggle load) |
| SPACE | Do nothing (NOOP action) |
| TAB | Change the current agent (cycles through all agents) |
| R | Reset the environment and start a new episode |
| H | Show help text |
| D | Toggle display of agent info after each step |
| ESC | Exit the Human Play mode |

When a key is pressed, the corresponding action is applied only to the currently selected agent. Other agents perform the NOOP action by default.

Sources: [human_play.py:77-87](), [human_play.py:115-148](), [README.md:211-220]()

## Interaction Flow

The diagram below illustrates the interaction flow between the user, the interactive environment, and the underlying RWARE environment:

```mermaid
sequenceDiagram
    actor User
    participant Interactive as "InteractiveRWAREEnv"
    participant Env as "Warehouse Environment"
    participant Renderer as "Viewer"
    
    User->>Interactive: Start (python human_play.py)
    Interactive->>Env: Create environment
    Interactive->>Env: Reset environment
    Env-->>Interactive: Initial observations
    Interactive->>Renderer: Render environment
    Renderer-->>User: Visual display
    
    loop Until ESC pressed
        User->>Interactive: Press key
        alt Action key (Up, Left, Right, P/L, Space)
            Interactive->>Interactive: Set current_action
            Interactive->>Env: Step with actions
            Env-->>Interactive: New obs, rewards, done
            Interactive->>Renderer: Render updated state
            Renderer-->>User: Updated visual display
            Interactive->>User: Display info (if enabled)
        else TAB key
            Interactive->>Interactive: Switch to next agent
            Interactive->>User: Display current agent info
        else R key
            Interactive->>Env: Reset environment
            Env-->>Interactive: Initial observations
            Interactive->>Renderer: Render environment
            Renderer-->>User: Visual display
        else H key
            Interactive->>User: Display help information
        else D key
            Interactive->>Interactive: Toggle display_info
        else ESC key
            Interactive->>Interactive: Set running to false
        end
    end
    
    Interactive->>Env: Close environment
```

Sources: [human_play.py:150-179]()

## Key Processing Flow

This diagram shows how keyboard inputs are processed and mapped to actions in the `InteractiveRWAREEnv` class:

```mermaid
flowchart TD
    KeyInput["Keyboard Input\n(_key_press method)"] --> KeyCheck{"Which key?"}
    
    KeyCheck -->|"Up Arrow"| Forward["current_action = Action.FORWARD"]
    KeyCheck -->|"Left Arrow"| Left["current_action = Action.LEFT"]
    KeyCheck -->|"Right Arrow"| Right["current_action = Action.RIGHT"]
    KeyCheck -->|"P/L"| ToggleLoad["current_action = Action.TOGGLE_LOAD"]
    KeyCheck -->|"Space"| NoOp["current_action = Action.NOOP"]
    
    KeyCheck -->|"Tab"| SwitchAgent["current_action = None\nIncrement current_agent_index"]
    KeyCheck -->|"R"| Reset["current_action = None\nreset = True"]
    KeyCheck -->|"H"| Help["current_action = None\nCall _help()"]
    KeyCheck -->|"D"| ToggleInfo["current_action = None\nToggle display_info"]
    KeyCheck -->|"ESC"| Exit["running = False"]
    
    Forward --> Cycle["Action processed in _cycle method"]
    Left --> Cycle
    Right --> Cycle
    ToggleLoad --> Cycle
    NoOp --> Cycle
    
    SwitchAgent --> Cycle
    Reset --> Cycle
    Help --> Cycle
    ToggleInfo --> Cycle
    Exit --> Cycle
```

Sources: [human_play.py:115-148](), [rware/warehouse.py:31-36]()

## Implementation Details

The Human Play feature is implemented in the `InteractiveRWAREEnv` class in [human_play.py](), which wraps the RWARE environment and handles keyboard inputs. Here's how it works:

1. On initialization:
   - Creates a Warehouse environment instance with `render_mode="human"`
   - Sets up initial state variables
   - Registers the `_key_press` method as the key press callback for the renderer window
   - Calls the `_cycle` method to start the main loop

2. The main loop (`_cycle`):
   - Continuously renders the environment
   - Handles environment resets
   - Executes actions based on user input
   - Tracks episode progress and rewards

3. Key press handling (`_key_press`):
   - Maps keyboard inputs to agent actions or control commands
   - Updates the `current_action` variable or performs immediate control actions

4. Agent control:
   - Only one agent is controlled at a time (the "current agent")
   - The TAB key allows cycling through available agents
   - Actions are only applied to the current agent; other agents perform NOOP

5. Information display:
   - Can show/hide agent observations, rewards, and position after each step
   - Provides help text on demand
   - Displays episodic returns when an episode ends

Sources: [human_play.py:47-179]()

## Object Relationships

The following diagram shows how the `InteractiveRWAREEnv` class interacts with the core RWARE environment and its components:

```mermaid
classDiagram
    class InteractiveRWAREEnv {
        +env: Warehouse
        +n_agents: int
        +current_agent_index: int
        +current_action: Action
        +t: int
        +ep_returns: np.array
        +reset: bool
        +display_info: bool
        +running: bool
        +_key_press(k, mod)
        +_cycle()
        +_help()
        +_get_current_agent_info()
        +_display_info(obss, rews, done)
        +_increment_current_agent_index(index)
    }
    
    class Warehouse {
        +agents: List[Agent]
        +shelfs: List[Shelf]
        +grid: np.array
        +step(actions)
        +reset()
        +render()
        +close()
    }
    
    class Agent {
        +id: int
        +x: int
        +y: int
        +dir: Direction
        +carrying_shelf: Shelf
        +req_action: Action
    }
    
    class Viewer {
        +render(env)
        +window
        +close()
    }
    
    InteractiveRWAREEnv --> Warehouse: "wraps"
    Warehouse --> Agent: "contains"
    Warehouse --> Viewer: "uses for rendering"
    InteractiveRWAREEnv ..> Agent: "accesses current agent"
    Viewer --> InteractiveRWAREEnv: "sends key events"
```

Sources: [human_play.py:47-179](), [rware/warehouse.py:140-962]()

## Example Usage

Here's an example of a complete interaction session with the Human Play interface:

1. Start the Human Play mode:
   ```bash
   python human_play.py --env rware-small-4ag-v2 --display_info
   ```

2. The environment will appear with 4 agents. Agent 1 is initially selected.

3. Use the arrow keys to move and rotate Agent 1, trying to navigate to a shelf.

4. Press P to pick up a shelf when positioned under it.

5. Navigate the agent (now carrying a shelf) to a goal location.

6. Press L to drop the shelf at the goal location, potentially earning a reward.

7. Press TAB to switch to Agent 2 and repeat similar actions with this agent.

8. Press R to reset the environment if you want to start over.

9. Press ESC when done to exit the program.

Sources: [human_play.py:150-179](), [README.md:200-220]()

## Tips for Effective Human Play

1. **Learn the layout**: Take some time to understand the warehouse layout, including the locations of shelves and goal areas.

2. **Use agent switching strategically**: Switch between agents to control different parts of the warehouse simultaneously.

3. **Watch for requested shelves**: Only requested shelves (highlighted in the rendering) provide rewards when delivered to goal locations.

4. **Manage traffic**: Be mindful of agent collisions and try to create efficient movement patterns.

5. **Return shelves**: After delivering a requested shelf, you need to return it to an empty space so it can be used again.

6. **Use the display info**: Turn on the `--display_info` flag to get feedback about agent observations and rewards.

Sources: [README.md:200-220](), [rware/warehouse.py:807-945]()

## Conclusion

The Human Play mode is a valuable tool for understanding the RWARE environment and developing intuition about effective agent strategies. By directly controlling agents, you can gain insights into the challenges of the task and the dynamics of multi-agent coordination, which can inform the design and development of reinforcement learning algorithms for this environment.

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.gitignore](.gitignore)
- [tests/test_env.py](tests/test_env.py)
- [tests/test_movement.py](tests/test_movement.py)

</details>



This page provides an overview of the testing framework and development practices for the RWARE (Robotic Warehouse) environment. It covers how to run existing tests, explains the test structure, and provides guidance for extending the test suite when adding new features.

For information about basic usage of the environment, see [Usage Examples](#6). For details about the core environment components, see [Core Environment](#3).

## Testing Framework

The RWARE environment uses pytest as its primary testing framework. Tests are organized in the `tests/` directory, with separate modules focusing on specific aspects of the environment's functionality.

```mermaid
flowchart TD
    subgraph "Testing Framework"
        pytest["pytest"]
        fixtures["Test Fixtures"]
        assertions["Assertions"]
    end
    
    subgraph "Test Categories"
        movement["Movement Tests"]
        env["Environment Tests"]
        goals["Goals Tests"]
        wrappers["Wrappers Tests"]
    end
    
    subgraph "Test Fixtures"
        single["Single Agent"]
        two["Two Agents"]
        three["Three Agents"]
        four["Four Agents"]
        five["Five Agents"]
    end
    
    pytest --> fixtures
    pytest --> assertions
    
    fixtures --> single
    fixtures --> two
    fixtures --> three
    fixtures --> four
    fixtures --> five
    
    pytest --> movement
    pytest --> env
    pytest --> goals
    pytest --> wrappers
```

Sources: [tests/test_movement.py:14-47](), [tests/test_env.py:16-39]()

### Test Organization

The test suite is organized into several key modules:

| Test Module | Primary Focus | Key Components Tested |
|-------------|---------------|----------------------|
| `test_movement.py` | Agent movement | Movement in all directions, collisions, shelf interactions |
| `test_env.py` | Environment functionality | Observation spaces, action spaces, time limits, reproducibility |
| `test_goals.py` | Goal-oriented behavior | Request handling, reward calculation, goal completion |
| `test_wrappers.py` | Observation/action wrappers | Wrapper functionality, compatibility |

### Test Fixtures

The tests use pytest fixtures to create standardized environment configurations for testing. These fixtures range from single-agent to multi-agent setups:

```python
@pytest.fixture
def env_single_agent():
    env = Warehouse(3, 8, 3, 1, 0, 1, 5, None, None, RewardType.GLOBAL)
    env.reset()
    return env

@pytest.fixture
def env_two_agents():
    env = Warehouse(3, 8, 3, 2, 0, 1, 5, None, None, RewardType.GLOBAL)
    env.reset()
    return env
```

Sources: [tests/test_movement.py:14-26]()

## Running Tests

To run the full test suite, use the following command from the project root:

```bash
python -m pytest
```

To run specific test modules:

```bash
python -m pytest tests/test_movement.py
python -m pytest tests/test_env.py
```

To run a specific test:

```bash
python -m pytest tests/test_movement.py::test_simple_movement_down
```

## Movement Testing

Movement tests verify the core mechanics of agent movement and interactions in the warehouse environment. 

```mermaid
classDiagram
    class MovementTests {
        test_simple_movement_*()
        test_movement_under_shelf()
        test_wall_collision_*()
        test_head_collision_*()
        test_chain_movement_*()
        test_circle_chain_movement_*()
        test_turn_*()
        test_pickup_and_carry_*()
    }
    
    class CollisionTests {
        test_simple_wall_collision_*()
        test_head_collision_*()
    }
    
    class ShelfInteractionTests {
        test_simple_carrying()
        test_simple_carrying_collision()
        test_simple_carrying_chain()
        test_pickup_and_carry_*()
    }
    
    MovementTests <|-- CollisionTests
    MovementTests <|-- ShelfInteractionTests
```

Sources: [tests/test_movement.py:50-621]()

### Agent Movement Tests

Basic movement tests verify that agents move correctly in all four directions (up, down, left, right) and that turning left and right changes the agent's direction as expected.

```python
def test_simple_movement_down(env_single_agent):
    env = env_single_agent
    env.agents[0].x = 4  # should place it in the middle (empty space)
    env.agents[0].y = 25
    env.agents[0].dir = Direction.DOWN
    env._recalc_grid()
    env.step([Action.FORWARD])
    assert env.agents[0].x == 4
    assert env.agents[0].y == 26
```

Each direction (UP, DOWN, LEFT, RIGHT) is tested to ensure agents move correctly.

Sources: [tests/test_movement.py:50-99]()

### Collision Tests

Collision tests verify that:

1. Agents cannot move through walls:

```python
def test_simple_wall_collision_up(env_single_agent):
    env = env_single_agent
    env.agents[0].x = 4  # should place it in the middle (empty space)
    env.agents[0].y = 0
    env.agents[0].dir = Direction.UP
    env._recalc_grid()
    env.step([Action.FORWARD])
    assert env.agents[0].x == 4
    assert env.agents[0].y == 0  # Position unchanged due to wall collision
```

2. Agents cannot move through each other (head-on collisions):

```python
def test_head_collision_0(env_two_agents):
    env = env_two_agents
    env.agents[0].x = 4
    env.agents[0].y = 25
    env.agents[0].dir = Direction.RIGHT
    env.agents[1].x = 5  # should place it next to the other
    env.agents[1].y = 25
    env.agents[1].dir = Direction.LEFT
    env._recalc_grid()
    env.step([Action.FORWARD, Action.FORWARD])
    # Both agents stay in place due to head-on collision
    assert env.agents[0].x == 4
    assert env.agents[0].y == 25
    assert env.agents[1].x == 5
    assert env.agents[1].y == 25
```

Sources: [tests/test_movement.py:116-245]()

### Chain and Circle Movement Tests

More complex movement scenarios are tested, including:

1. Chain movements, where one agent pushes another:

```python
def test_chain_movement_1(env_two_agents):
    env = env_two_agents
    env.agents[0].x = 3
    env.agents[0].y = 25
    env.agents[0].dir = Direction.RIGHT
    env.agents[1].x = 4
    env.agents[1].y = 25
    env.agents[1].dir = Direction.RIGHT
    env._recalc_grid()
    env.step([Action.FORWARD, Action.FORWARD])
    # First agent moves and pushes the second agent
    assert env.agents[0].x == 4
    assert env.agents[0].y == 25
    assert env.agents[1].x == 5
    assert env.agents[1].y == 25
```

2. Circle chain movements, where agents form a loop:

```python
def test_circle_chain_movement_0(env_four_agents):
    env = env_four_agents
    # Position agents in a circle, each facing clockwise
    env.agents[0].x = 3
    env.agents[0].y = 25
    env.agents[0].dir = Direction.RIGHT
    env.agents[1].x = 4
    env.agents[1].y = 25
    env.agents[1].dir = Direction.UP
    env.agents[2].x = 4
    env.agents[2].y = 24
    env.agents[2].dir = Direction.LEFT
    env.agents[3].x = 3
    env.agents[3].y = 24
    env.agents[3].dir = Direction.DOWN
    env._recalc_grid()
    env.step(4 * [Action.FORWARD])
    # All agents move in a circular pattern
    assert env.agents[0].x == 4
    assert env.agents[0].y == 25
    assert env.agents[1].x == 4
    assert env.agents[1].y == 24
    assert env.agents[2].x == 3
    assert env.agents[2].y == 24
    assert env.agents[3].x == 3
    assert env.agents[3].y == 25
```

Sources: [tests/test_movement.py:248-386]()

### Shelf Interaction Tests

Tests for shelf interactions verify:

1. Picking up and carrying shelves:

```python
def test_simple_carrying(env_single_agent):
    env = env_single_agent
    env.agents[0].x = env.shelfs[0].x = 4
    env.agents[0].y = env.shelfs[0].y = 25
    env.agents[0].dir = Direction.DOWN
    env.agents[0].carrying_shelf = env.shelfs[0]
    env._recalc_grid()
    env.step([Action.FORWARD])
    # Agent moves and brings the shelf with it
    assert env.agents[0].x == 4
    assert env.agents[0].y == 26
    assert env.shelfs[0].x == 4
    assert env.shelfs[0].y == 26
```

2. Multiple agents carrying shelves and moving in sequence:

```python
def test_simple_carrying_chain(env_two_agents):
    env = env_two_agents
    env.agents[0].x = env.shelfs[0].x = 3
    env.agents[0].y = env.shelfs[0].y = 25
    env.agents[0].dir = Direction.RIGHT
    env.agents[1].x = env.shelfs[1].x = 4
    env.agents[1].y = env.shelfs[1].y = 25
    env.agents[1].dir = Direction.RIGHT
    env.agents[0].carrying_shelf = env.shelfs[0]
    env.agents[1].carrying_shelf = env.shelfs[1]
    env._recalc_grid()
    env.step(2 * [Action.FORWARD])
    # Both agents move with their shelves
    assert env.agents[0].x == 4
    assert env.agents[0].y == 25
    assert env.shelfs[0].x == 4
    assert env.shelfs[0].y == 25
    assert env.agents[1].x == 5
    assert env.agents[1].y == 25
    assert env.shelfs[1].x == 5
    assert env.shelfs[1].y == 25
```

3. The `TOGGLE_LOAD` action for picking up and setting down shelves:

```python
def test_pickup_and_carry_0(env_single_agent):
    env = env_single_agent
    env.agents[0].x = 3
    env.agents[0].y = 25
    env.agents[0].dir = Direction.LEFT
    env._recalc_grid()
    env.step([Action.FORWARD])
    env.step([Action.TOGGLE_LOAD])  # Pick up shelf
    assert env.agents[0].carrying_shelf is not None
    shelf = env.agents[0].carrying_shelf
    assert shelf.x == 2
    assert shelf.y == 25
    # Move with the shelf
    env.step([Action.LEFT])
    env.step([Action.LEFT])
    env.step([Action.FORWARD])
    assert env.agents[0].x == 3
    assert env.agents[0].y == 25
    assert shelf.x == 3
    assert shelf.y == 25
```

Sources: [tests/test_movement.py:501-621]()

## Environment Testing

The environment tests verify the correctness of the Warehouse environment configuration, observation spaces, action spaces, and deterministic behavior.

```mermaid
flowchart TD
    subgraph "Environment Tests"
        grid["Grid Configuration"]
        action["Action Space"]
        obs["Observation Space"]
        inactivity["Inactivity/Time Limits"]
        fast["Fast Observations"]
        repro["Reproducibility"]
    end
    
    subgraph "Grid Tests"
        grid --> grid_size["test_grid_size()"]
    end
    
    subgraph "Action Space Tests"
        action --> action_space0["test_action_space_0()"]
        action --> action_space1["test_action_space_1()"]
        action --> action_space2["test_action_space_2()"]
        action --> action_space3["test_action_space_3()"]
    end
    
    subgraph "Observation Space Tests"
        obs --> obs_space0["test_obs_space_0()"]
        obs --> obs_space1["test_obs_space_1()"]
        obs --> obs_space2["test_obs_space_2()"]
        obs --> obs_space3["test_obs_space_3()"]
        obs --> obs_space4["test_obs_space_4()"]
    end
    
    subgraph "Inactivity Tests"
        inactivity --> inactivity0["test_inactivity_0()"]
        inactivity --> inactivity1["test_inactivity_1()"]
        inactivity --> inactivity2["test_inactivity_2()"]
        inactivity --> time_limit["test_time_limit()"]
    end
    
    subgraph "Fast Observation Tests"
        fast --> fast_obs0["test_fast_obs_0()"]
        fast --> fast_obs1["test_fast_obs_1()"]
        fast --> fast_obs2["test_fast_obs_2()"]
    end
    
    subgraph "Reproducibility Tests"
        repro --> reproducibility["test_reproducibility()"]
    end
```

Sources: [tests/test_env.py:42-600]()

### Grid Configuration Tests

Tests verify that the environment's grid is correctly sized based on configuration parameters:

```python
def test_grid_size():
    env = Warehouse(
        shelf_columns=1,
        column_height=3,
        shelf_rows=3,
        n_agents=1,
        msg_bits=0,
        sensor_range=1,
        request_queue_size=5,
        max_inactivity_steps=None,
        max_steps=None,
        reward_type=RewardType.GLOBAL,
    )
    assert env.grid_size == (14, 4)
    env = Warehouse(
        shelf_columns=3,
        column_height=3,
        shelf_rows=3,
        n_agents=1,
        msg_bits=0,
        sensor_range=1,
        request_queue_size=5,
        max_inactivity_steps=None,
        max_steps=None,
        reward_type=RewardType.GLOBAL,
    )
    assert env.grid_size == (14, 10)
```

Sources: [tests/test_env.py:42-68]()

### Action Space Tests

Tests verify that action spaces are correctly configured, especially with varying parameters:

1. Action spaces with different numbers of agents:

```python
def test_action_space_0():
    env = Warehouse(
        shelf_columns=1,
        column_height=3,
        shelf_rows=3,
        n_agents=2,
        msg_bits=0,
        sensor_range=1,
        request_queue_size=5,
        max_inactivity_steps=None,
        max_steps=None,
        reward_type=RewardType.GLOBAL,
    )
    env.reset()
    assert env.action_space == gym.spaces.Tuple(2 * (gym.spaces.Discrete(len(Action)),))
    env.step(env.action_space.sample())
```

2. Action spaces with message bits:

```python
def test_action_space_1():
    env = Warehouse(
        shelf_columns=1,
        column_height=3,
        shelf_rows=3,
        n_agents=2,
        msg_bits=1,  # Add 1 message bit
        sensor_range=1,
        request_queue_size=5,
        max_inactivity_steps=None,
        max_steps=None,
        reward_type=RewardType.GLOBAL,
    )
    env.reset()
    assert env.action_space == gym.spaces.Tuple(
        2 * (gym.spaces.MultiDiscrete([len(Action), 2]),)
    )
    env.step(env.action_space.sample())
```

Sources: [tests/test_env.py:71-146]()

### Observation Space Tests

Tests verify observation spaces for different configurations:

1. Dictionary observation spaces:

```python
def test_obs_space_0():
    env = Warehouse(
        # ... parameters ...
        observation_type=ObservationType.DICT,
    )
    obs, _ = env.reset()
    for i in range(env.unwrapped.n_agents):
        for key in env.observation_space[i]["self"].keys():
            if key == "direction":
                # direction is not considered 'contained' by gym if onehot
                continue
            else:
                assert env.observation_space[i]["self"][key].contains(obs[i]["self"][key])
```

2. Flattened observation spaces:

```python
def test_obs_space_1():
    env = Warehouse(
        # ... parameters ...
    )
    obs, _ = env.reset()
    for _ in range(200):
        obs, _, _, _, _ = env.step(env.action_space.sample())
        assert env.observation_space.contains(obs)
```

3. Image and image dictionary observation spaces:

```python
def test_obs_space_3():
    env = Warehouse(
        # ... parameters ...
        observation_type=ObservationType.IMAGE,
    )
    obs, _ = env.reset()
    for _ in range(200):
        obs, _, _, _, _ = env.step(env.action_space.sample())
        assert env.observation_space.contains(obs)
```

Sources: [tests/test_env.py:149-333]()

### Inactivity and Time Limit Tests

Tests verify that the environment correctly terminates when:

1. Agents are inactive for too long:

```python
def test_inactivity_0(env_0):
    env = env_0
    for i in range(9):
        _, _, done, _, _ = env.step([Action.NOOP])
        assert not done
    _, _, done, _, _ = env.step([Action.NOOP])
    assert done
```

2. The environment reaches its maximum number of steps:

```python
@pytest.mark.parametrize("time_limit,", [1, 100, 200])
def test_time_limit(time_limit):
    env = Warehouse(
        # ... parameters ...
        max_steps=time_limit,
    )
    env.reset()
    for _ in range(time_limit - 1):
        _, _, done, _, _ = env.step(env.action_space.sample())
        assert not done
    _, _, done, _, _ = env.step(env.action_space.sample())
    assert done
```

Sources: [tests/test_env.py:336-403]()

### Fast Observation Tests

Tests verify that the fast observation optimization produces the same results as the standard observation method:

```python
def test_fast_obs_0():
    env = Warehouse(
        # ... parameters ...
        observation_type=ObservationType.DICT,
    )
    env.reset()
    slow_obs_space = env.observation_space
    for _ in range(10):
        slow_obs = [env._make_obs(agent) for agent in env.agents]
        env._use_fast_obs()
        fast_obs = [env._make_obs(agent) for agent in env.agents]
        assert len(fast_obs) == 2
        assert len(slow_obs) == 2
        flattened_slow = [
            gym.spaces.flatten(osp, obs) for osp, obs in zip(slow_obs_space, slow_obs)
        ]
        for i in range(len(fast_obs)):
            assert list(fast_obs[i]) == list(flattened_slow[i])
        env._use_slow_obs()
        env.step(env.action_space.sample())
```

Sources: [tests/test_env.py:406-512]()

### Reproducibility Tests

Tests verify that the environment produces consistent results when using the same random seed:

```python
def test_reproducibility(env_0):
    env = env_0
    episodes_per_seed = 5
    for seed in range(5):
        # First run
        obss1, grid1, highways1, request_queue1 = [], [], [], []
        player_x1, player_y1, player_carrying1, player_has_delivered1 = [], [], [], []
        env.seed(seed)
        # Collect data from multiple episodes
        # ... (data collection code)
        
        # Second run with same seed
        obss2, grid2, highways2, request_queue2 = [], [], [], []
        player_x2, player_y2, player_carrying2, player_has_delivered2 = [], [], [], []
        env.seed(seed)
        # Collect data again
        # ... (data collection code)
        
        # Compare the two runs to verify they are identical
        for i, (obs1, obs2) in enumerate(zip(obss1, obss2)):
            assert np.array_equal(
                obs1, obs2
            ), f"Observations of env not identical for episode {i} with seed {seed}"
        # ... (additional comparisons)
```

Sources: [tests/test_env.py:515-600]()

## Development Guidelines

When contributing to the RWARE codebase, follow these guidelines to maintain code quality and consistency.

### Code Style

The project uses EditorConfig to maintain consistent code style:

- Use 4-space indentation for Python files
- Use UTF-8 encoding
- Use Unix-style line endings (LF)

Sources: [.editorconfig:1-29]()

### Writing New Tests

When adding new features to the environment, follow these steps to write effective tests:

1. Identify the component or behavior to test
2. Create a test fixture if needed (or use existing fixtures)
3. Write test cases that verify expected behavior
4. Include assertions to check results
5. Run tests to verify they pass

Example test structure:

```python
def test_new_feature(env_fixture):
    # 1. Set up the test conditions
    env = env_fixture
    env.agents[0].x = 5
    env.agents[0].y = 10
    env._recalc_grid()
    
    # 2. Perform the action being tested
    env.step([Action.SOME_ACTION])
    
    # 3. Assert expected outcomes
    assert env.agents[0].x == expected_x
    assert env.agents[0].y == expected_y
```

### Continuous Integration

The repository includes configuration for continuous integration, which automatically runs tests when changes are pushed. Make sure your changes pass all tests before submitting a pull request.

## Extending the Test Suite

When adding new functionality to the warehouse environment, you should extend the test suite accordingly. Key areas to test include:

1. **Agent Behavior**: Tests for new agent actions or capabilities
2. **Environment Configuration**: Tests for new environment parameters or settings
3. **Observation Types**: Tests for new observation representations
4. **Reward Functions**: Tests for new reward mechanisms
5. **Edge Cases**: Tests for boundary conditions and potential failure modes

---

# Page: Movement Testing

# Movement Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rware/warehouse.py](rware/warehouse.py)
- [tests/test_movement.py](tests/test_movement.py)

</details>



## Purpose and Scope

This document details the testing framework and test cases for agent movement mechanics in the RWARE (Robotic Warehouse) environment. Movement testing verifies that agents can navigate the warehouse environment correctly, including basic directional movement, handling of collisions with walls and other agents, chain movements, and interactions with shelves. For information about the general environment testing, see [Environment Testing](#7.2), and for tests related to goal-oriented behavior, see [Goals Testing](#7.3).

Sources: [tests/test_movement.py:1-12]()

## Movement Mechanics Overview

The RWARE environment implements a grid-based movement system where agents can move in four cardinal directions and interact with shelves. Movement testing ensures that all these mechanics work as expected.

```mermaid
flowchart TD
    subgraph "Agent Actions"
        A1["Action.NOOP"] --> NM["No Movement"]
        A2["Action.FORWARD"] --> FM["Move in Current Direction"]
        A3["Action.LEFT"] --> LT["Rotate Left"]
        A4["Action.RIGHT"] --> RT["Rotate Right"]
        A5["Action.TOGGLE_LOAD"] --> TL["Pick Up/Put Down Shelf"]
    end
    
    subgraph "Direction States"
        D1["Direction.UP"]
        D2["Direction.DOWN"]
        D3["Direction.LEFT"]
        D4["Direction.RIGHT"]
    end
    
    subgraph "Movement Resolution"
        FM --> CR["Collision Resolution"]
        CR --> WC["Wall Check"]
        CR --> AC["Agent Collision Check"]
        CR --> SC["Shelf Collision Check"]
        CR --> MC["Movement Commitment"]
    end
    
    D1 & D2 & D3 & D4 --> FM
    LT --> D1 & D2 & D3 & D4
    RT --> D1 & D2 & D3 & D4
```

**Diagram: Movement System Components and Flow**

Sources: [rware/warehouse.py:31-36](), [rware/warehouse.py:39-44](), [rware/warehouse.py:804-877]()

### Key Movement Components

The movement system is defined by the following key components in the codebase:

| Component | Description | Code Reference |
|-----------|-------------|----------------|
| `Direction` enum | Defines the four possible directions agents can face (UP, DOWN, LEFT, RIGHT) | [rware/warehouse.py:39-44]() |
| `Action` enum | Defines possible actions agents can take (NOOP, FORWARD, LEFT, RIGHT, TOGGLE_LOAD) | [rware/warehouse.py:31-36]() |
| `Agent.req_location()` | Calculates the requested location based on current position and direction | [rware/warehouse.py:102-116]() |
| `Agent.req_direction()` | Calculates the new direction after a rotation action | [rware/warehouse.py:118-125]() |
| `Warehouse.step()` | Main method that handles agent movement and collision resolution | [rware/warehouse.py:804-945]() |

Sources: [rware/warehouse.py:31-44](), [rware/warehouse.py:102-125](), [rware/warehouse.py:804-945]()

## Movement Testing Framework

Movement tests are organized in `tests/test_movement.py`, which uses pytest fixtures to set up different testing environments with varying numbers of agents.

```mermaid
classDiagram
    class "Movement Test Fixtures" {
        env_single_agent
        env_two_agents
        env_three_agents
        env_four_agents
        env_five_agents
    }
    
    class "Test Categories" {
        Basic Movement Tests
        Wall Collision Tests
        Agent Collision Tests
        Chain Movement Tests
        Circular Movement Tests
        Shelf Interaction Tests
    }
    
    class "Warehouse" {
        agents[]
        shelfs[]
        grid[][]
        step(actions)
        _recalc_grid()
    }
    
    class "Agent" {
        x, y
        dir: Direction
        carrying_shelf
        req_action: Action
        req_location()
        req_direction()
    }
    
    "Movement Test Fixtures" --> "Warehouse": "creates"
    "Test Categories" --> "Movement Test Fixtures": "uses"
    "Warehouse" *-- "Agent": "contains"
    "Agent" --> "Agent": "movement affects"
```

**Diagram: Movement Testing Structure**

Sources: [tests/test_movement.py:14-47](), [rware/warehouse.py:140-148](), [rware/warehouse.py:82-126]()

### Test Fixtures

The movement testing module defines several fixtures with different numbers of agents:

```python
@pytest.fixture
def env_single_agent():
    env = Warehouse(3, 8, 3, 1, 0, 1, 5, None, None, RewardType.GLOBAL)
    env.reset()
    return env
```

These fixtures serve as the foundation for all movement tests, providing pre-configured environments with 1 to 5 agents for different test scenarios.

Sources: [tests/test_movement.py:14-47]()

## Basic Movement Tests

Basic movement tests verify that agents move correctly in all four cardinal directions when the `FORWARD` action is applied.

```mermaid
graph TD
    subgraph "Basic Movement Test Cases"
        T1["test_simple_movement_up"]
        T2["test_simple_movement_down"]
        T3["test_simple_movement_left"]
        T4["test_simple_movement_right"]
    end
    
    subgraph "Agent Position Before"
        BP["Agent at (4,25)"]
    end
    
    subgraph "Agent Position After"
        AP1["UP: (4,24)"]
        AP2["DOWN: (4,26)"]
        AP3["LEFT: (3,25)"]
        AP4["RIGHT: (5,25)"]
    end
    
    T1 --> BP
    T2 --> BP
    T3 --> BP
    T4 --> BP
    
    BP --> AP1
    BP --> AP2
    BP --> AP3
    BP --> AP4
```

**Diagram: Basic Movement Test Cases**

Sources: [tests/test_movement.py:50-99]()

Each basic movement test follows a similar pattern:

1. Set the agent's position and direction
2. Call `_recalc_grid()` to update the environment's grid representation
3. Execute the `FORWARD` action via `env.step()`
4. Verify the agent's new position

Example basic movement test:

```python
def test_simple_movement_up(env_single_agent):
    env = env_single_agent
    env.agents[0].x = 4
    env.agents[0].y = 25
    env.agents[0].dir = Direction.UP
    env._recalc_grid()
    env.step([Action.FORWARD])
    assert env.agents[0].x == 4
    assert env.agents[0].y == 24
```

Sources: [tests/test_movement.py:63-73]()

## Rotation Tests

Rotation tests verify that agents correctly change their direction when the `LEFT` or `RIGHT` actions are applied.

| Test Case | Initial Direction | Action | Expected Direction |
|-----------|-------------------|--------|-------------------|
| `test_turn_right_0` | UP | RIGHT | RIGHT |
| `test_turn_right_1` | RIGHT | RIGHT | DOWN |
| `test_turn_right_2` | DOWN | RIGHT | LEFT |
| `test_turn_right_3` | LEFT | RIGHT | UP |
| `test_turn_left_0` | UP | LEFT | LEFT |
| `test_turn_left_1` | RIGHT | LEFT | UP |
| `test_turn_left_2` | DOWN | LEFT | RIGHT |
| `test_turn_left_3` | LEFT | LEFT | DOWN |

Sources: [tests/test_movement.py:389-498]()

## Collision Testing

### Wall Collision Tests

These tests verify that agents cannot move beyond the boundaries of the warehouse.

```mermaid
graph TD
    subgraph "Wall Collision Tests"
        W1["test_simple_wall_collision_up"]
        W2["test_simple_wall_collision_down"]
        W3["test_simple_wall_collision_right"]
        W4["test_simple_wall_collision_left"]
    end
    
    subgraph "Expected Behavior"
        E1["Agent stays in place when trying to move beyond grid boundaries"]
    end
    
    W1 & W2 & W3 & W4 --> E1
```

**Diagram: Wall Collision Test Cases**

Sources: [tests/test_movement.py:116-165]()

### Agent Collision Tests

These tests verify that agents cannot move through each other and that collisions are properly resolved.

```mermaid
flowchart TD
    subgraph "Agent Collision Tests"
        H1["test_head_collision_0 (Basic head-on collision)"]
        H2["test_head_collision_1 (With one agent carrying shelf)"]
        H3["test_head_collision_2 (Both agents carrying shelves)"]
    end
    
    subgraph "Collision Resolution"
        CR1["NetworkX Graph Construction"]
        CR2["Cycle Detection"]
        CR3["Longest Path Calculation"]
        CR4["Movement Commitment Decision"]
    end
    
    H1 & H2 & H3 --> CR1
    CR1 --> CR2
    CR2 --> CR3
    CR3 --> CR4
```

**Diagram: Agent Collision Resolution Flow**

Sources: [tests/test_movement.py:168-245](), [rware/warehouse.py:823-877]()

The collision resolution mechanism in RWARE uses a directed graph to resolve movement conflicts:

1. A directed graph `G` is created where nodes are agent positions
2. Edges represent requested movements
3. The algorithm identifies weakly connected components
4. For each component, it either finds cycles or calculates the longest path
5. Agents in cycles or on the longest path are "committed" to move
6. Other agents remain stationary to avoid collisions

Example collision test:

```python
def test_head_collision_0(env_two_agents):
    env = env_two_agents
    env.agents[0].x = 4
    env.agents[0].y = 25
    env.agents[0].dir = Direction.RIGHT
    env.agents[1].x = 5
    env.agents[1].y = 25
    env.agents[1].dir = Direction.LEFT
    env._recalc_grid()
    env.step([Action.FORWARD, Action.FORWARD])
    assert env.agents[0].x == 4  # Agent doesn't move due to collision
    assert env.agents[0].y == 25
    assert env.agents[1].x == 5  # Agent doesn't move due to collision
    assert env.agents[1].y == 25
```

Sources: [tests/test_movement.py:168-184]()

## Chain and Circular Movement Tests

### Chain Movement Tests

These tests verify that chains of agents can move successfully when there's space available.

```mermaid
graph LR
    subgraph "Chain Movement"
        A1["Agent 1"] --> A2["Agent 2"] --> A3["Agent 3"]
    end
    
    subgraph "Movement Tests"
        T1["test_chain_movement_1 (2 agents)"]
        T2["test_chain_movement_2 (2 agents at boundary)"]
        T3["test_chain_movement_3 (3 agents)"]
    end
    
    A1 & A2 & A3 --> T1 & T2 & T3
```

**Diagram: Chain Movement Tests**

Sources: [tests/test_movement.py:248-310]()

### Circular Movement Tests

These tests verify that agents arranged in a circle can all move simultaneously.

```mermaid
graph TD
    subgraph "Circular Movement"
        A1["Agent 1 (Right)"] --> A2["Agent 2 (Up)"]
        A2 --> A3["Agent 3 (Left)"]
        A3 --> A4["Agent 4 (Down)"]
        A4 --> A1
    end
    
    subgraph "Test Cases"
        T1["test_circle_chain_movement_0"]
        T2["test_circle_chain_movement_1"]
    end
    
    A1 & A2 & A3 & A4 --> T1 & T2
```

**Diagram: Circular Movement Tests**

Sources: [tests/test_movement.py:312-386]()

## Shelf Interaction Tests

These tests verify that agents can pick up, carry, and put down shelves correctly.

```mermaid
stateDiagram-v2
    [*] --> "Agent Adjacent to Shelf"
    "Agent Adjacent to Shelf" --> "Agent Carrying Shelf" : TOGGLE_LOAD
    "Agent Carrying Shelf" --> "Agent and Shelf Moved" : FORWARD
    "Agent Carrying Shelf" --> "Agent Deposit Shelf" : TOGGLE_LOAD (if not on highway)
    "Agent Deposit Shelf" --> [*]
```

**Diagram: Shelf Interaction State Flow**

Sources: [tests/test_movement.py:501-621]()

The shelf interaction tests verify:

1. Agents can pick up shelves using `TOGGLE_LOAD`
2. Shelves move with agents when carried
3. Agents can put down shelves using `TOGGLE_LOAD` (only when not on highways)
4. Movement constraints are properly applied when carrying shelves

Example shelf interaction test:

```python
def test_pickup_and_carry_0(env_single_agent):
    env = env_single_agent
    env.agents[0].x = 3
    env.agents[0].y = 25
    env.agents[0].dir = Direction.LEFT
    env._recalc_grid()
    env.step([Action.FORWARD])
    env.step([Action.TOGGLE_LOAD])
    assert env.agents[0].carrying_shelf is not None
    shelf = env.agents[0].carrying_shelf
    # Additional assertions follow...
```

Sources: [tests/test_movement.py:565-598]()

## Movement Resolution Internals

Understanding how movement is resolved internally is important for debugging movement-related issues:

```mermaid
flowchart TD
    S["Warehouse.step()"] --> A["Process Agent Actions"]
    A --> G["Build Movement Graph"]
    G --> CC["Find Connected Components"]
    CC --> CD{Contains Cycles?}
    CD -->|Yes| HC["Handle Cycles - Commit All Agents in Cycle"]
    CD -->|No| LP["Calculate Longest Path - Commit Those Agents"]
    HC & LP --> FA["Failed Agents Get NOOP"]
    FA --> M["Execute Movements for Committed Agents"]
    M --> UR["Update Grid Representation"]
```

**Diagram: Movement Resolution Process**

Sources: [rware/warehouse.py:804-945]()

Key methods in the movement resolution process:

1. `Warehouse.step()` - Entry point for movement processing
2. `Agent.req_location()` - Calculates target location based on action
3. `Agent.req_direction()` - Calculates new direction after rotation
4. NetworkX is used to build a graph for collision resolution
5. `_recalc_grid()` - Updates the grid representation after movements

Sources: [rware/warehouse.py:102-125](), [rware/warehouse.py:749-756](), [rware/warehouse.py:804-945]()

## Summary

The movement testing suite in RWARE ensures that all aspects of agent movement function correctly:

1. Basic directional movement
2. Rotations
3. Wall collisions
4. Agent-agent collisions
5. Chain and circular movement patterns
6. Shelf interactions

Thorough testing of these movement mechanics is crucial for maintaining the integrity of the simulation environment. By verifying these core mechanics, we ensure that more complex agent behaviors and learning algorithms will interact with a reliable and predictable environment.

Sources: [tests/test_movement.py:1-621]()

---

# Page: Environment Testing

# Environment Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rware/warehouse.py](rware/warehouse.py)
- [tests/test_env.py](tests/test_env.py)

</details>



This page documents the testing framework for the Robotic Warehouse (RWARE) environment core functionality. It covers how the environment's parameters, spaces, mechanics, and reproducibility are validated through automated tests. For testing of specific movement mechanics, see [Movement Testing](#7.1), and for tests related to goal-oriented behavior, see [Goals Testing](#7.3).

## Overview of Environment Testing

The RWARE environment testing suite ensures that the core environment functionality behaves as expected across various configurations. Tests validate environment initialization, observation and action spaces, environment transitions, termination conditions, and reproducibility.

```mermaid
flowchart TD
    subgraph "Environment Testing Scope"
        A["Environment Initialization"] --> B["Space Validation"]
        B --> C["Mechanics Validation"]
        C --> D["Reproducibility"]
        
        A1["Grid Size"] -.-> A
        A2["Environment Parameters"] -.-> A
        
        B1["Action Space"] -.-> B
        B2["Observation Space"] -.-> B
        B3["Fast vs. Slow Observations"] -.-> B
        
        C1["Inactivity Termination"] -.-> C
        C2["Time Limit"] -.-> C
        
        D1["Seed Consistency"] -.-> D
    end
```

Sources: [tests/test_env.py:1-601]()

## Test Fixtures

The testing framework uses pytest fixtures to create standardized testing environments:

```mermaid
classDiagram
    class "env_single_agent" {
        +Warehouse instance
        +3 shelf columns
        +8 column height
        +3 shelf rows
        +1 agent
        +GLOBAL reward
    }
    
    class "env_0" {
        +Warehouse instance
        +3 shelf columns
        +8 column height
        +3 shelf rows
        +1 agent
        +GLOBAL reward
        +10 max inactivity steps
        +Agent at position (4,27)
        +Agent carrying shelf
        +Shelf requested
    }
```

Sources: [tests/test_env.py:16-39]()

The `env_single_agent` fixture creates a basic, minimal environment for simple tests, while `env_0` creates a more specific configuration where an agent is already carrying a requested shelf, useful for testing goal-related behavior and inactivity timeouts.

## Grid Size Testing

The environment tests ensure that grid sizes are correctly calculated based on the input parameters:

| Test Case | Parameters | Expected Grid Size |
|-----------|------------|-------------------|
| Small Layout | shelf_columns=1, column_height=3, shelf_rows=3 | (14, 4) |
| Medium Layout | shelf_columns=3, column_height=3, shelf_rows=3 | (14, 10) |

Sources: [tests/test_env.py:42-68]()

The grid size calculation is critical as it determines the environment dimensions and affects agent movement and shelf placement.

## Action Space Testing

The action space tests verify that the environment correctly constructs action spaces based on the number of agents and message bits:

```mermaid
flowchart TD
    A["Action Space Configuration"] --> B{"Message Bits"}
    
    B -->|0 bits| C["Discrete(5)"]
    B -->|1 bit| D["MultiDiscrete([5,2])"]
    B -->|2 bits| E["MultiDiscrete([5,2,2])"]
    B -->|5 bits| F["MultiDiscrete([5,2,2,2,2,2])"]
    
    C & D & E & F --> G["Tuple of n_agents spaces"]
```

Sources: [tests/test_env.py:71-146]()

Each agent has a base action space consisting of 5 possible actions (`NOOP`, `FORWARD`, `LEFT`, `RIGHT`, `TOGGLE_LOAD`). When message bits are enabled, the action space becomes a `MultiDiscrete` space that includes both the action and message bits.

## Observation Space Testing

The tests validate that the environment correctly constructs and uses various observation types:

| Test | Observation Type | Description |
|------|------------------|-------------|
| test_obs_space_0 | DICT | Tests that dictionary observations contain expected keys and values |
| test_obs_space_1 | FLATTENED | Tests that flattened observations conform to the observation space |
| test_obs_space_2 | FLATTENED | Tests that observation length matches expected length |
| test_obs_space_3 | IMAGE | Tests that image observations conform to the observation space |
| test_obs_space_4 | IMAGE_DICT | Tests that image dictionary observations conform to the observation space |

Sources: [tests/test_env.py:149-334]()

These tests ensure that regardless of the observation type chosen, the environment produces valid observations that conform to the defined observation space.

## Termination Condition Testing

The environment includes tests for both inactivity termination and time limit termination:

```mermaid
flowchart TD
    A["Environment Termination Tests"] --> B["Inactivity Termination"]
    A --> C["Time Limit Termination"]
    
    B --> B1["test_inactivity_0"]
    B --> B2["test_inactivity_1"]
    B --> B3["test_inactivity_2"]
    
    C --> C1["test_time_limit"]
    
    B1 -->|"10 NOOPs"| BD1["Environment terminates"]
    B2 -->|"FORWARD + 10 NOOPs"| BD2["Environment terminates"]
    B3 -->|"Reset + 10 NOOPs"| BD3["Environment terminates"]
    
    C1 -->|"time_limit steps"| CD1["Environment terminates"]
```

Sources: [tests/test_env.py:336-403](), [tests/test_env.py:367-388]()

The inactivity tests ensure that the environment terminates after a specified number of steps without a delivery. The time limit tests ensure that the environment terminates after a specified maximum number of steps, regardless of activity.

## Fast vs. Slow Observation Testing

The environment offers two observation modes: fast (flattened) and slow (structured). Tests ensure they produce equivalent observations:

```mermaid
sequenceDiagram
    participant T as "Test"
    participant E as "Environment"
    participant SO as "Slow Observation Mode"
    participant FO as "Fast Observation Mode"
    
    T->>E: Create environment with DICT observations
    T->>SO: Generate slow observations
    T->>E: Switch to fast observation mode
    T->>FO: Generate fast observations
    T->>T: Compare observations
    Note over T: Assert fast observations match flattened slow observations
    T->>E: Switch back to slow observation mode
    T->>E: Step environment
    Note over T: Repeat test multiple times
```

Sources: [tests/test_env.py:406-512]()

These tests validate that the fast observation mode (which uses flattened vectors for performance) produces the same information as the slower, structured observation mode. This ensures that agents receive the same information regardless of the observation mode chosen.

## Reproducibility Testing

Reproducibility is critical for reinforcement learning research. The test suite includes comprehensive tests to ensure that environments initialized with the same seed produce identical outcomes:

```mermaid
flowchart TD
    A["test_reproducibility"] --> B["For each seed (0-4)"]
    
    B --> C["Run 5 episodes with seed"]
    C --> D["Store env state"]
    D --> E["Reset seed"]
    E --> F["Run 5 more episodes"]
    F --> G["Store env state"]
    
    G --> H{"Compare States"}
    
    H --> I["Observations"]
    H --> J["Grid"]
    H --> K["Highways"]
    H --> L["Request Queue"]
    H --> M["Agent Positions"]
    H --> N["Agent Carrying Status"]
    H --> O["Agent Delivery Status"]
    
    I & J & K & L & M & N & O --> P["Assert Equality"]
```

Sources: [tests/test_env.py:515-600]()

The reproducibility test creates two sets of environment states using the same seeds and compares multiple aspects of the environment to ensure they are identical. This validates that the environment's randomness is properly controlled by the seed.

## Test Coverage

The environment tests provide comprehensive coverage of the Warehouse environment's functionality:

| Component | Aspects Tested | Test Functions |
|-----------|----------------|---------------|
| Environment Setup | Grid size, initialization | test_grid_size |
| Action Spaces | Space structure with different message bit counts | test_action_space_0 through test_action_space_3 |
| Observation Spaces | Dictionary, flattened, image, image dictionary | test_obs_space_0 through test_obs_space_4 |
| Termination | Inactivity timeout, time limit | test_inactivity_0, test_inactivity_1, test_inactivity_2, test_time_limit |
| Observation Modes | Fast vs. slow observations | test_fast_obs_0, test_fast_obs_1, test_fast_obs_2 |
| Reproducibility | Seed consistency | test_reproducibility |

Sources: [tests/test_env.py:1-601]()

## Key Testing Components

The testing framework focuses on validating the core functionality of the Warehouse environment defined in the `rware/warehouse.py` file:

```mermaid
classDiagram
    class Warehouse {
        +grid_size
        +agents
        +shelfs
        +request_queue
        +goals
        +reset()
        +step()
        +_make_obs()
    }
    
    class TestCase {
        +test_grid_size()
        +test_action_space_X()
        +test_obs_space_X()
        +test_inactivity_X()
        +test_time_limit()
        +test_fast_obs_X()
        +test_reproducibility()
    }
    
    TestCase --> Warehouse : "validates"
    
    class TestFixture {
        +env_single_agent()
        +env_0()
    }
    
    TestFixture --> Warehouse : "creates"
    TestCase --> TestFixture : "uses"
```

Sources: [tests/test_env.py:1-601](), [rware/warehouse.py:140-962]()

## Running the Tests

To run the environment tests, you can use pytest directly on the test file:

```
pytest tests/test_env.py -v
```

This will execute all environment tests with verbose output, showing which tests pass and fail.

Sources: [tests/test_env.py:1-601]()

---

# Page: Goals Testing

# Goals Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rware/warehouse.py](rware/warehouse.py)
- [tests/test_goals.py](tests/test_goals.py)

</details>



This document covers the testing framework for goal-oriented behavior and rewards in the RWARE (Robotic Warehouse) environment. It explains how goal locations, reward mechanisms, and successful deliveries are tested to ensure proper functionality. For testing related to agent movement and collisions, see [Movement Testing](#7.1). For testing of the environment's core functionality, see [Environment Testing](#7.2).

## Goal Structure in RWARE

In the RWARE environment, goals represent delivery locations where agents are rewarded for bringing requested shelves. These goal locations are defined during environment initialization and play a critical role in the task completion dynamics.

Default goals are positioned at the bottom of the warehouse grid:

```mermaid
graph TD
    subgraph "Warehouse Layout"
        WarehouseGrid["Warehouse Grid"]
        ShelfAreas["Shelf Areas"]
        HighwayPaths["Highway Paths"]
        GoalLocations["Goal Locations"]
    end
    
    WarehouseGrid --> ShelfAreas
    WarehouseGrid --> HighwayPaths
    WarehouseGrid --> GoalLocations
    
    subgraph "Goal Specification"
        DefaultGoals["Default Goals at bottom row"]
        CustomGoals["Custom goals via layout parameter"]
    end
    
    GoalLocations --> DefaultGoals
    GoalLocations --> CustomGoals
    
    subgraph "Testing Verification"
        LocationCheck["Location verification"]
        RewardCheck["Reward verification"]
    end
    
    DefaultGoals --> LocationCheck
    CustomGoals --> LocationCheck
    LocationCheck --> RewardCheck
```

Sources: [rware/warehouse.py:234-241](). [tests/test_goals.py:99-101]().

## Reward Mechanisms

The RWARE environment implements three distinct reward types that are tested to ensure proper functionality:

| Reward Type | Description | Test Case |
|-------------|-------------|-----------|
| GLOBAL | All agents receive a reward when any agent delivers a shelf | `test_goal_1`, `test_goal_2` |
| INDIVIDUAL | Only the agent that delivers a shelf receives a reward | `test_goal_3` |
| TWO_STAGE | Agent receives 0.5 when delivering to goal and 0.5 when putting the shelf down | `test_goal_5` |

The reward calculation occurs in the environment's `step` method, where it checks for successful deliveries and assigns rewards according to the configured reward type.

```mermaid
flowchart TD
    A["Agent delivers shelf to goal"] --> B{"Reward Type?"}
    B -->|"GLOBAL"| C["All agents receive 1.0 reward"]
    B -->|"INDIVIDUAL"| D["Only delivering agent receives 1.0 reward"]
    B -->|"TWO_STAGE"| E["Delivering agent receives 0.5 reward"]
    E --> F["Agent marked as has_delivered=True"]
    F --> G["Agent drops shelf in non-highway"]
    G --> H["Agent receives additional 0.5 reward"]
    
    subgraph "Tests"
        T1["test_goal_1: Single agent, GLOBAL"]
        T2["test_goal_2: Two agents, GLOBAL"]
        T3["test_goal_3: Two agents, INDIVIDUAL"]
        T5["test_goal_5: Two agents, TWO_STAGE"]
    end
    
    C --> T1
    C --> T2
    D --> T3
    E --> T5
    H --> T5
```

Sources: [rware/warehouse.py:878-927](). [tests/test_goals.py:104-184]().

## Test Fixtures

The test suite uses several fixtures to set up different test scenarios:

```mermaid
classDiagram
    class Fixture {
        +Set up environment
        +Position agents
        +Position shelves
        +Set carrying relationship
        +Set request queue
    }
    
    class env_0 {
        +1 agent
        +RewardType.GLOBAL
        +Agent carrying requested shelf
    }
    
    class env_1 {
        +2 agents
        +RewardType.GLOBAL
        +First agent carrying requested shelf
    }
    
    class env_2 {
        +2 agents
        +RewardType.INDIVIDUAL
        +First agent carrying requested shelf
    }
    
    class env_3 {
        +2 agents
        +RewardType.TWO_STAGE
        +First agent carrying requested shelf
    }
    
    Fixture <|-- env_0
    Fixture <|-- env_1
    Fixture <|-- env_2
    Fixture <|-- env_3
```

Sources: [tests/test_goals.py:14-96]().

## Testing Goal Locations

The goals testing begins by verifying that goal locations are correctly specified in the environment. In the default layout, goals are positioned at the bottom row of the warehouse grid.

```python
def test_goal_location(env_0: Warehouse):
    assert env_0.goals[0] == (4, 28)
    assert env_0.goals[1] == (5, 28)
```

This test ensures that the environment initialization properly sets the goal coordinates.

Sources: [tests/test_goals.py:99-101]().

## Testing Reward Distribution

The test suite verifies that rewards are distributed correctly based on the reward type configuration:

### Global Reward Testing

With global rewards, all agents receive a reward when any agent delivers a shelf to a goal location.

```mermaid
sequenceDiagram
    participant Agent1 as "Agent 1 (carrying shelf)"
    participant Agent2 as "Agent 2"
    participant Env as "Environment"
    participant RewardSystem as "Reward System"
    
    Agent1->>Env: Move to goal
    Env->>Env: Check shelf delivery
    Env->>Env: Update request queue
    Env->>RewardSystem: Calculate rewards (GLOBAL)
    RewardSystem->>Agent1: Reward 1.0
    RewardSystem->>Agent2: Reward 1.0
```

Sources: [tests/test_goals.py:104-124](). [rware/warehouse.py:919-921]().

### Individual Reward Testing

With individual rewards, only the agent that delivers a shelf receives a reward.

```mermaid
sequenceDiagram
    participant Agent1 as "Agent 1 (carrying shelf)"
    participant Agent2 as "Agent 2"
    participant Env as "Environment"
    participant RewardSystem as "Reward System"
    
    Agent1->>Env: Move to goal
    Env->>Env: Check shelf delivery
    Env->>Env: Update request queue
    Env->>RewardSystem: Calculate rewards (INDIVIDUAL)
    RewardSystem->>Agent1: Reward 1.0
    RewardSystem->>Agent2: Reward 0.0
```

Sources: [tests/test_goals.py:127-137](). [rware/warehouse.py:922-924]().

### Two-Stage Reward Testing

With two-stage rewards, the agent receives 0.5 when delivering to a goal and another 0.5 when putting the shelf down.

```mermaid
sequenceDiagram
    participant Agent1 as "Agent 1 (carrying shelf)"
    participant Env as "Environment"
    participant RewardSystem as "Reward System"
    
    Agent1->>Env: Move to goal
    Env->>Env: Check shelf delivery
    Env->>Env: Update request queue
    Env->>Env: Mark agent has_delivered=True
    Env->>RewardSystem: Calculate rewards (first stage)
    RewardSystem->>Agent1: Reward 0.5
    Agent1->>Env: Move to non-highway location
    Agent1->>Env: Toggle_load (drop shelf)
    Env->>RewardSystem: Calculate rewards (second stage)
    RewardSystem->>Agent1: Reward 0.5
```

Sources: [tests/test_goals.py:156-184](). [rware/warehouse.py:894-897](), [rware/warehouse.py:925-927]().

## Test Cases Implementation

The goals testing suite implements a series of test cases that verify different aspects of the goal and reward system:

1. **Location Tests**: Verify goal coordinates are correctly set
2. **Single Agent Delivery**: Test reward for single agent delivering a shelf
3. **Multi-Agent Global Rewards**: Test that all agents receive rewards with global reward type
4. **Multi-Agent Individual Rewards**: Test that only the delivering agent receives rewards
5. **Non-Delivery Verification**: Test that no rewards are given when shelves aren't delivered
6. **Two-Stage Reward Mechanism**: Test both stages of the two-stage reward system

All these tests use carefully constructed environments where agents, shelves, and goals are positioned to test specific scenarios.

```mermaid
graph TD
    subgraph "Goal Testing Components"
        GoalLocation["Goal Location Verification"]
        RewardDistribution["Reward Distribution"]
        RequestQueue["Request Queue Updates"]
    end
    
    subgraph "Test Implementations"
        test_goal_location["test_goal_location()"]
        test_goal_1["test_goal_1()"]
        test_goal_2["test_goal_2()"]
        test_goal_3["test_goal_3()"]
        test_goal_4["test_goal_4()"]
        test_goal_5["test_goal_5()"]
    end
    
    GoalLocation --> test_goal_location
    RewardDistribution --> test_goal_1
    RewardDistribution --> test_goal_2
    RewardDistribution --> test_goal_3
    RewardDistribution --> test_goal_5
    RequestQueue --> test_goal_1
    RequestQueue --> test_goal_2
    RequestQueue --> test_goal_3
```

Sources: [tests/test_goals.py:99-184]().

## Request Queue Management Testing

When a shelf is successfully delivered to a goal, it is removed from the request queue and replaced with a new request. The tests verify this behavior by checking the request queue before and after delivery.

```python
# Before delivery
assert env.request_queue[0] == env.shelfs[0]

# After delivery
assert env.request_queue[0] != env.shelfs[0]
```

This ensures that the environment correctly manages the request queue, maintaining a continuous flow of tasks for the agents.

Sources: [tests/test_goals.py:105-111](), [tests/test_goals.py:129-135](), [tests/test_goals.py:158-164]().

## Testing Environment Setup

The test environment is carefully set up with specific agent and shelf positions to enable deterministic testing of goal delivery and reward mechanisms. In particular, agents are positioned with a requested shelf near goal locations to test delivery behavior.

The tests use pytest fixtures to create these controlled environments, ensuring that each test starts with a known state for reliable verification of behavior.

Sources: [tests/test_goals.py:14-96]().

---

# Page: Wrappers Testing

# Wrappers Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rware/utils/__init__.py](rware/utils/__init__.py)
- [rware/utils/spaces.py](rware/utils/spaces.py)
- [rware/utils/wrappers.py](rware/utils/wrappers.py)
- [tests/test_wrappers.py](tests/test_wrappers.py)

</details>



## Introduction

This page documents the testing framework for the observation and action wrappers used in the RWARE environment. Wrappers provide a way to modify the environment's interface, making it compatible with different learning algorithms and requirements. The tests ensure these wrappers correctly transform observation and action spaces while maintaining expected behavior.

For information about the wrappers themselves and their implementation details, see [Wrappers](#5.2).

## Test Environment Fixtures

The wrapper tests use fixtures to create different environment configurations for testing:

```python
@pytest.fixture
def env_single_agent():
    env = Warehouse(3, 8, 3, 1, 0, 1, 5, None, None, RewardType.GLOBAL)
    env.reset()
    return env

@pytest.fixture
def env_double_agent():
    env = Warehouse(3, 8, 3, 2, 0, 1, 5, None, None, RewardType.GLOBAL)
    env.reset()
    return env

@pytest.fixture
def env_double_agent_with_msg():
    env = Warehouse(3, 8, 3, 2, 2, 1, 5, None, None, RewardType.GLOBAL)
    env.reset()
    return env
```

These fixtures create:
- `env_single_agent`: Warehouse with a single agent
- `env_double_agent`: Warehouse with two agents
- `env_double_agent_with_msg`: Warehouse with two agents and messaging capability (2 message bits)

Sources: [tests/test_wrappers.py:15-33]()

## Test Structure and Coverage

The wrapper tests follow a consistent pattern:
1. Initialize the environment using a fixture
2. Apply the wrapper to the environment
3. Reset the environment and verify that observations have expected structure
4. Take a step with a random action and verify the structure of observations, rewards, and done flags

### Wrapper Testing Organization

```mermaid
graph TD
    subgraph "Test_Fixtures"
        ESA["env_single_agent<br>(1 agent)"]
        EDA["env_double_agent<br>(2 agents)"]
        EDAM["env_double_agent_with_msg<br>(2 agents + messaging)"]
    end
    
    subgraph "Wrappers_Under_Test"
        FA["FlattenAgents"]
        DA["DictAgents"]
    end
    
    subgraph "Test_Functions"
        TFA0["test_flatten_agents_0"]
        TFA1["test_flatten_agents_1"]
        TFA2["test_flatten_agents_2"]
        TDA["test_dict_agents"]
    end
    
    ESA --> FA --> TFA0
    EDA --> FA --> TFA1
    EDAM --> FA --> TFA2
    EDA --> DA --> TDA
    
    TFA0 --> V1["Verify:<br>- Observation is 1D array<br>- Reward is scalar<br>- Done is boolean"]
    TFA1 --> V2["Verify:<br>- Observation is 1D array<br>- Reward is scalar<br>- Done is boolean"]
    TFA2 --> V3["Verify:<br>- Observation is 1D array<br>- Reward is scalar<br>- Done is boolean"]
    TDA --> V4["Verify:<br>- Observation structure"]
```

Sources: [tests/test_wrappers.py:36-69]()

## Testing FlattenAgents Wrapper

The `FlattenAgents` wrapper converts a multi-agent environment into a single-agent interface by:
- Flattening observations from all agents into a single array
- Converting the action space to a single `Discrete` (for 1 agent) or `MultiDiscrete` (for multiple agents)
- Combining rewards from all agents by summing them

### Tests Implemented

The `FlattenAgents` wrapper is tested with three different environment configurations:

1. **Single Agent Environment**:
   ```python
   def test_flatten_agents_0(env_single_agent):
       env = FlattenAgents(env_single_agent)
       obs, _ = env.reset()
       assert len(obs.shape) == 1
       obs, rew, done, _, _ = env.step(env.action_space.sample())
       assert len(obs.shape) == 1
       assert rew.shape == ()
       assert type(done) is bool
   ```

2. **Two Agent Environment**:
   ```python
   def test_flatten_agents_1(env_double_agent):
       env = FlattenAgents(env_double_agent)
       obs, _ = env.reset()
       assert len(obs.shape) == 1
       obs, rew, done, _, _ = env.step(env.action_space.sample())
       assert len(obs.shape) == 1
       assert rew.shape == ()
       assert type(done) is bool
   ```

3. **Two Agent Environment with Messaging**:
   ```python
   def test_flatten_agents_2(env_double_agent_with_msg):
       env = FlattenAgents(env_double_agent_with_msg)
       obs, _ = env.reset()
       assert len(obs.shape) == 1
       obs, rew, done, _, _ = env.step(env.action_space.sample())
       assert len(obs.shape) == 1
       assert rew.shape == ()
       assert type(done) is bool
   ```

Each test verifies that:
- Observations are flattened to a 1D array (`len(obs.shape) == 1`)
- Rewards are scalars (`rew.shape == ()`)
- Done flags are booleans (`type(done) is bool`)

Sources: [tests/test_wrappers.py:36-63]()

### FlattenAgents Transformation

```mermaid
flowchart TD
    subgraph "Original_Multi-Agent_Interface"
        O_Obs["Observations: [obs_0, obs_1, ...]<br>List of agent observations"]
        O_Act["Actions: [act_0, act_1, ...]<br>List of agent actions"]
        O_Rew["Rewards: [rew_0, rew_1, ...]<br>List of agent rewards"]
        O_Done["Done: bool<br>Environment termination flag"]
    end
    
    subgraph "FlattenAgents_Wrapper"
        F_Obs["Observation: flat_obs<br>Single 1D numpy array<br>all agent observations concatenated"]
        F_Act["Action: flat_act<br>Single MultiDiscrete<br>Combined action space"]
        F_Rew["Reward: total_rew<br>Single scalar<br>Sum of all agent rewards"]
        F_Done["Done: bool<br>Environment termination flag<br>(unchanged)"]
    end
    
    O_Obs --> F_Obs
    O_Act --> F_Act
    O_Rew --> F_Rew
    O_Done --> F_Done
```

Sources: [rware/utils/wrappers.py:9-48]()

## Testing DictAgents Wrapper

The `DictAgents` wrapper organizes multi-agent data into dictionaries:
- Transforms observations into a dictionary with keys like "agent_0", "agent_1", etc.
- Expects actions as a dictionary with the same structure
- Returns rewards and done flags as dictionaries with agent-specific keys

### Tests Implemented

The `DictAgents` wrapper is tested with a double agent environment:

```python
def test_dict_agents(env_double_agent):
    env = DictAgents(env_double_agent)
    obs, _ = env.reset()
```

This test initializes the `DictAgents` wrapper with a two-agent environment and verifies the reset operation. The test likely checks that the observation is structured as a dictionary with appropriate agent keys.

Sources: [tests/test_wrappers.py:66-69]()

### DictAgents Transformation

```mermaid
flowchart TD
    subgraph "Original_Multi-Agent_Interface"
        O_Obs["Observations: [obs_0, obs_1, ...]<br>List of agent observations"]
        O_Act["Actions: [act_0, act_1, ...]<br>List of agent actions"]
        O_Rew["Rewards: [rew_0, rew_1, ...]<br>List of agent rewards"]
        O_Done["Done: bool<br>Environment termination flag"]
    end
    
    subgraph "DictAgents_Wrapper"
        D_Obs["Observations: {agent_0: obs_0, agent_1: obs_1, ...}<br>Dictionary of agent observations"]
        D_Act["Actions: {agent_0: act_0, agent_1: act_1, ...}<br>Dictionary of agent actions"]
        D_Rew["Rewards: {agent_0: rew_0, agent_1: rew_1, ...}<br>Dictionary of agent rewards"]
        D_Done["Done: {agent_0: done, agent_1: done, ...}<br>Dictionary of agent-specific done flags"]
    end
    
    O_Obs --> D_Obs
    O_Act --> D_Act
    O_Rew --> D_Rew
    O_Done --> D_Done
```

Sources: [rware/utils/wrappers.py:51-80]()

## Summary

The wrapper tests ensure that the RWARE environment's observation and action wrappers function correctly by:

1. **Verifying Space Transformations**: Ensuring observations, actions, rewards, and done flags are correctly transformed into the expected formats.
2. **Testing Interface Consistency**: Checking that the wrapped environment maintains a consistent interface that follows Gymnasium standards.
3. **Covering Multiple Configurations**: Testing wrappers with different numbers of agents and messaging capabilities to ensure robust functionality.

These tests are critical for ensuring that the RWARE environment can be integrated with various reinforcement learning algorithms that may have different interface requirements. The wrappers provide flexibility in how agents interact with the environment, making it more adaptable to different research and application needs.