<!-- source: DeepWiki mcp.deepwiki.com · repo rosewang2008/gym-cooking · page 3 Core Architecture · fetched 2026-12-07 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/design.md](docs/design.md)
- [gym_cooking/envs/overcooked_environment.py](gym_cooking/envs/overcooked_environment.py)

</details>



This document provides a high-level overview of the gym-cooking system architecture, describing the main components and their interactions. For specific details about environments and recipes, see [Environments and Recipes](#3.1), and for information about the Bayesian Delegation system, see [Bayesian Delegation System](#3.2).

## System Overview

The gym-cooking repository implements a multi-agent reinforcement learning environment inspired by the game Overcooked, where agents need to coordinate to complete cooking tasks. The system is designed as a standard OpenAI Gym environment with additional components to handle multi-agent planning, navigation, and task delegation.

### Core Components Interaction

```mermaid
graph TD
    subgraph "Environment Management"
        A["OvercookedEnvironment"] --> B["World"]
        A --> C["SimAgents[]"]
    end
    
    subgraph "Planning Systems"
        D["STRIPSWorld"] --> A
        E["BayesianDelegator"] -.-> A
        F["Navigation Planning"] --> A
    end
    
    subgraph "Visualization"
        G["GameImage"] --> A
    end
    
    A --> H["step()"]
    H --> I["check_collisions()"]
    H --> J["execute_navigation()"]
    H --> K["done()"]
    
    B --> L["Objects"]
    B --> M["GridSquares"]
    B --> N["Reachability Graph"]
    
    C --> O["Agent Actions"]
    C --> P["Agent States"]
```

Sources: [gym_cooking/envs/overcooked_environment.py:34-472](). [docs/design.md:1-66]().

### Environment Step Cycle

```mermaid
sequenceDiagram
    participant Main
    participant OvercookedEnv as "OvercookedEnvironment"
    participant Agents as "SimAgents"
    participant World
    participant Game as "GameImage"
    
    Main->>OvercookedEnv: step(action_dict)
    Note over OvercookedEnv: Increment timestep
    
    OvercookedEnv->>Agents: Update agent actions
    OvercookedEnv->>OvercookedEnv: check_collisions()
    Note over OvercookedEnv: Store previous state
    
    OvercookedEnv->>OvercookedEnv: execute_navigation()
    OvercookedEnv->>World: interact(agent, world)
    
    OvercookedEnv->>OvercookedEnv: display()
    OvercookedEnv->>Game: save_image_obs()
    OvercookedEnv->>Game: get_image_obs()
    
    OvercookedEnv->>OvercookedEnv: done()
    OvercookedEnv->>OvercookedEnv: reward()
    
    OvercookedEnv-->>Main: return new_obs, reward, done, info
```

Sources: [gym_cooking/envs/overcooked_environment.py:183-217]().

## OvercookedEnvironment

The `OvercookedEnvironment` class is the central component of the system, implemented as a standard OpenAI Gym environment. It coordinates all other components and manages the simulation.

### Key Responsibilities

- Initializing and resetting the environment
- Loading levels from text files
- Managing the simulation step cycle
- Checking for collisions between agents
- Handling agent navigation and interactions
- Computing rewards and determining episode termination
- Providing observations (both symbolic and image-based)

### Initialization and Loading

When the environment is initialized, it:

1. Sets up a World object to track environment state
2. Loads the specified level layout (counters, ingredients, etc.)
3. Creates SimAgent objects at specified positions
4. Initializes recipes and generates subtasks using STRIPSWorld
5. Computes and caches distances between objects for pathfinding
6. Sets up visualization if required

Sources: [gym_cooking/envs/overcooked_environment.py:37-175]().

## World Management

The World class represents the physical environment where agents operate. It maintains the state of all objects and grid squares in the environment.

### World Structure

```mermaid
classDiagram
    class World {
        +objects: Dict
        +width: int
        +height: int
        +distances: Dict
        +reachability_graph: Graph
        +loc_to_gridsquare: Dict
        +insert(obj)
        +get_object_at(location)
        +get_object_list()
        +get_gridsquare_at(location)
        +make_reachability_graph()
        +get_lower_bound_between()
    }
    
    class GridSquare {
        +name: string
        +location: tuple
        +collidable: bool
    }
    
    class Object {
        +name: string
        +location: tuple
        +contents: any
    }
    
    World "1" --> "*" GridSquare: contains
    World "1" --> "*" Object: contains
```

Sources: [gym_cooking/envs/overcooked_environment.py:14-15](), [docs/design.md:15-18]().

### Key Concepts

- **Objects**: Ingredients, plates, and other items that agents can interact with
- **GridSquares**: Floor, counter, cutboard, and delivery locations that define the environment layout
- **Reachability Graph**: A graph representation of possible agent movements for navigation planning
- **Distances Cache**: Pre-computed distances between locations for efficient pathfinding

## Agent Management

Agents in the environment are represented by SimAgent objects, which track the physical state of each agent.

### SimAgent Structure

```mermaid
classDiagram
    class SimAgent {
        +name: string
        +id_color: string
        +location: tuple
        +holding: Object
        +action: tuple
        +get_repr()
        +print_status()
    }
    
    class Object {
        +name: string
        +location: tuple
        +contents: any
    }
    
    SimAgent "1" --> "0..1" Object: holding
```

Sources: [gym_cooking/envs/overcooked_environment.py:16](), [docs/design.md:19-22]().

### Agent Interactions

The environment mediates all agent interactions through the `interact` function, which handles:

- Movement in the environment
- Picking up and putting down objects
- Interactions with special grid squares (e.g., cutting boards)

## Planning Systems

The gym-cooking environment incorporates three types of planning systems:

### Recipe Planning

```mermaid
graph TD
    A["STRIPSWorld"] --> B["get_subtasks()"]
    B --> C["Subtasks[]"]
    
    subgraph "Subtask Types"
        D["Chop"]
        E["Deliver"]
        F["Merge"]
    end
    
    C --> D
    C --> E
    C --> F
    
    G["Recipes[]"] --> A
    H["World"] --> A
```

Sources: [gym_cooking/envs/overcooked_environment.py:1-4](), [gym_cooking/envs/overcooked_environment.py:268-275]().

The STRIPSWorld planner decomposes recipes into executable subtasks using STRIPS-style planning.

### Delegation Planning

```mermaid
graph TD
    A["BayesianDelegator"] --> B["infer_subtasks()"]
    B --> C["Agent Task Assignments"]
    
    D["Uniform Priors"] --> E["Different Delegation Strategies"]
    F["Divide & Conquer"] --> E
    G["Fixed Beliefs"] --> E
    H["Greedy"] --> E
    A --> E
```

Sources: [gym_cooking/envs/overcooked_environment.py:6-7]().

The Bayesian Delegator uses theory of mind to infer other agents' intentions and assign subtasks accordingly.

### Navigation Planning

```mermaid
graph TD
    A["World.reachability_graph"] --> B["Path Planning"]
    C["World.distances"] --> B
    
    B --> D["Agent Actions"]
    D --> E["execute_navigation()"]
    E --> F["interact()"]
```

Sources: [gym_cooking/envs/overcooked_environment.py:9-10](), [gym_cooking/envs/overcooked_environment.py:431-434]().

The navigation system handles agent movement and uses cached distances between locations for efficient pathfinding.

## Visualization System

The environment uses Pygame for visualization through the GameImage class.

```mermaid
graph TD
    A["OvercookedEnvironment"] --> B["GameImage"]
    B --> C["get_image_obs()"]
    B --> D["save_image_obs()"]
    
    B --> E["Game"]
    E --> F["pygame"]
    
    E --> G["draw_gridsquare()"]
    E --> H["draw_agent()"]
    E --> I["draw_object()"]
```

Sources: [gym_cooking/envs/overcooked_environment.py:17-18](), [gym_cooking/envs/overcooked_environment.py:168-176]().

The visualization system generates both on-screen displays and image observations that can be used for reinforcement learning.

## Data Flow

The following diagram illustrates the data flow through the system during an episode:

```mermaid
flowchart TD
    A["main.py"] --> |"initialize"| B["OvercookedEnvironment"]
    B --> |"reset()"| C["Initial State"]
    
    subgraph "Episode Loop"
        D["Agent Policies"] --> |"actions"| E["step()"]
        E --> |"observations"| D
        E --> |"check_collisions()"| F["Collision Resolution"]
        F --> |"execute_navigation()"| G["State Update"]
        G --> |"done(), reward()"| H["Episode Termination"]
    end
    
    C --> D
    
    subgraph "Observation Types"
        I["Symbolic State"]
        J["Image Observations"]
    end
    
    E --> I
    E --> J
```

Sources: [gym_cooking/envs/overcooked_environment.py:143-217]().

## Environment Configuration

The environment can be configured in several ways:

1. **Level Layout**: Defined in text files under `utils/levels/` specifying the kitchen layout, ingredients, and agent starting positions
2. **Recipes**: Defined in `recipe_planner/recipe.py` specifying ingredients and steps
3. **Agent Models**: Different coordination strategies can be specified for each agent

Sources: [gym_cooking/envs/overcooked_environment.py:91-141](), [README.md:63-73]().

## Summary

The Core Architecture of gym-cooking is built around the `OvercookedEnvironment` class, which coordinates the World, SimAgents, and planning systems. The environment uses STRIPS-based planning for recipes, Bayesian Delegation for task assignment, and graph-based planning for navigation. The system follows a standard gym environment interface but with extensions for multi-agent coordination and planning.

---

