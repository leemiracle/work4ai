<!-- source: DeepWiki mcp.deepwiki.com · repo semitable/robotic-warehouse · page 1 Overview · fetched 2026-11-13 -->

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

