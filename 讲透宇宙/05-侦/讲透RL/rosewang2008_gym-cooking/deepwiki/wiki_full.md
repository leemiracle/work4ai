# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The `gym-cooking` repository provides a multi-agent reinforcement learning environment inspired by the game Overcooked, designed for studying collaborative behavior between agents. This environment focuses on modeling Theory of Mind capabilities where agents can infer the intentions of other agents through Bayesian inference, enabling sophisticated coordination without explicit communication.

For installation instructions and setup, see [Installation & Setup](#2). For details on specific components like the Bayesian Delegation system, see [Bayesian Delegation System](#3.2).

## System Purpose

`gym-cooking` implements a customizable environment where multiple agents collaborate to complete cooking recipes. The primary contribution is the Bayesian Delegation framework, which enables agents to:
- Infer other agents' intentions through inverse planning
- Coordinate high-level task allocation dynamically  
- Adapt to others' behavior in real-time
- Handle collaboration with unknown agent types (ad-hoc teamwork)

The environment serves as a platform for studying multi-agent collaboration, social learning, and theory of mind in artificial agents.

Sources: [README.md:15-23]()

## Core Architecture

The system architecture centers around the `OvercookedEnvironment` class that manages several specialized components:

```mermaid
graph TD
    A["main.py"] --> B["OvercookedEnvironment"]
    B --> C["Recipe Planning"]
    B --> D["Delegation Planning"]
    B --> E["Navigation Planning"]
    B --> F["World Management"]
    B --> G["Agent Management"]
    B --> H["Game Visualization"]
    
    C --> C1["STRIPSWorld"]
    C --> C2["Recipe Definitions"]
    
    D --> D1["BayesianDelegator"]
    D --> D2["Other Delegation Models"]
    
    F --> F1["World State"]
    F --> F2["Level Layouts"]
    
    G --> G1["SimAgents"]
    
    H --> H1["Game/GameImage"]
    H --> H2["Graphical Assets"]
```

The system operates by:
1. Loading a level configuration and recipe definition
2. Initializing the environment state with world objects and agents
3. Using recipe planning to decompose goals into subtasks
4. Employing delegation planning to assign subtasks to agents
5. Executing navigation planning for agent movements
6. Visualizing the environment state through the pygame interface

Sources: [README.md:15-23](), [README.md:52-56]()

## Available Agent Models

The environment implements several agent modeling approaches, with Bayesian Delegation being the primary focus:

```mermaid
graph LR
    A["OvercookedEnvironment"] --> B["Agent Models"]
    
    B --> C["bd: Bayesian Delegation"]
    B --> D["up: Uniform Priors"]
    B --> E["dc: Divide & Conquer"]
    B --> F["fb: Fixed Beliefs"]
    B --> G["greedy: Greedy"]
    
    C --> H["Theory of Mind"]
    C --> I["Task Inference"]
    
    subgraph "Task Execution"
      J["Recipe Planning"]
      K["Navigation Planning"]
    end
    
    C --> Task_Execution
    D --> Task_Execution
    E --> Task_Execution
    F --> Task_Execution
    G --> Task_Execution
```

The agent models differ in how they approach task allocation:
- **Bayesian Delegation (bd)**: Uses inverse planning to infer other agents' intentions
- **Uniform Priors (up)**: Assigns equal probability to all possible agent intentions
- **Divide & Conquer (dc)**: Statically divides subtasks among agents
- **Fixed Beliefs (fb)**: Uses predetermined beliefs about other agents
- **Greedy**: Selects the nearest available subtask

Sources: [README.md:65-76]()

## Environment Configuration and Workflow

The environment supports various configuration options and can be used in both automated experiments and manual control modes:

```mermaid
flowchart TD
    A["main.py Command Line Arguments"] --> B["Environment Configuration"]
    B --> C["Level Selection"]
    B --> D["Number of Agents (1-4)"]
    B --> E["Agent Model Selection"]
    
    F["Level Files"] --> G["Environment Layout"]
    F --> H["Recipe Definition"]
    F --> I["Agent Starting Positions"]
    
    J["Environment Initialization"] --> K["Game Loop"]
    K --> L["Agent Actions"]
    L --> M["Environment Updates"]
    M --> N["Observations/Rewards"]
    N --> K
    
    O["Visualization"] --> P["Image Observations"]
    O --> Q["Recording (--record flag)"]
    
    R["Manual Control (--play flag)"] --> S["Arrow Key Movement"]
    R --> T["Agent Switching (1,2,3,4 keys)"]
```

The workflow typically involves:
1. Configuring the environment through command line arguments
2. Initializing agents with specified models
3. Running the environment step by step, with agents selecting actions
4. Collecting results and visualization data

The environment can be run in different modes:
- **Experiment mode**: Automated agent interaction (`python main.py --num-agents 2 --level partial-divider_salad --model1 bd --model2 bd`)
- **Manual mode**: Human-controlled agents (`python main.py --num-agents 2 --level open-divider_salad --play`)
- **Recording mode**: Saves observation images (`--record` flag)

Sources: [README.md:63-95]()

## Environment Data Flow

The following diagram illustrates how data flows through the system during operation:

```mermaid
flowchart TD
    A["main.py"] --> B["OvercookedEnvironment"]
    
    B --> C{"Environment State"}
    C --> D["World"]
    C --> E["Agents"]
    C --> F["Recipes"]
    
    G["Agent Actions"] --> B
    B --> H["Process Actions"]
    H --> I["Update World State"]
    I --> J["Generate Observations"]
    
    K["Recipe Planner"] --> L["Subtasks"]
    L --> M["Task Assignment"]
    M --> N["Agent Policies"]
    N --> G
    
    O["Game Visualization"] --> P["Image Observations"]
    P --> Q["info['image_obs']"]
```

Key data entities include:
- Environment state containing world objects, agent positions, and recipe progress
- Agent actions determining movement and interactions with objects
- Subtasks generated by the recipe planner
- Image observations rendered by the visualization system

Sources: [README.md:84]()

## Available Environments and Recipes

The environment includes various layouts and recipe types to test different collaboration scenarios:

| Layout Type | Description | Available Recipes |
|-------------|-------------|-------------------|
| Open divider | Fully open space | Salad, Tomato-Lettuce, Full Salad |
| Partial divider | Space with partial barriers | Salad, Tomato-Lettuce, Full Salad |
| Full divider | Space with significant barriers | Salad, Tomato-Lettuce, Full Salad |

Each recipe requires different sequences of actions:
- **Salad**: Requires lettuce to be chopped
- **Tomato-Lettuce**: Requires both tomato and lettuce to be chopped and combined
- **Full Salad**: Requires tomato, lettuce, and onion to be chopped and combined

These environments create varying levels of task interdependence and collaboration requirements.

Sources: [README.md:12](), [README.md:17-20]()

## Usage and Evaluation

The environment can be used to:
1. Evaluate different agent models in self-play or ad-hoc collaboration scenarios
2. Study emergent division of labor in multi-agent systems
3. Test new coordination algorithms against baseline approaches
4. Generate visualizations and metrics for analysis

Performance is typically measured by:
- Steps to completion
- Task completion rate
- Efficiency of collaboration

For details on running experiments and producing evaluations, see [Running Experiments](#4.2) and [Visualization Tools](#4.3).

Sources: [README.md:98-122]()

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [setup.py](setup.py)

</details>



This document provides instructions for installing the gym-cooking repository and setting up the environment for running multi-agent reinforcement learning experiments. For information about using the environment after installation, see [Usage Guide](#4).

## Prerequisites

Before installing the gym-cooking repository, ensure you have:

- Python 3.6 or higher
- pip (Python package installer)
- Git (for cloning the repository)

## Installation Process

### Installation Workflow

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Navigate to Repository Root"]
    B --> C["Install Package & Dependencies"]
    C --> D["pip install -e ."]
    D --> E["Verify Installation"]
```

### Step-by-Step Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/rosewang2008/gym-cooking.git
   ```

2. Navigate to the repository directory:
   ```bash
   cd gym-cooking
   ```

3. Install the package in development mode:
   ```bash
   pip install -e .
   ```

   This installs the package in development mode, allowing you to modify the code without reinstallation.

Sources: [setup.py:1-31]()

## Package Dependencies

The gym-cooking repository requires several dependencies, categorized by their function:

```mermaid
graph TD
    A["gym_cooking Dependencies"] --> B["Core Libraries"]
    A --> C["Visualization Libraries"]
    A --> D["Data Processing Libraries"]
    A --> E["Utility Libraries"]
    
    B --> B1["gym (0.17.2)"]
    B --> B2["numpy (1.19.2)"]
    B --> B3["scipy (1.5.2)"]
    
    C --> C1["pygame (1.9.6)"]
    C --> C2["matplotlib (3.3.2)"]
    C --> C3["seaborn (0.11.0)"]
    C --> C4["Pillow (>=8.1.1)"]
    C --> C5["pyglet (1.5.0)"]
    
    D --> D1["pandas (1.1.2)"]
    D --> D2["networkx (2.5)"]
    
    E --> E1["cloudpickle (1.3.0)"]
    E --> E2["dill (0.3.2)"]
    E --> E3["tqdm (4.50.1)"]
    E --> E4["termcolor (1.1.0)"]
```

All dependencies are specified with exact versions to ensure compatibility across different systems.

Sources: [setup.py:9-30]()

## Package Structure

The package follows a standard Python package structure. After installation, the gym-cooking environment is registered with the OpenAI Gym framework, making it available for use like any other gym environment.

```mermaid
flowchart LR
    A["setup.py"] --> B["Package Configuration"]
    B --> C["Name: gym_cooking"]
    B --> D["Version: 0.0.1"]
    B --> E["Description: Too Many Cooks: Overcooked environment"]
    
    F["__init__.py"] --> G["Environment Registration"]
    G --> H["Makes environments available through gym.make()"]
```

Sources: [setup.py:3-7]()

## Verifying Installation

After installation, verify that the package works correctly by:

1. Importing the package in Python:
   ```python
   import gym_cooking
   ```

2. Attempting to create an environment:
   ```python
   import gym
   env = gym.make('gym_cooking:overcookedEnv-v0')
   ```

If no errors occur, the installation was successful.

## Development Environment Setup

For development work, it's recommended to use a virtual environment to isolate the gym-cooking installation:

```bash
# Create a virtual environment
python -m venv venv

# Activate the virtual environment
# On Unix/macOS:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install in development mode
pip install -e .
```

### Version Control Considerations

When developing with the gym-cooking repository, be aware of files that should not be committed:

| File Type | Description | Examples |
|-----------|-------------|----------|
| Compiled Python files | Generated by Python interpreter | `*.pyc`, `__pycache__/` |
| Data files | Generated during experiments | `*.zip`, `*.out`, `*.pkl`, `*.pdf` |
| Metrics and outputs | Experimental results | `gym_cooking/misc/metrics/*data*/` |
| Game recordings | Recorded gameplay | `gym_cooking/misc/game/record/` |
| Screenshots | Visual outputs | `gym_cooking/misc/game/screenshots/` |
| Build artifacts | Generated during build | `build/`, `dist/`, `*.egg-info/` |

Sources: [.gitignore:1-131]()

## Troubleshooting

Common installation issues and their solutions:

1. **Pygame installation fails**:
   - On Linux, you may need to install SDL dependencies:
     ```bash
     sudo apt-get install python-dev libsdl-image1.2-dev libsdl-mixer1.2-dev libsdl-ttf2.0-dev libsdl1.2-dev libsmpeg-dev python-numpy libportmidi-dev
     ```

2. **Import errors after installation**:
   - Ensure your Python path includes the installation directory
   - Verify all dependencies were installed correctly

3. **Visualization issues**:
   - Ensure Pygame is properly installed
   - Check that your system supports the required graphical capabilities

---

# Page: Core Architecture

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

# Page: Environment

# Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_cooking/__init__.py](gym_cooking/__init__.py)
- [gym_cooking/envs/__init__.py](gym_cooking/envs/__init__.py)
- [gym_cooking/envs/overcooked_environment.py](gym_cooking/envs/overcooked_environment.py)

</details>



This document describes the `OvercookedEnvironment` class, which serves as the core simulation environment in the gym-cooking repository. The environment manages the world state, agents, recipes, and their interactions in a multi-agent cooking domain inspired by the game Overcooked. This page focuses on the environment's structure, lifecycle, and key functionalities like navigation and collision handling.

For information about the Bayesian Delegation system that runs on top of this environment, see [Bayesian Delegation System](#3.2).

## Environment Overview

The `OvercookedEnvironment` implements the OpenAI Gym interface (`gym.Env`), providing a standardized way to interact with the simulation. It serves as the central component that orchestrates:

1. World state management (grid layout, objects)
2. Agent management (movement, actions, collisions)
3. Recipe planning and tracking
4. Observation generation
5. Visualization

```mermaid
flowchart TD
    A["OvercookedEnvironment"] --> B["World Management"]
    A --> C["Agent Management"]
    A --> D["Recipe Planning"]
    A --> E["Collision Handling"]
    A --> F["Visualization"]
    
    B --> B1["GridSquares (Floor, Counter, etc.)"]
    B --> B2["Objects (Tomato, Plate, etc.)"]
    B --> B3["Reachability Graph"]
    
    C --> C1["SimAgents"]
    C --> C2["Agent Actions"]
    
    D --> D1["STRIPSWorld"]
    D --> D2["Subtasks Generation"]
    
    E --> E1["Inter-agent Collisions"]
    E --> E2["World Collisions"]
    
    F --> F1["GameImage"]
    F --> F2["Image Observations"]
```

Sources: [gym_cooking/envs/overcooked_environment.py:34-73](gym_cooking/envs/overcooked_environment.py:34-73), [gym_cooking/envs/overcooked_environment.py:143-177](gym_cooking/envs/overcooked_environment.py:143-177)

## Environment Lifecycle

The `OvercookedEnvironment` follows the standard Gym environment lifecycle with initialization, reset, step, and termination phases.

```mermaid
stateDiagram-v2
    [*] --> Initialization: "__init__(arglist)"
    Initialization --> Reset: "reset()"
    Reset --> Step: "step(action_dict)"
    Step --> Step: "Not done"
    Step --> Termination: "done()"
    Termination --> Reset: "New episode"
    Reset --> [*]: "close()"
    
    state Initialization {
        init1: "Set filename"
        init2: "Initialize data structures"
    }
    
    state Reset {
        reset1: "Create new World"
        reset2: "Load level"
        reset3: "Generate subtasks"
        reset4: "Cache distances"
        reset5: "Initialize visualization"
    }
    
    state Step {
        step1: "Get agent actions"
        step2: "Check collisions"
        step3: "Execute navigation"
        step4: "Update visualization"
        step5: "Return observation, reward, done, info"
    }
    
    state Termination {
        term1: "Check max timesteps"
        term2: "Check recipe completion"
        term3: "Set termination info"
    }
```

Sources: [gym_cooking/envs/overcooked_environment.py:37-48](gym_cooking/envs/overcooked_environment.py:37-48), [gym_cooking/envs/overcooked_environment.py:143-177](gym_cooking/envs/overcooked_environment.py:143-177), [gym_cooking/envs/overcooked_environment.py:183-217](gym_cooking/envs/overcooked_environment.py:183-217), [gym_cooking/envs/overcooked_environment.py:220-248](gym_cooking/envs/overcooked_environment.py:220-248)

### Initialization

The `OvercookedEnvironment` is initialized with an `arglist` parameter containing configuration options like the level name, number of agents, seed, and agent models.

### Reset

The `reset()` method:
1. Creates a new `World` instance
2. Clears recipes and agents
3. Loads the specified level
4. Generates subtasks for recipes
5. Builds the reachability graph
6. Caches distances between locations
7. Initializes visualization if needed

### Step

The `step(action_dict)` method:
1. Advances the time step
2. Assigns actions to each agent
3. Checks for collisions
4. Executes navigation
5. Updates the display
6. Returns the new observation, reward, done flag, and additional info

### Termination

The environment terminates when:
1. The maximum number of timesteps is reached, or
2. All delivery subtasks are completed

Sources: [gym_cooking/envs/overcooked_environment.py:220-248](gym_cooking/envs/overcooked_environment.py:220-248)

## Level Loading

The environment loads levels from text files that define the kitchen layout, recipes, and agent starting positions.

```mermaid
flowchart TD
    A["load_level(level, num_agents)"] --> B["Read Level File"]
    B --> C["Phase 1: Parse Kitchen Map"]
    B --> D["Phase 2: Parse Recipes"]
    B --> E["Phase 3: Parse Agent Locations"]
    
    C --> C1["Create GridSquares (Floor, Counter, etc.)"]
    C --> C2["Create Objects (Tomato, Plate, etc.)"]
    
    D --> D1["Add Recipe Objects"]
    
    E --> E1["Create SimAgents at starting positions"]
    
    A --> F["Calculate World Dimensions"]
    A --> G["Initialize Distances Dictionary"]
```

The level file contains three sections separated by blank lines:
1. Kitchen map - a grid of characters representing different objects and grid squares
2. Recipe list - names of recipe classes to instantiate
3. Agent starting locations - coordinates for each agent

Example of the level parsing process:
1. For the kitchen map, each character is mapped to a specific object or grid square
2. Recipe names are mapped to actual recipe class instances
3. Agent locations are used to create `SimAgent` objects

Sources: [gym_cooking/envs/overcooked_environment.py:91-140](gym_cooking/envs/overcooked_environment.py:91-140)

## Recipe Planning

Once the level is loaded, the environment uses the `STRIPSWorld` class to generate subtasks for completing the recipes.

```mermaid
flowchart LR
    A["run_recipes()"] --> B["Create STRIPSWorld"]
    B --> C["get_subtasks()"]
    C --> D["Return all_subtasks"]
    
    subgraph "Subtask Types"
        E["Chop"]
        F["Deliver"]
        G["Merge"]
    end
    
    D --> E
    D --> F
    D --> G
```

Each recipe is broken down into executable subtasks (Chop, Deliver, Merge) that agents can perform. These subtasks are used by the delegation planner to assign tasks to agents.

Sources: [gym_cooking/envs/overcooked_environment.py:268-275](gym_cooking/envs/overcooked_environment.py:268-275)

## Navigation and Collision Handling

The environment handles agent movement and collisions through a sophisticated system.

### Collision Detection

The collision detection system prevents:
1. Agents from walking through collidable objects
2. Agents from occupying the same space
3. Agents from swapping places

```mermaid
flowchart TD
    A["check_collisions()"] --> B["For each agent pair"]
    B --> C["is_collision()"]
    C --> D{"Collision detected?"}
    D -- "Yes" --> E["Set agent action to (0,0)"]
    D -- "No" --> F["Allow original action"]
    
    subgraph "Collision Types"
        G["Agent-World Collision"]
        H["Inter-agent Collision"]
        I["Position Swap"]
    end
    
    C --> G
    C --> H
    C --> I
```

When a collision is detected, the affected agent's action is set to (0,0), preventing movement for that time step.

Sources: [gym_cooking/envs/overcooked_environment.py:359-430](gym_cooking/envs/overcooked_environment.py:359-430)

### Navigation Execution

After collision checking, the `execute_navigation()` method applies the agent actions and updates the world state.

Sources: [gym_cooking/envs/overcooked_environment.py:431-435](gym_cooking/envs/overcooked_environment.py:431-435)

## Distance Calculation and Caching

The environment pre-computes distances between all important locations in the environment using NetworkX shortest path algorithms. This optimization allows for efficient path planning.

```mermaid
flowchart TD
    A["cache_distances()"] --> B["Get source objects"]
    A --> C["Get destination objects"]
    A --> D["For each source-destination pair"]
    D --> E["Calculate shortest path"]
    D --> F["Cache distance in self.distances"]
    A --> G["Store distances in world.distances"]
```

The distance cache is used for:
1. Calculating lower bounds for subtask completion
2. Heuristic navigation planning
3. Bayesian delegation calculations

Sources: [gym_cooking/envs/overcooked_environment.py:437-471](gym_cooking/envs/overcooked_environment.py:437-471)

## Environment Components

### World

The `World` object manages the grid layout, objects, and their interactions. The environment creates a new `World` instance during reset.

Key world components:
- Grid squares (Floor, Counter, Cutboard, Delivery)
- Objects (Tomato, Lettuce, Plate, etc.)
- Reachability graph for navigation

### SimAgents

`SimAgent` objects represent the agents in the environment. Each agent has:
- A name and color identifier
- A current location
- A held object (if any)
- A current action

### Recipes and Subtasks

Recipes define the goals of the environment, and subtasks are the individual steps needed to complete those recipes. The `STRIPSWorld` planner breaks down recipes into executable subtasks.

Sources: [gym_cooking/envs/overcooked_environment.py:143-147](gym_cooking/envs/overcooked_environment.py:143-147), [gym_cooking/envs/overcooked_environment.py:268-275](gym_cooking/envs/overcooked_environment.py:268-275)

## Visualization

The environment includes visualization capabilities through the `GameImage` class. This provides both a visual representation for human observation and image-based observations for learning agents.

### Text-based Display

A simple text-based representation of the environment is available through the `display()` and `update_display()` methods.

### Image-based Display

When initialized with `record=True` or `with_image_obs=True`, the environment creates a `GameImage` instance that renders the environment using pygame.

Sources: [gym_cooking/envs/overcooked_environment.py:168-177](gym_cooking/envs/overcooked_environment.py:168-177), [gym_cooking/envs/overcooked_environment.py:254-262](gym_cooking/envs/overcooked_environment.py:254-262)

## API Reference

| Method | Description |
|--------|-------------|
| `__init__(arglist)` | Initializes the environment with configuration options |
| `reset()` | Resets the environment to its initial state |
| `step(action_dict)` | Takes a step in the environment using the provided actions |
| `close()` | Closes the environment |
| `load_level(level, num_agents)` | Loads a level configuration from a file |
| `run_recipes()` | Generates subtasks for recipes using STRIPSWorld |
| `done()` | Checks if the episode is finished |
| `reward()` | Calculates the reward for the current state |
| `check_collisions()` | Checks for and resolves collisions between agents |
| `execute_navigation()` | Executes agent navigation actions |
| `cache_distances()` | Pre-computes distances between locations |

Sources: [gym_cooking/envs/overcooked_environment.py:34-472](gym_cooking/envs/overcooked_environment.py:34-472)

## Environment Registration

The environment is registered with OpenAI Gym as "overcookedEnv-v0", allowing it to be used with standard Gym interfaces.

```python
register(
    id="overcookedEnv-v0",
    entry_point="gym_cooking.envs:OvercookedEnvironment",
)
```

Sources: [gym_cooking/__init__.py:1-6](gym_cooking/__init__.py:1-6)

---

# Page: Bayesian Delegation System

# Bayesian Delegation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gym_cooking/delegation_planner/bayesian_delegator.py](gym_cooking/delegation_planner/bayesian_delegator.py)
- [gym_cooking/delegation_planner/delegator.py](gym_cooking/delegation_planner/delegator.py)
- [gym_cooking/delegation_planner/utils.py](gym_cooking/delegation_planner/utils.py)

</details>



## Purpose and Scope

The Bayesian Delegation System is a core component of the gym-cooking environment that enables autonomous agents to coordinate their actions without explicit communication. It implements a Theory of Mind approach where agents reason about each other's intentions through Bayesian inference. This page documents the architecture, components, and implementation details of this system.

For information about the overall environment architecture, see [Core Architecture](#3). For details on how recipes are planned, see [Recipe Planning](#3.3).

## System Overview

The Bayesian Delegation System allows agents to infer what tasks other agents are likely to perform based on their observed behavior. It uses Bayesian inference to update beliefs about task allocations and enables decentralized coordination through implicit communication.

```mermaid
flowchart TB
    subgraph "Bayesian Delegation System"
        BD["BayesianDelegator"]
        SAD["SubtaskAllocDistribution"]
        SA["SubtaskAllocation"]
        
        BD -->|"maintains"| SAD
        SAD -->|"consists of"| SA
    end
    
    subgraph "External Components"
        ENV["OvercookedEnvironment"]
        PLN["NavigationPlanner"]
        TASK["Subtasks"]
    end
    
    ENV -->|"provides observations"| BD
    BD -->|"infers intentions"| BD
    BD -->|"uses"| PLN
    TASK -->|"assigned to agents"| BD
    BD -->|"selects subtask"| TASK
```

Sources: [gym_cooking/delegation_planner/bayesian_delegator.py]()

## Key Components

### BayesianDelegator

The primary class that implements Bayesian Delegation is `BayesianDelegator`. It inherits from the base `Delegator` class and adds Bayesian inference capabilities.

```mermaid
classDiagram
    class Delegator {
        +delegate(agents, tasks)*
        +assign(agents, delegated_tasks)
    }
    
    class BayesianDelegator {
        +agent_name: str
        +all_agent_names: list
        +model_type: str
        +priors: str
        +planner: NavigationPlanner
        +probs: SubtaskAllocDistribution
        +incomplete_subtasks: list
        +set_priors(obs, incomplete_subtasks, priors_type)
        +bayes_update(obs_tm1, actions_tm1, beta)
        +select_subtask(agent_name)
    }
    
    Delegator <|-- BayesianDelegator
```

Sources: [gym_cooking/delegation_planner/bayesian_delegator.py:17-469](), [gym_cooking/delegation_planner/delegator.py:1-9]()

### SubtaskAllocation

A `namedtuple` that represents the assignment of a subtask to one or more agents:

```python
SubtaskAllocation = namedtuple("SubtaskAllocation", "subtask subtask_agent_names")
```

Where:
- `subtask`: A subtask object (or None for no task)
- `subtask_agent_names`: A tuple of agent names assigned to this subtask

Sources: [gym_cooking/delegation_planner/bayesian_delegator.py:14]()

### SubtaskAllocDistribution

Manages a probability distribution over possible subtask allocations. This class is responsible for:
- Tracking probabilities for different allocations
- Normalizing probabilities
- Finding the most likely allocation
- Updating beliefs based on new evidence

Sources: [gym_cooking/delegation_planner/utils.py:8-89]()

## Delegation Models

The system supports multiple delegation models that determine how agents form beliefs about task allocations.

| Model Type | Description | Implementation |
|------------|-------------|----------------|
| Bayesian Delegation (bd) | Full Bayesian inference over agent intentions | Uses spatial priors and action-based updates |
| Uniform Priors (up) | Bayesian inference but starts with uniform priors | Uses uniform priors over subtask allocations |
| Divide & Conquer (dc) | Assumes agents work on different tasks | Considers only allocations where each agent has a unique subtask |
| Fixed Beliefs (fb) | Beliefs don't change after initialization | Skips Bayesian updates |
| Greedy | Agents only consider their own tasks | Only updates beliefs about its own subtasks |

Sources: [gym_cooking/delegation_planner/bayesian_delegator.py:17-33](), [README.md:71-76]()

## Theory of Mind Process

The Bayesian Delegation system implements a Theory of Mind approach through several key mechanisms:

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant BD as "BayesianDelegator"
    participant Planner as "NavigationPlanner"
    participant Env as "Environment"
    
    Agent->>BD: Initialize with model type
    BD->>BD: set_priors(observation, subtasks, priors_type)
    
    loop For each timestep
        Env->>Agent: Provide observation (obs_t)
        Agent->>BD: Pass previous observation and actions
        BD->>BD: bayes_update(obs_tm1, actions_tm1, beta)
        BD->>Planner: Calculate Q-values for actions
        Planner->>BD: Return action probabilities
        BD->>BD: Update subtask allocation beliefs
        BD->>Agent: select_subtask(agent_name)
        Agent->>Env: Take action based on selected subtask
    end
```

Sources: [gym_cooking/delegation_planner/bayesian_delegator.py:422-468](), [gym_cooking/delegation_planner/bayesian_delegator.py:405-413]()

## Belief Initialization

When an agent initializes its beliefs about subtask allocations, it follows these steps:

1. Generate possible subtask allocations based on model type
2. Prune impossible or illogical allocations
3. Assign prior probabilities based on spatial metrics or uniformly

Spatial priors are calculated based on the distance between agents and subtask objects, with higher probability given to allocations where agents are closer to their assigned tasks.

Sources: [gym_cooking/delegation_planner/bayesian_delegator.py:136-170]()

## Bayesian Update Process

The heart of the system is the Bayesian update process, which allows agents to update their beliefs based on observed actions:

```mermaid
flowchart TD
    A["obs_tm1, actions_tm1"] --> B["Filter impossible allocations"]
    B --> C["For each subtask allocation"]
    C --> D["Calculate p(actions|subtask) for each agent/subtask pair"]
    D --> E["Update belief with Bayesian inference"]
    E --> F["Normalize probabilities"]
    F --> G["Updated belief distribution"]
    
    subgraph "Action Probability Calculation"
        H["prob_nav_actions()"]
        I["Get Q-values for observed actions"]
        J["Get Q-values for alternative actions"]
        K["Calculate softmax probabilities"]
        
        H --> I
        I --> J
        J --> K
    end
    
    D -.-> H
```

Sources: [gym_cooking/delegation_planner/bayesian_delegator.py:422-468](), [gym_cooking/delegation_planner/bayesian_delegator.py:219-286]()

## Inferring Other Agents' Intentions

A key capability of the Bayesian Delegation system is its ability to infer other agents' intentions and use these inferences for planning:

```mermaid
flowchart LR
    A["Agent's current beliefs"] --> B["select_subtask(other_agent)"]
    B --> C["Infer most likely subtask and collaborators"]
    C --> D["Create planner with inferred settings"]
    D --> E["Use to predict other agent's actions"]
    E --> F["Plan own actions accounting for others"]
    
    subgraph "Level 1 Planning"
        G["get_appropriate_state_and_other_agent_planners()"]
        H["Modify state based on beliefs"]
        I["Create planners for other agents"]
        
        G --> H
        G --> I
    end
    
    E -.-> G
```

Sources: [gym_cooking/delegation_planner/bayesian_delegator.py:174-217](), [gym_cooking/delegation_planner/bayesian_delegator.py:405-413]()

## Types of Subtask Allocations

The system considers different types of subtask allocations based on the collaboration model:

| Allocation Type | Description | Example |
|-----------------|-------------|---------|
| Cooperative | Multiple agents work on the same subtask | (Chop Tomato, [agent1, agent2]) |
| Divide & Conquer | Agents work on different subtasks | (Chop Tomato, [agent1]), (Chop Lettuce, [agent2]) |
| Mixed | Some agents cooperate while others work independently | (Chop Tomato, [agent1, agent2]), (Chop Lettuce, [agent3]) |
| None | Agent is not assigned a subtask | (None, [agent1]) |

Sources: [gym_cooking/delegation_planner/bayesian_delegator.py:336-403]()

## Integration with Navigation Planning

The Bayesian Delegator integrates with the Navigation Planner to:
1. Determine the feasibility of subtask allocations
2. Calculate the value of different action options
3. Predict other agents' actions based on inferred intentions

This integration ensures that the delegation process considers physical constraints and efficiency.

Sources: [gym_cooking/delegation_planner/bayesian_delegator.py:77-98](), [gym_cooking/delegation_planner/bayesian_delegator.py:219-286]()

## Code Structure Mapping

```mermaid
flowchart TB
    subgraph "Delegation Planning System"
        direction TB
        A["Delegator (base class)"]
        B["BayesianDelegator"]
        C["SubtaskAllocDistribution"]
        D["SubtaskAllocation (namedtuple)"]
        
        A --> B
        B --> C
        C --> D
    end
    
    subgraph "Navigation Planning System"
        E["NavigationPlanner"]
    end
    
    subgraph "Environment"
        F["OvercookedEnvironment"]
        G["SimAgent"]
    end
    
    subgraph "Recipe Planning"
        H["STRIPSWorld"]
        I["Subtask"]
    end
    
    B -->|"uses"| E
    F -->|"provides observations"| B
    B -->|"assigns subtasks to"| G
    H -->|"generates"| I
    I -->|"allocated by"| B
```

Sources: [gym_cooking/delegation_planner/bayesian_delegator.py](), [gym_cooking/delegation_planner/delegator.py](), [gym_cooking/delegation_planner/utils.py]()

## Performance and Applications

The Bayesian Delegation System enables effective coordination in multi-agent scenarios and has been shown to outperform alternative algorithms in both self-play evaluations and ad-hoc collaborations with other agent types. This system is particularly valuable for:

1. Decentralized coordination without explicit communication
2. Ad-hoc teamwork with unknown agent types
3. Human-AI collaboration scenarios
4. Studying human-like collaborative reasoning

Sources: [README.md:15-23]()

---

# Page: Recipe Planning

# Recipe Planning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__init__.py](__init__.py)
- [docs/design.md](docs/design.md)

</details>



## Purpose and Scope

The Recipe Planning system is a core component of the gym-cooking environment responsible for decomposing high-level cooking goals into executable subtasks. It utilizes symbolic planning techniques to generate action sequences necessary for agents to complete recipes. This page covers the recipe planning architecture, recipe definitions, and the planning process. For information about how recipes are executed by agents, see [Bayesian Delegation System](#3.2).

## System Architecture

Recipe Planning bridges the gap between abstract recipe goals and concrete agent actions in the environment. It translates recipes into a sequence of subtasks that agents can execute.

```mermaid
graph TD
    A["OvercookedEnvironment"] --> B["Recipe Planning System"]
    B --> C["STRIPSWorld"]
    B --> D["Recipe Definitions"]
    
    C --> E["State Representation"]
    C --> F["Action Operators"]
    C --> G["Goal Conditions"]
    
    D --> H["Recipe Classes"]
    H --> I["Ingredient Specifications"]
    H --> J["Goal States"]
    H --> K["Merge Actions"]
    
    B --> L["Subtask Generation"]
    L --> M["Executable Agent Tasks"]
    
    M --> N["Task Execution"]
```

Sources: [docs/design.md:42-61]()

## Recipe Definitions

Recipes are defined as classes in the recipe planner module. Each recipe specifies its required ingredients, the goal state, and the necessary actions to combine ingredients.

### Recipe Components

Each recipe consists of three main components:

1. **Ingredients** - The raw components needed for the recipe
2. **Goal State** - The desired final state (completed recipe)
3. **Merge Actions** - Actions for combining ingredients

```mermaid
classDiagram
    class Recipe {
        +ingredients: List
        +goal: Object
        +merge_actions: List
        +generate_subtasks()
    }
    
    class SimpleTomato {
        +ingredients: [Tomato]
        +goal: TomatoSalad
        +merge_actions: []
    }
    
    class Salad {
        +ingredients: [Lettuce, Tomato]
        +goal: LettuceTomatoSalad
        +merge_actions: [MergeAction]
    }
    
    Recipe <|-- SimpleTomato
    Recipe <|-- Salad
```

Sources: [docs/design.md:50-65]()

### Recipe Example

As an example, the Salad recipe contains:

```
1. Ingredients: Lettuce and Tomato objects
2. Goal: A LettuceTomatoSalad object
3. Merge Actions: Actions to combine chopped lettuce and tomato
```

Sources: [docs/design.md:54-65]()

## Planning Process

The recipe planning system uses STRIPS-style planning to generate sequences of actions. STRIPS (STanford Research Institute Problem Solver) is a classical planning approach that uses:

- A representation of the current state
- A set of actions with preconditions and effects
- A goal state

```mermaid
flowchart TD
    A["Initialize Planning State"] --> B["Define Recipe Goal"]
    B --> C["Generate Action Plan"]
    C --> D["Convert to Subtasks"]
    
    subgraph "STRIPSWorld Planning"
        C --> E["Identify Current State"]
        E --> F["Find Applicable Actions"]
        F --> G["Select Action"]
        G --> H["Apply Action Effects"]
        H --> I["Check Goal Reached"]
        I -->|"No"| E
        I -->|"Yes"| J["Return Plan"]
    end
    
    J --> D
    D --> K["Return Executable Subtasks"]
```

Sources: [docs/design.md:42-47]()

## Subtask Generation

The planning system decomposes recipes into a sequence of primitive actions that agents can execute:

1. **Object Collection** - Retrieving necessary ingredients
2. **Object Preparation** - Actions like chopping ingredients
3. **Object Combination** - Merging prepared ingredients
4. **Delivery** - Delivering the completed recipe

These subtasks are then made available for delegation to agents in the environment.

## Integration with Environment

Recipe planning is tightly integrated with the overall environment:

```mermaid
sequenceDiagram
    participant A as "OvercookedEnvironment"
    participant B as "Recipe Planner"
    participant C as "STRIPSWorld"
    participant D as "World State"
    
    A->>B: Initialize with recipes
    B->>C: Create STRIPS representation
    A->>D: Update world state
    D->>C: Provide current state
    A->>B: Request subtasks
    B->>C: Generate plan
    C->>B: Return action sequence
    B->>A: Return executable subtasks
```

Sources: [docs/design.md:13-21]()

## Recipe Customization

The system is designed to be customizable, allowing users to define new recipes by:

1. Adding new ingredients in `gym_cooking/utils/core.py`
2. Creating recipe classes in `gym_cooking/recipe_planner/recipe.py`
3. Specifying required ingredients, goal states, and merge actions

The recipes defined in code correspond to those referenced in level files, allowing for environment-specific recipe requirements.

### Customizing a Recipe

To create a custom recipe:

1. Define the ingredients required
2. Create the goal object (final recipe state)
3. Specify any merge actions needed to combine ingredients

For example, a custom recipe might look like:

```
class CustomRecipe(Recipe):
    def __init__(self):
        # Add ingredients
        self.ingredients = [Ingredient1(), Ingredient2()]
        
        # Define goal
        self.goal = FinishedRecipe()
        
        # Add merge actions
        self.merge_actions = [MergeAction(Ingredient1, Ingredient2, FinishedRecipe)]
```

Sources: [docs/design.md:50-65]()

## Recipes in Level Files

Recipes are specified in level files and parsed by the environment. Each level file includes:

1. The level layout
2. The recipe names
3. Agent starting locations

The recipe names in level files correspond to recipe classes in the code, forming the link between environment configuration and recipe planning.

```
# Example level file excerpt showing recipe specification
-------------
-------------
...

SimpleTomato, Salad
...
```

Sources: [docs/design.md:28-48]()

---

# Page: Game Visualization

# Game Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_cooking/misc/game/game.py](gym_cooking/misc/game/game.py)
- [gym_cooking/misc/game/gameimage.py](gym_cooking/misc/game/gameimage.py)
- [gym_cooking/misc/game/gameplay.py](gym_cooking/misc/game/gameplay.py)

</details>



The Game Visualization component in the gym-cooking environment provides the graphical representation of the cooking environment, enabling both human observation and the generation of image-based observations for reinforcement learning agents. This system handles rendering the game world, agents, and objects using Pygame.

For information about using visualization tools to analyze experiment results, see [Visualization Tools](#4.3).

## Core Visualization Architecture

The visualization system is built around three main classes with a clear inheritance structure, each serving a specific purpose in the environment.

```mermaid
classDiagram
    class Game {
        +world
        +sim_agents
        +scale
        +on_init()
        +on_render()
        +on_event()
        +on_cleanup()
        +draw_gridsquare()
        +draw_agent()
        +draw_object()
        +draw()
    }
    
    class GameImage {
        +record
        +game_record_dir
        +get_image_obs()
        +save_image_obs()
    }
    
    class GamePlay {
        +filename
        +save_dir
        +gridsquares
        +gridsquare_types
        +on_execute()
    }
    
    Game <|-- GameImage
    Game <|-- GamePlay
```

Sources: [misc/game/game.py:20-158](), [misc/game/gameimage.py:9-42](), [misc/game/gameplay.py:17-69]()

### Base Game Class

The `Game` class provides the core rendering functionality. It initializes the Pygame environment, handles events, and maintains the rendering loop. This class manages:

- World state representation
- Agent visualization
- Object rendering
- Grid square drawing
- Coordinate transformations between game world and screen space

The `Game` class can operate in two modes:
- Interactive mode (`play=True`) where the screen is visible
- Hidden mode (`play=False`) where rendering occurs on a hidden surface (useful for agent training)

Sources: [misc/game/game.py:20-158]()

### GameImage Class

The `GameImage` class extends the base `Game` class to provide functionality for generating and saving image observations. This is particularly useful for:

- Creating visual observations for reinforcement learning agents
- Recording game states for later analysis
- Generating datasets for training visual models

Sources: [misc/game/gameimage.py:9-42]()

### GamePlay Class

The `GamePlay` class extends the base `Game` class to provide interactive gameplay functionality, allowing human users to control agents in the environment. It manages:

- Keyboard input handling
- Agent switching (controlling different agents using number keys)
- Screenshot capabilities
- Interactive environment exploration

Sources: [misc/game/gameplay.py:17-69]()

## Rendering Pipeline

The rendering system follows a structured approach to draw the environment elements in the correct order and position.

```mermaid
flowchart TD
    A["on_render()"] --> B["Clear screen"]
    B --> C["Draw GridSquares"]
    C --> D["Draw Objects not held by agents"]
    D --> E["Draw Agents and their holdings"]
    E --> F["Update display if interactive"]
    
    C --> G["draw_gridsquare() for each GridSquare"]
    D --> H["draw_object() for each Object"]
    E --> I["draw_agent() for each Agent"]
    I --> J["draw_agent_object() for held items"]
    
    G --> K["Draw specialized elements based on type"]
    G --> L["Counter, Delivery, Cutboard etc."]
    
    subgraph "Drawing Process"
        M["Call draw() with image path"]
        N["Load or retrieve cached image"]
        O["Scale image to appropriate size"]
        P["Blit image to screen at calculated position"]
    end
    
    G --> M
    H --> M
    I --> M
    J --> M
    M --> N --> O --> P
```

Sources: [misc/game/game.py:56-79](), [misc/game/game.py:81-103]()

### Coordinate System and Scaling

The visualization system uses a tile-based coordinate system where each game world tile is rendered at a specific pixel scale. The `Game` class handles various coordinate transformations to properly position elements:

| Method | Purpose | 
|--------|---------|
| `scaled_location()` | Converts world coordinates (x,y) to screen pixel coordinates |
| `holding_location()` | Calculates position for objects held by agents |
| `container_location()` | Calculates position for objects in containers (e.g., items on plates) |
| `holding_container_location()` | Calculates position for contained objects held by agents |

Key scaling parameters:
- `scale`: Base pixel size per tile (default: 80)
- `holding_scale`: Scale factor for held objects (default: 0.5)
- `container_scale`: Scale factor for contained objects (default: 0.7)

Sources: [misc/game/game.py:134-152]()

## Image Observation Generation

The `GameImage` class provides two core methods for generating observations:

### get_image_obs()

This method renders the current game state and returns it as a numpy array representing an RGB image. The implementation:

1. Renders the current state to the Pygame surface
2. Gets pixel data using `pygame.PixelArray`
3. Converts the pixel data to a numpy RGB array
4. Returns the RGB image array

This method is particularly useful for reinforcement learning agents that need visual observations.

### save_image_obs()

This method renders and saves the current game state as a PNG image file. It's used primarily for:

1. Recording gameplay for later analysis
2. Creating visual logs of agent behavior
3. Debugging environment behavior

```mermaid
graph TD
    A["OvercookedEnvironment"] --> B["GameImage"]
    B --> C["get_image_obs()"]
    C --> D["RGB Numpy Array"]
    D --> E["Agent Observation"]
    
    B --> F["save_image_obs(t)"]
    F --> G["PNG Image Files"]
    G --> H["'misc/game/record/{filename}/t=XXX.png'"]
    
    subgraph "Image Generation Process"
        I["Render current state"]
        J["Convert to appropriate format"]
        K["Return or save to disk"]
    end
    
    C --> I --> J --> K
    F --> I --> J --> K
```

Sources: [misc/game/gameimage.py:28-42]()

## Graphics Assets Management

The visualization system manages game assets through a simple caching mechanism to improve performance:

1. Assets are stored in the `misc/game/graphics` directory
2. The `get_image()` function loads and caches images in the `_image_library` dictionary
3. Images are scaled to the appropriate size when drawn
4. Different asset types are available (agents, objects, grid squares)

The drawing process uses object names to locate the corresponding image files:
- Agent images: `agent-{color}.png`
- Object images: `{object.full_name}.png`
- Grid square images: `cutboard.png`, `delivery.png`, etc.

Sources: [misc/game/game.py:7-17](), [misc/game/game.py:100-103]()

## Integration with Environment

The visualization system integrates with the overall OvercookedEnvironment to provide:

1. Visual feedback during environment execution
2. Image observations for reinforcement learning agents
3. Recording capabilities for analyzing agent behavior
4. Interactive gameplay for human testing and demonstration

```mermaid
graph TD
    A["OvercookedEnvironment"] --> B["World State"]
    A --> C["Agent Management"]
    A --> D["GameImage Instance"]
    
    B --> D
    C --> D
    
    D --> E["get_image_obs()"]
    D --> F["save_image_obs()"]
    
    E --> G["Agent Observations"]
    F --> H["Recorded Images"]
    
    I["User Input"] --> J["GamePlay Instance"]
    B --> J
    C --> J
    J --> K["Interactive Control"]
    K --> L["Environment Exploration"]
```

Sources: [misc/game/gameimage.py:9-42](), [misc/game/game.py:20-42]()

## Special Rendering Cases

The visualization system handles several special cases for drawing objects:

1. **Held Objects**: Objects held by agents are drawn at a smaller scale in the agent's tile
2. **Plated Objects**: Objects on plates require special rendering to show both the plate and its contents
3. **Container Objects**: Objects in containers need their contents visualized appropriately

The system uses the `unmerge()` and `merge()` methods to temporarily separate composite objects (like ingredients on plates) for rendering, then reassemble them afterward.

Sources: [misc/game/game.py:106-132]()

## Summary

The Game Visualization component provides a flexible system for rendering the gym-cooking environment. It supports:

1. Core rendering of the environment state
2. Generation of image observations for agents
3. Recording of gameplay for analysis
4. Interactive gameplay for human testing

This system is designed to work seamlessly with the rest of the environment architecture, particularly the World state management system and the Agent management system, forming a critical part of the overall gym-cooking framework.

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/environments.md](docs/environments.md)

</details>



This guide provides comprehensive instructions for using the Gym-Cooking environment to run experiments, configure different agent models, and visualize results. For information about environment design and customization, see [Design and Customization](#3), and for details about specific environments and recipes, see [Environments and Recipes](#4.1).

## Basic Command Structure

The Gym-Cooking environment is controlled through command-line arguments to the main script. All commands should be run from the `gym_cooking/` directory where the `main.py` file is located.

The basic structure for running an experiment is:

```
python main.py --num-agents <number> --level <level_name> --model1 <model_name> --model2 <model_name> ...
```

Where:
- `--num-agents`: Specifies the number of agents (1-4)
- `--level`: Specifies the environment layout and recipe (e.g., `open-divider_salad`)
- `--model1`, `--model2`, etc.: Specify the agent models for each agent

Sources: [README.md:63-82]()

## Agent Models

The environment supports multiple agent models with different coordination strategies:

| Model Flag | Full Name | Description |
|------------|-----------|-------------|
| `bd` | Bayesian Delegation | Agents that infer others' intentions through inverse planning |
| `up` | Uniform Priors | Similar to BD but assumes uniform priors over all possible tasks |
| `dc` | Divide & Conquer | Agents divide tasks by proximity without dynamic reassignment |
| `fb` | Fixed Beliefs | Agents with fixed assumptions about others' responsibilities |
| `greedy` | Greedy | Agents that select tasks purely based on proximity |

### Agent Models Diagram

```mermaid
graph TD
    subgraph "Agent Models"
        BD["bd - Bayesian Delegation"]
        UP["up - Uniform Priors"]
        DC["dc - Divide & Conquer"]
        FB["fb - Fixed Beliefs"]
        GR["greedy - Greedy Agent"]
    end
    
    BD --> TOM["Theory of Mind"]
    BD --> IP["Inverse Planning"]
    UP --> UP_PLAN["Uniform Task Distribution"]
    DC --> DC_PLAN["Static Task Assignment"]
    FB --> FB_PLAN["Pre-assigned Responsibilities"]
    GR --> GR_PLAN["Proximity-based Selection"]
    
    subgraph "Task Execution"
        PLAN["Recipe Planning"]
        NAV["Navigation Planning"]
    end
    
    BD --> PLAN
    UP --> PLAN
    DC --> PLAN
    FB --> PLAN
    GR --> PLAN
    
    PLAN --> NAV
```

Sources: [README.md:71-76]()

## Running Experiments

### Single Experiment

To run a single experiment with specific agents and environment:

```
python main.py --num-agents 2 --level partial-divider_salad --model1 bd --model2 bd
```

This example runs two Bayesian Delegation agents in the partial-divider environment with the salad recipe.

### Ad-hoc Collaboration

You can mix different agent models in the same environment:

```
python main.py --num-agents 3 --level full-divider_tl --model1 up --model2 dc --model3 bd
```

This runs three different agent types (Uniform Priors, Divide & Conquer, and Bayesian Delegation) in the full-divider environment with the tomato-lettuce recipe.

### Experiment Workflow

```mermaid
flowchart TD
    START["Start Experiment"] --> CMD["Command Line\nmain.py with arguments"]
    CMD --> ARGS["Parse Arguments\n--num-agents\n--level\n--model*"]
    ARGS --> ENV["Initialize Environment\nOvercookedEnvironment"]
    ENV --> AGENTS["Create Agent Models\nBased on model flags"]
    AGENTS --> WORLD["Initialize World\nFrom level file"]
    WORLD --> RECIPES["Load Recipes\nFrom level specification"]
    RECIPES --> LOOP["Main Loop\nEnvironment.step()"]
    LOOP --> ACTIONS["Agent Actions"]
    ACTIONS --> UPDATE["Update Environment"]
    UPDATE --> CHECK{"Recipe\nCompleted?"}
    CHECK -->|"No"| LOOP
    CHECK -->|"Yes"| END["End Experiment"]
    
    subgraph "Optional Features"
        RECORD["--record\nSave observations as images"]
        PLAY["--play\nManual control mode"]
    end
    
    CMD --> RECORD
    CMD --> PLAY
```

Sources: [README.md:63-84]()

## Manual Control

For manually controlling agents and exploring the environment, use the `--play` flag:

```
python main.py --num-agents 2 --level open-divider_salad --play
```

In manual mode:
- Control only one agent at a time using arrow keys
- Toggle between agents by pressing `1`, `2`, `3`, or `4` keys (up to the number of agents specified)
- Press Enter to save a screenshot to `misc/game/screenshots`

Sources: [README.md:91-97]()

## Additional Options

### Recording Observations

To save image observations at each timestep, add the `--record` flag:

```
python main.py --num-agents 2 --level partial-divider_salad --model1 bd --model2 bd --record
```

Images will be saved in the `misc/game/record` directory.

### Environment Observations

While the environment uses object-oriented representations internally, image observations are also available in the `info` dictionary returned by the `step` function:

```python
# Example of accessing image observations
obs, reward, done, info = env.step(action)
image_observation = info['image_obs']
```

Sources: [README.md:86-90](), [README.md:84]()

## Available Environments and Recipes

The `--level` argument combines both environment layout and recipe. The format is `[layout]_[recipe]`.

### Layouts

| Layout | Description |
|--------|-------------|
| `open-divider` | Single 7x7 room with no divider |
| `partial-divider` | 7x7 room with partial divider allowing movement |
| `full-divider` | 7x7 room with full divider restricting movement |

### Recipes

| Recipe | Description |
|--------|-------------|
| `tomato` | Simple tomato recipe |
| `tl` | Tomato-lettuce recipe |
| `salad` | Full salad recipe (most complex) |

### Environment-Recipe Mapping

```mermaid
graph LR
    subgraph "Environments"
        OPEN["open-divider"]
        PARTIAL["partial-divider"]
        FULL["full-divider"]
    end
    
    subgraph "Recipes"
        TOMATO["tomato"]
        TL["tl (tomato-lettuce)"]
        SALAD["salad"]
    end
    
    OPEN --- TOMATO
    OPEN --- TL
    OPEN --- SALAD
    
    PARTIAL --- TOMATO
    PARTIAL --- TL
    PARTIAL --- SALAD
    
    FULL --- TOMATO
    FULL --- TL
    FULL --- SALAD
```

Sources: [docs/environments.md:8-55]()

## Reproducing Paper Results

To reproduce the results from the "Too many cooks" paper:

1. Use the provided script for running experiments on multiple seeds:
```
cd gym_cooking
./run_experiments.sh
```

2. For running experiments with 3 agents, modify `run_experiments.sh` with `num_agents=3`.

3. To generate the graphs from the paper results:
```
cd gym_cooking/misc/metrics
python make_graphs.py --legend --time-step
python make_graphs.py --legend --completion
```

Sources: [README.md:100-122]()

## Command-Line Interface to Code Mapping

```mermaid
flowchart TD
    CMD["Command Line Arguments\nmain.py"] --> PARSER["ArgumentParser"]
    PARSER --> NUM_AGENTS["--num-agents"]
    PARSER --> LEVEL["--level"]
    PARSER --> MODELS["--model1, --model2..."]
    PARSER --> PLAY["--play"]
    PARSER --> RECORD["--record"]
    
    NUM_AGENTS --> ENV["OvercookedEnvironment"]
    LEVEL --> LEVEL_LOADER["Level Loader\nloads level layouts and recipes"]
    MODELS --> AGENT_FACTORY["Agent Factory\ncreates appropriate agent models"]
    
    LEVEL_LOADER --> ENV
    AGENT_FACTORY --> ENV
    
    PLAY --> MANUAL["Manual Control Mode"]
    RECORD --> RECORDER["Observation Recorder"]
    
    MANUAL --> ENV
    RECORDER --> ENV
    
    ENV --> GAME["Game/GameImage\nvisualization"]
    ENV --> STEP["env.step()\nmain interaction method"]
```

Sources: [README.md:63-97]()

## Usage Examples

Here are some common usage examples:

### Self-Play with Bayesian Delegation

```
python main.py --num-agents 2 --level open-divider_salad --model1 bd --model2 bd
```

### Mixed Agents on Tomato-Lettuce Recipe

```
python main.py --num-agents 3 --level partial-divider_tl --model1 bd --model2 dc --model3 fb
```

### Manual Exploration

```
python main.py --num-agents 2 --level full-divider_tomato --play
```

### Recording an Experiment

```
python main.py --num-agents 2 --level open-divider_tl --model1 bd --model2 bd --record
```

Sources: [README.md:77-84]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/environments.md](docs/environments.md)

</details>



## Purpose and Scope

This document explains how to configure the gym-cooking environment for experiments and simulations. It covers setting up different level layouts, recipes, and agent models through command-line arguments. For information about running experiments with these configurations, see [Running Experiments](#4.2).

## Configuration Overview

The gym-cooking environment is highly configurable, with options for selecting:
- Number of agents
- Level layouts (open, partial, or full divider)
- Recipes (tomato, tomato-lettuce, salad)
- Agent models and their behaviors

All configuration is done via command-line arguments to the `main.py` script.

```mermaid
flowchart TD
    A["Command-Line Arguments"] --> B["Environment Configuration"]
    
    B --> C["Level Selection"]
    B --> D["Recipe Selection"]
    B --> E["Agent Models"]
    B --> F["Number of Agents"]
    B --> G["Additional Options"]
    
    C --> H["Open Divider"]
    C --> I["Partial Divider"]
    C --> J["Full Divider"]
    
    D --> K["Tomato"]
    D --> L["Tomato-Lettuce"]
    D --> M["Salad"]
    
    E --> N["Bayesian Delegation (bd)"]
    E --> O["Uniform Priors (up)"]
    E --> P["Divide & Conquer (dc)"]
    E --> Q["Fixed Beliefs (fb)"]
    E --> R["Greedy"]
    
    G --> S["Record Mode"]
    G --> T["Play Mode"]
```

**Diagram: Environment Configuration Options**

Sources: [README.md:63-99](), [docs/environments.md:6-55]()

## Basic Command Structure

The basic structure for configuration is:

```
python main.py --num-agents <number> --level <level_name> --model1 <model_name> --model2 <model_name> ...
```

Where:
- `<number>` is the number of agents (1-4)
- `<level_name>` specifies both the layout and recipe
- `<model_name>` specifies the agent model for each agent

Sources: [README.md:65-69]()

## Configuring Levels and Recipes

Levels and recipes are configured together using the `--level` parameter. The format is `<layout>_<recipe>`.

### Level Layouts

The gym-cooking environment supports three main layouts:

| Layout | Description | Parameter |
|--------|-------------|-----------|
| Open Divider | A 7x7 room with no divider, allowing agents to move freely | `open-divider_<recipe>` |
| Partial Divider | A 7x7 room with a divider that agents can navigate around | `partial-divider_<recipe>` |
| Full Divider | A 7x7 room with a long divider confining agents to one half | `full-divider_<recipe>` |

### Recipes

Three recipe types are supported:

| Recipe | Description | Parameter |
|--------|-------------|-----------|
| Tomato | Simple recipe with just tomatoes | `<layout>_tomato` |
| Tomato-Lettuce | Intermediate recipe with tomatoes and lettuce | `<layout>_tl` |
| Salad | Complex recipe with tomatoes, lettuce, and plate | `<layout>_salad` |

```mermaid
graph LR
    A["Level Configuration"]
    
    A --> B["Layout Type"]
    B --> B1["open-divider"]
    B --> B2["partial-divider"]
    B --> B3["full-divider"]
    
    A --> C["Recipe Type"]
    C --> C1["tomato"]
    C --> C2["tl (tomato-lettuce)"]
    C --> C3["salad"]
    
    B1 --> D1["open-divider_tomato"]
    B1 --> D2["open-divider_tl"]
    B1 --> D3["open-divider_salad"]
    
    B2 --> E1["partial-divider_tomato"]
    B2 --> E2["partial-divider_tl"]
    B2 --> E3["partial-divider_salad"]
    
    B3 --> F1["full-divider_tomato"]
    B3 --> F2["full-divider_tl"]
    B3 --> F3["full-divider_salad"]
```

**Diagram: Level and Recipe Configuration Options**

Sources: [docs/environments.md:8-55]()

### Level File Format

Level files are stored in the `cooking/utils/levels` directory as text files. Each level file defines:
- The grid layout of the environment
- The initial positions of agents and objects
- The recipe to be completed

Sources: [README.md:69]()

## Configuring Agent Models

The environment supports different agent models, each with its own decision-making strategy. Models are specified with `--model1`, `--model2`, etc., corresponding to each agent.

| Model | Parameter | Description |
|-------|-----------|-------------|
| Bayesian Delegation | `bd` | Uses theory-of-mind to infer other agents' intentions |
| Uniform Priors | `up` | Uses uniform prior distribution over other agents' intentions |
| Divide & Conquer | `dc` | Divides tasks among agents with minimal overlap |
| Fixed Beliefs | `fb` | Uses fixed beliefs about other agents' intentions |
| Greedy | `greedy` | Selects actions to maximize immediate task completion |

```mermaid
flowchart TD
    A["Agent Model Configuration"] --> B["Models for Each Agent"]
    
    B --> C["Agent 1: --model1 <model>"]
    B --> D["Agent 2: --model2 <model>"]
    B --> E["Agent 3: --model3 <model>"]
    B --> F["Agent 4: --model4 <model>"]
    
    C & D & E & F --> G["Available Models"]
    
    G --> H["bd (Bayesian Delegation)"]
    G --> I["up (Uniform Priors)"]
    G --> J["dc (Divide & Conquer)"]
    G --> K["fb (Fixed Beliefs)"]
    G --> L["greedy (Greedy Agent)"]
    
    H --> M["BayesianDelegator Class"]
    I & J & K & L --> N["Other Delegation Models"]
```

**Diagram: Agent Model Configuration**

Sources: [README.md:71-76]()

## Examples

### Self-Play Configuration

For self-play experiments (all agents using the same model):

```
# Two Bayesian Delegation agents working on a salad in the partial divider level
python main.py --num-agents 2 --level partial-divider_salad --model1 bd --model2 bd
```

Sources: [README.md:78-79]()

### Ad-Hoc Collaboration

For heterogeneous teams (agents using different models):

```
# Three different agent models working on a tomato-lettuce recipe
python main.py --num-agents 3 --level full-divider_tl --model1 up --model2 dc --model3 bd
```

Sources: [README.md:81-82]()

## Additional Configuration Options

### Manual Control Mode

The `--play` flag enables manual control of agents:

```
python main.py --num-agents 2 --level open-divider_salad --play
```

Controls:
- Arrow keys to move the active agent
- Keys 1-4 to switch between agents
- Enter to save a screenshot

Sources: [README.md:91-97]()

### Recording Mode

The `--record` flag saves image observations at each timestep:

```
python main.py --num-agents 2 --level partial-divider_salad --model1 bd --model2 bd --record
```

Images are saved to `misc/game/record/`.

Sources: [README.md:88-89]()

## Environment Configuration in Code

The environment configuration is implemented in the main execution flow:

```mermaid
flowchart TD
    A["main.py parse_arguments()"] --> B["Command-line arguments"]
    B --> C["OvercookedEnvironment"]
    
    C --> D["Level configuration"]
    D --> D1["Level.parse_level_file()"]
    D --> D2["Grid layout"]
    D --> D3["Agent positions"]
    
    C --> E["Recipe configuration"]
    E --> E1["Recipe class instantiation"]
    E --> E2["Subtask generation"]
    
    C --> F["Agent model configuration"]
    F --> F1["Agent model classes"]
    F --> F2["Agent instantiation"]
    
    G["World"] <--> C
    H["GameImage"] <--> C
```

**Diagram: Environment Configuration Flow**

Sources: [README.md:65-82]()

## Batch Configuration

For running multiple experiments with different configurations, you can use the provided script:

```
# Run experiments on 20 seeds with 2 agents
./run_experiments.sh

# For 3 agents, modify run_experiments.sh with num_agents=3
```

Sources: [README.md:101-103]()

---

# Page: Running Experiments

# Running Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive guide on running experiments with the gym-cooking environment. It covers how to execute individual experiments, run batch experiments for research, and analyze results. For information on configuring environments and recipes before running experiments, see [Environment Configuration](#4.1).

## Experiment Command Structure

The basic command structure for running an experiment in gym-cooking follows this pattern:

```bash
python main.py --num-agents <number> --level <level_name> --model1 <model_name> --model2 <model_name> [additional options]
```

### Core Parameters

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `--num-agents` | Number of agents (1-4) | `2`, `3`, `4` |
| `--level` | Level name (without .txt) | `open-divider_salad`, `partial-divider_tl` |
| `--model1`, `--model2`, etc. | Agent models | `bd`, `up`, `dc`, `fb`, `greedy` |

### Additional Options

| Option | Description |
|--------|-------------|
| `--record` | Save observation images at each timestep |
| `--play` | Enable manual control mode |

Sources: [README.md:65-90]()

## Agent Models for Experiments

The gym-cooking environment supports five different agent models that implement different coordination strategies:

```mermaid
graph TD
    A["Main Experiment"]
    A --> B["Agent Models"]
    
    B --> C["bd (Bayesian Delegation)"]
    B --> D["up (Uniform Priors)"]
    B --> E["dc (Divide & Conquer)"]
    B --> F["fb (Fixed Beliefs)"]
    B --> G["greedy (Greedy)"]
    
    C --> H["Theory of Mind capabilities"]
    D --> I["Simpler belief updating"]
    E --> J["Task division strategy"]
    F --> K["Fixed task assignments"]
    G --> L["Selfish optimization"]
    
    style A stroke-width:2px
    style B stroke-width:2px
```

Diagram: Available Agent Models in gym-cooking

Sources: [README.md:71-76]()

## Experiment Types

### Self-Play Experiments

Self-play experiments use the same model for all agents. These are useful for evaluating how well a specific coordination strategy performs when all agents follow the same approach.

Example command for running a self-play experiment with 2 agents using Bayesian Delegation:

```bash
python main.py --num-agents 2 --level partial-divider_salad --model1 bd --model2 bd
```

### Ad-Hoc Collaboration Experiments

Ad-hoc collaboration experiments use different models for different agents. These experiments test how well agents with different coordination strategies can collaborate.

Example command for running an ad-hoc experiment with 3 agents using different models:

```bash
python main.py --num-agents 3 --level full-divider_tl --model1 up --model2 dc --model3 bd
```

Sources: [README.md:78-82]()

## Experiment Workflow

```mermaid
flowchart TD
    A["main.py"]
    A -->|"Parse arguments"| B["OvercookedEnvironment setup"]
    B -->|"Initialize"| C["Agent initialization"]
    B -->|"Initialize"| D["Level loading"]
    
    C --> E["model1 (Agent 1)"]
    C --> F["model2 (Agent 2)"]
    C --> G["model3 (Agent 3)"]
    C --> H["model4 (Agent 4)"]
    
    D --> I["Environment State"]
    
    E & F & G & H --> J["Agent-Environment Interaction"]
    I --> J
    
    J -->|"Execute steps"| K["Experiment Execution"]
    K -->|"state transitions"| I
    
    K -->|"--record flag"| L["Save observations\nin misc/game/record/"]
    K -->|"completion"| M["Experiment Results"]
```

Diagram: Experiment Execution Workflow

Sources: [README.md:65-88]()

## Batch Experiments

For reproducing paper results or running experiments across multiple seeds, the repository provides a bash script that automates the process.

### Running Full Experimental Suite

To run the complete set of experiments used in the paper:

```bash
# From the gym_cooking directory
bash run_experiments.sh
```

By default, this script runs experiments with 2 agents. To modify for 3 agents, edit the `run_experiments.sh` file and change `num_agents=2` to `num_agents=3`.

Sources: [README.md:100-103]()

## Manual Control Mode

To explore the environment or debug issues, you can manually control agents using the `--play` flag:

```bash
python main.py --num-agents 2 --level open-divider_salad --play
```

### Manual Controls

| Key | Action |
|-----|--------|
| Arrow keys | Move active agent |
| 1, 2, 3, 4 | Switch active agent |
| Enter | Save screenshot to misc/game/screenshots |

Note that model specifications are not needed in play mode, but level and number of agents are still required.

Sources: [README.md:92-98]()

## Recording and Analyzing Experiments

### Capturing Observations

To save observations at each timestep:

```bash
python main.py --num-agents 2 --level partial-divider_salad --model1 bd --model2 bd --record
```

This saves image observations to the `misc/game/record` directory.

### Programmatic Access to Observations

When using the environment programmatically, you can access image observations from the `info` dictionary returned by the `step` method:

```python
observation, reward, done, info = env.step(action)
image_observation = info['image_obs']
```

Sources: [README.md:84-90]()

## Visualizing Experiment Results

After running experiments, you can generate visualizations to analyze performance:

```mermaid
flowchart TD
    A["Run Experiments"]
    A -->|"Generate data"| B["Experiment Results"]
    
    B --> C["misc/metrics directory"]
    
    C -->|"make_graphs.py --legend --time-step"| D["Timestep Graphs"]
    C -->|"make_graphs.py --legend --completion"| E["Completion Graphs"]
    
    D --> F["Self-play Performance"]
    E --> G["Ad-hoc Collaboration Performance"]
    
    F & G --> H["Results Analysis"]
```

Diagram: Visualization Pipeline

### Step-by-Step Visualization Process

1. Navigate to the metrics directory:
   ```bash
   cd gym_cooking/misc/metrics
   ```

2. Generate timestep graphs:
   ```bash
   python make_graphs.py --legend --time-step
   ```

3. Generate completion graphs:
   ```bash
   python make_graphs.py --legend --completion
   ```

These commands will produce graphs similar to those in the paper, showing performance metrics for both homogeneous (self-play) and heterogeneous (ad-hoc) agent teams.

Sources: [README.md:105-122]()

## Experiment Output Structure

When running experiments, especially with the `--record` flag, the system generates several outputs:

| Output | Location | Description |
|--------|----------|-------------|
| Image observations | `misc/game/record/` | Timestep-by-timestep images of the environment |
| Screenshots | `misc/game/screenshots/` | Manually captured screenshots (in play mode) |
| Metrics data | `misc/metrics/` | Raw data for performance analysis |
| Generated graphs | `misc/metrics/` | Visualization outputs |

Sources: [README.md:84-90](), [README.md:105-122]()

---

# Page: Visualization Tools

# Visualization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/graphs.png](images/graphs.png)
- [images/heatmaps.png](images/heatmaps.png)

</details>



This page explains how to use the visualization tools available in the gym-cooking environment to analyze experiments and understand agent behavior. The visualization tools provide both real-time environment rendering and experiment result analysis capabilities. For information about the graphical assets used in visualizations, see [Graphics Assets](#5).

## 1. Environment Visualization System

The gym-cooking environment includes a comprehensive visualization system that renders the cooking environment, agents, and objects using pygame. This system provides both real-time visualization for human observers and generates observation images that can be used by agents or for analysis.

```mermaid
graph TD
    subgraph "Visualization Core Classes"
        game["Game"] -- "manages" --> pygame["pygame surface"]
        gameImage["GameImage"] -- "uses" --> game
        env["OvercookedEnvironment"] -- "initializes" --> gameImage
    end
    
    subgraph "Visualization Methods"
        gameImage -- "provides" --> getImageObs["get_image_obs()"]
        gameImage -- "provides" --> saveImageObs["save_image_obs()"]
        game -- "implements" --> drawGrid["draw_gridsquare()"]
        game -- "implements" --> drawAgent["draw_agent()"]
        game -- "implements" --> drawObj["draw_object()"]
    end
    
    subgraph "Visualization Output"
        getImageObs -- "returns" --> obsArray["numpy array observation"]
        saveImageObs -- "saves" --> imagePath["image files to disk"]
        env -- "returns observation in" --> infoDict["info['image_obs']"]
    end
```

**Diagram: Environment Visualization System Components**

Sources: [README.md:83-85]()

## 2. Real-time Visualization

The environment provides real-time visualization through pygame, allowing you to observe agent behavior during execution or manually control agents.

### 2.1 Observing Agent Execution

When running an experiment, the environment is automatically visualized in a pygame window. You can watch as agents execute their tasks, helping you understand their behavior and coordination strategies.

```
python main.py --num-agents 2 --level partial-divider_salad --model1 bd --model2 bd
```

### 2.2 Manual Control Mode

The environment can be run in manual control mode to explore agent behavior directly:

```
python main.py --num-agents 2 --level open-divider_salad --play
```

In manual control mode:
- Control the active agent with arrow keys
- Switch between agents by pressing number keys (`1`, `2`, `3`, or `4`)
- Take a screenshot by pressing `Enter`

Screenshots are saved to `misc/game/screenshots` with timestamped filenames.

Sources: [README.md:91-98]()

## 3. Capturing and Recording Observations

The environment provides several ways to capture and record visual observations for later analysis.

### 3.1 Recording During Execution

To automatically save a sequence of observations during experiment execution, use the `--record` flag:

```
python main.py --num-agents 2 --level partial-divider_salad --model1 bd --model2 bd --record
```

This saves observations as image files in `misc/game/record/` for later review.

### 3.2 Programmatic Access to Observations

Observation images can be accessed programmatically during environment execution:

```python
obs, reward, done, info = env.step(actions)
image_observation = info['image_obs']  # numpy array containing the image
```

The observation is returned as a numpy array that can be used for visualization or agent input.

```mermaid
sequenceDiagram
    participant Main as "Main Script"
    participant Env as "OvercookedEnvironment"
    participant GameImg as "GameImage"
    participant Game as "Game"
    
    Main->>Env: step(actions)
    Env->>Env: update environment state
    Env->>GameImg: get_image_obs()
    GameImg->>Game: render current state
    Game-->>GameImg: pygame surface
    GameImg-->>Env: numpy array image
    Env-->>Main: obs, reward, done, info with info['image_obs']
    
    Note over Main,Game: Recording flow with --record flag
    Main->>Env: step(actions) with record=True
    Env->>GameImg: save_image_obs()
    GameImg->>Game: render current state
    Game-->>GameImg: pygame surface
    GameImg->>GameImg: save image to misc/game/record/
```

**Diagram: Image Observation Flow**

Sources: [README.md:84-90]()

## 4. Experiment Analysis Visualizations

The gym-cooking environment includes tools for analyzing and visualizing experiment results. These tools generate graphs and heatmaps to help understand agent performance.

### 4.1 Generating Performance Graphs

To generate performance graphs for homogeneous teams (self-play experiments):

```
cd gym_cooking/misc/metrics
python make_graphs.py --legend --time-step
python make_graphs.py --legend --completion
```

These commands generate graphs showing:
- Average number of timesteps to complete a task
- Task completion percentage

### 4.2 Generating Coordination Heatmaps

For heterogeneous teams (ad-hoc experiments), heatmaps can be generated to visualize coordination performance between different agent types:

```
cd gym_cooking/misc/metrics
# Command to generate heatmaps (check make_graphs.py for options)
```

### 4.3 Visualization Data Pipeline

```mermaid
flowchart TD
    subgraph "Data Collection"
        exp["Run Experiments\n(run_experiments.sh)"] --> results["Results Files\n(completion/timesteps)"]
    end
    
    subgraph "Data Processing"
        results --> metrics["Metrics Processing\nmake_graphs.py"]
    end
    
    subgraph "Visualization Output"
        metrics --> timePlots["Timestep Graphs\n(--time-step)"]
        metrics --> compPlots["Completion Graphs\n(--completion)"]
        metrics --> heatmaps["Coordination Heatmaps"]
    end
```

**Diagram: Experiment Analysis Pipeline**

Sources: [README.md:105-122]()

## 5. Visualization System Architecture

The visualization system consists of several key components that work together to render the environment and generate observations.

```mermaid
classDiagram
    class Game {
        +pygame.Surface screen
        +int tile_size
        +dict object_images
        +initialize_object_graphics()
        +draw_gridsquare()
        +draw_agent()
        +draw_object()
    }
    
    class GameImage {
        +Game game
        +get_image_obs()
        +save_image_obs(path)
    }
    
    class OvercookedEnvironment {
        +GameImage game_image
        +initialize_game_display()
        +render()
        +step(actions)
    }
    
    class main {
        +parse_arguments()
        +setup_environment()
        +run_experiment()
    }
    
    OvercookedEnvironment -- GameImage : creates and uses
    GameImage -- Game : creates and uses
    main -- OvercookedEnvironment : initializes
```

**Diagram: Visualization Class Architecture**

The key visualization classes and their roles:

| Class | Role |
|-------|------|
| `Game` | Core rendering class that manages pygame surfaces and drawing functions |
| `GameImage` | Provides methods to capture and save game state as images |
| `OvercookedEnvironment` | Creates and uses GameImage to render the environment and provide observations |

Sources: [README.md:83-98]()

## 6. Common Usage Patterns

Here are some common patterns for using the visualization tools:

### 6.1 For Research and Development

1. Use manual mode (`--play`) to explore the environment and understand the task dynamics
2. Run experiments with visualization to observe agent behavior
3. Use `--record` to capture important sequences for later analysis
4. Generate performance graphs to compare different agent models

### 6.2 For Reinforcement Learning

1. Access observations via `info['image_obs']` in the environment step function
2. Use these observations as input to learning algorithms
3. Record observations to create training datasets
4. Generate performance graphs to track learning progress

Sources: [README.md:84-122]()

---

# Page: Graphics Assets

# Graphics Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedOnion-ChoppedTomato.png](gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedOnion-ChoppedTomato.png)
- [gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedOnion.png](gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedOnion.png)
- [gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedTomato.png](gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedTomato.png)
- [gym_cooking/misc/game/graphics/ChoppedLettuce.png](gym_cooking/misc/game/graphics/ChoppedLettuce.png)
- [gym_cooking/misc/game/graphics/ChoppedOnion-ChoppedTomato.png](gym_cooking/misc/game/graphics/ChoppedOnion-ChoppedTomato.png)
- [gym_cooking/misc/game/graphics/ChoppedOnion.png](gym_cooking/misc/game/graphics/ChoppedOnion.png)
- [gym_cooking/misc/game/graphics/ChoppedTomato.png](gym_cooking/misc/game/graphics/ChoppedTomato.png)

</details>



This page provides an overview of the graphical assets used in the Gym-Cooking environment. The graphics assets are essential for visualizing the environment, agents, and food items in various preparation states. For information about the overall visualization system, see [Game Visualization](#3.4).

## Overview

The Gym-Cooking environment uses a set of PNG images to represent different elements of the game, including:

- Food ingredients in various states (raw, chopped, combined)
- Cooking equipment (pots, pans, cutting boards)
- Agents
- Environmental elements (counters, delivery stations)

These assets are loaded and rendered by the Game visualization system using pygame.

## Asset Organization

The graphical assets are organized in a flat directory structure within the codebase:

```mermaid
graph TD
    A["gym_cooking/misc/game/graphics/"] --> B["Ingredient Images (.png)"]
    A --> C["Combined Ingredient Images (.png)"]
    A --> D["Chopped Ingredient Images (.png)"]
    A --> E["Equipment Images (.png)"]
    A --> F["Environment Images (.png)"]
    A --> G["Agent Images (.png)"]
```

Sources: gym_cooking/misc/game/graphics/ChoppedLettuce.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedOnion.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedTomato.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedOnion-ChoppedTomato.png, gym_cooking/misc/game/graphics/ChoppedOnion-ChoppedTomato.png

### Naming Conventions

Graphics files follow specific naming conventions to facilitate automatic loading and association with game objects:

1. **Single Ingredients**: Named after the ingredient (e.g., `Lettuce.png`, `Tomato.png`)
2. **Chopped Ingredients**: Prefixed with "Chopped" (e.g., `ChoppedLettuce.png`)
3. **Combined Ingredients**: Multiple ingredient names joined with hyphens (e.g., `ChoppedLettuce-ChoppedTomato.png`)

This naming convention directly maps to the object states in the game, allowing the visualization system to select the appropriate image based on the current state of objects.

## Asset Integration with Game System

The following diagram illustrates how graphics assets are integrated into the game visualization system:

```mermaid
flowchart TD
    subgraph "Game Visualization System"
        G["Game Class"] --> GI["GameImage Class"]
        GI --> DO["draw_object()"]
        GI --> DA["draw_agent()"]
        GI --> DG["draw_gridsquare()"]
    end

    subgraph "Graphics Assets"
        GA["Asset Files (.png)"]
    end

    subgraph "World Objects"
        WO["Objects"]
        AG["Agents"]
        GS["GridSquares"]
    end

    GA --> DO
    GA --> DA
    GA --> DG
    
    WO --> DO
    AG --> DA
    GS --> DG
    
    DO --> R["Rendered Game State"]
    DA --> R
    DG --> R
```

Sources: gym_cooking/misc/game/graphics/ChoppedLettuce.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedOnion.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedTomato.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedOnion-ChoppedTomato.png, gym_cooking/misc/game/graphics/ChoppedOnion-ChoppedTomato.png

## Asset Types and States

The graphics assets represent objects in various states, particularly for food items that can undergo transformations during gameplay:

```mermaid
graph TD
    subgraph "Raw Ingredients"
        R1["Lettuce"]
        R2["Tomato"]
        R3["Onion"]
    end

    subgraph "Chopped Ingredients"
        C1["ChoppedLettuce"]
        C2["ChoppedTomato"]
        C3["ChoppedOnion"]
    end

    subgraph "Combined Ingredients"
        CO1["ChoppedLettuce-ChoppedOnion"]
        CO2["ChoppedLettuce-ChoppedTomato"]
        CO3["ChoppedOnion-ChoppedTomato"]
        CO4["ChoppedLettuce-ChoppedOnion-ChoppedTomato"]
    end

    R1 --> |"Chop Action"| C1
    R2 --> |"Chop Action"| C2
    R3 --> |"Chop Action"| C3
    
    C1 --> |"Combine Action"| CO1
    C1 --> |"Combine Action"| CO2
    C1 --> |"Combine Action"| CO4
    C2 --> |"Combine Action"| CO2
    C2 --> |"Combine Action"| CO3
    C2 --> |"Combine Action"| CO4
    C3 --> |"Combine Action"| CO1
    C3 --> |"Combine Action"| CO3
    C3 --> |"Combine Action"| CO4
```

Sources: gym_cooking/misc/game/graphics/ChoppedLettuce.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedOnion.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedTomato.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedOnion-ChoppedTomato.png, gym_cooking/misc/game/graphics/ChoppedOnion-ChoppedTomato.png

## Asset Loading Process

When the game initializes, it loads the necessary graphic assets into memory. The asset loading process follows this general flow:

```mermaid
sequenceDiagram
    participant E as "Environment"
    participant G as "Game"
    participant GI as "GameImage"
    participant FS as "File System"
    
    E->>G: Initialize game visualization
    G->>GI: Create GameImage instance
    GI->>FS: Load graphic assets
    FS-->>GI: Return loaded image assets
    GI->>GI: Store assets in memory
    GI-->>G: Ready for rendering
    G-->>E: Visualization initialized
    
    Note over GI,FS: Assets loaded based on object types<br>and potential states in the environment
```

Sources: gym_cooking/misc/game/graphics/ChoppedLettuce.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedOnion.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedTomato.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedOnion-ChoppedTomato.png, gym_cooking/misc/game/graphics/ChoppedOnion-ChoppedTomato.png

## Asset Selection Logic

The game needs to determine which graphic asset to use based on the current state of objects. This table summarizes the mapping between object states and corresponding graphic assets:

| Object Type | Object State | Graphic Asset |
|-------------|--------------|---------------|
| Lettuce     | Raw          | Lettuce.png   |
| Lettuce     | Chopped      | ChoppedLettuce.png |
| Tomato      | Raw          | Tomato.png    |
| Tomato      | Chopped      | ChoppedTomato.png |
| Onion       | Raw          | Onion.png     |
| Onion       | Chopped      | ChoppedOnion.png |
| Salad       | Lettuce+Onion| ChoppedLettuce-ChoppedOnion.png |
| Salad       | Lettuce+Tomato| ChoppedLettuce-ChoppedTomato.png |
| Salad       | Onion+Tomato | ChoppedOnion-ChoppedTomato.png |
| Salad       | Lettuce+Onion+Tomato| ChoppedLettuce-ChoppedOnion-ChoppedTomato.png |

Sources: gym_cooking/misc/game/graphics/ChoppedLettuce.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedOnion.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedTomato.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedOnion-ChoppedTomato.png, gym_cooking/misc/game/graphics/ChoppedOnion-ChoppedTomato.png

## Asset Resolution and Size

All graphic assets in the gym-cooking environment are designed with the following specifications:

- Format: PNG (with transparency)
- Size: 52x52 pixels (standard size for grid cells)
- Resolution: Fixed resolution for consistent display

This standardization ensures that all game elements render consistently within the grid-based environment.

## Adding New Graphics Assets

To add new graphics assets to the environment:

1. Create a PNG image following the size specifications (52x52 pixels)
2. Follow the naming conventions based on the object type and state
3. Place the file in the `gym_cooking/misc/game/graphics/` directory
4. Update the object mapping in the game code if necessary

For new food ingredient combinations, simply follow the hyphenated naming pattern to ensure the visualization system can automatically associate the correct graphic with the object state.

## Visualization Process

The following diagram shows the complete process from object state to rendered image:

```mermaid
flowchart TD
    subgraph "Game State"
        OBJ["Object (e.g., Lettuce)"]
        STATE["State (e.g., Chopped)"]
    end
    
    subgraph "Game Visualization"
        GAME["Game Class"]
        DRAW["draw_object() Method"]
        SELECT["Asset Selection Logic"]
    end
    
    subgraph "Graphics Assets"
        FILES["Asset Files (.png)"]
    end
    
    subgraph "Display"
        RENDER["Rendered Image"]
        SCREEN["Game Screen"]
    end
    
    OBJ --> GAME
    STATE --> GAME
    GAME --> DRAW
    DRAW --> SELECT
    SELECT --> FILES
    FILES --> RENDER
    RENDER --> SCREEN
```

Sources: gym_cooking/misc/game/graphics/ChoppedLettuce.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedOnion.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedTomato.png, gym_cooking/misc/game/graphics/ChoppedLettuce-ChoppedOnion-ChoppedTomato.png, gym_cooking/misc/game/graphics/ChoppedOnion-ChoppedTomato.png

## Limitations and Considerations

The current graphics system has a few limitations to be aware of:

1. **Fixed Asset Set**: The available graphics are limited to the predefined set of assets included in the repository
2. **Static Images**: All assets are static images without animation
3. **Fixed Size**: All assets must conform to the 52x52 pixel size requirement
4. **Transparency Requirements**: Any new assets should use transparency (alpha channel) for proper rendering

These limitations should be considered when extending the environment with new objects or visual elements.

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_cooking/delegation_planner/bayesian_delegator.py](gym_cooking/delegation_planner/bayesian_delegator.py)
- [gym_cooking/envs/overcooked_environment.py](gym_cooking/envs/overcooked_environment.py)
- [gym_cooking/misc/game/gameimage.py](gym_cooking/misc/game/gameimage.py)

</details>



This document provides a technical reference for the main APIs and interfaces of the gym-cooking environment. It covers the core classes and methods that users need to interact with when using the environment for multi-agent reinforcement learning experiments. For information about running experiments and configuring the environment, see [Usage Guide](#4).

## Environment API

The environment follows the OpenAI Gym interface, with the main class being `OvercookedEnvironment` which implements the standard gym.Env methods.

### OvercookedEnvironment

The primary environment class that manages the world, agents, and recipes.

```python
class OvercookedEnvironment(gym.Env):
    def __init__(self, arglist)
    def reset()
    def step(action_dict)
    def close()
```

#### Initialization

```python
env = OvercookedEnvironment(arglist)
```

The `arglist` parameter is an object containing configuration parameters:
- `level`: Level name to load
- `num_agents`: Number of agents in the environment
- `seed`: Random seed
- `model1`, `model2`, etc.: Agent models to use
- `record`: Whether to record environment states as images
- `with_image_obs`: Whether to return image observations
- `max_num_timesteps`: Maximum episode length
- `max_num_subtasks`: Maximum number of subtasks per recipe

#### Core Methods

**reset()**: Initializes or resets the environment state.
```python
observation = env.reset()
```
Returns a copy of the environment as the initial observation.

**step(action_dict)**: Executes one time step of the environment.
```python
observation, reward, done, info = env.step(action_dict)
```
Parameters:
- `action_dict`: Dictionary mapping agent names to actions

Returns:
- `observation`: Current environment state
- `reward`: Reward (1 if successful, 0 otherwise)
- `done`: Whether the episode has ended
- `info`: Additional information including:
  - `t`: Current timestep
  - `obs`: Copy of environment state
  - `image_obs`: Visual observation (if enabled)
  - `done`: Whether episode is complete
  - `termination_info`: Reason for termination

Sources: [gym_cooking/envs/overcooked_environment.py:34-217]()

### Environment State Management

The environment maintains several key state components:

- `world`: World object containing grid layout and objects
- `sim_agents`: List of SimAgent objects representing agents
- `recipes`: List of recipe objects to be completed
- `all_subtasks`: List of all subtasks derived from recipes
- `collisions`: List of collision events that occurred

#### World Representation

The world is represented as a grid of objects, including:
- Floor tiles
- Counters
- Cutting boards
- Delivery zones
- Ingredients (Tomato, Lettuce, Onion, Plate)

Sources: [gym_cooking/envs/overcooked_environment.py:142-165]()

## Delegation API

The delegation system is responsible for assigning subtasks to agents. The primary class is `BayesianDelegator` which uses Bayesian inference to model other agents' intentions.

### BayesianDelegator

```python
class BayesianDelegator(Delegator):
    def __init__(self, agent_name, all_agent_names, model_type, planner, none_action_prob)
    def select_subtask(agent_name)
    def bayes_update(obs_tm1, actions_tm1, beta)
    def set_priors(obs, incomplete_subtasks, priors_type)
```

#### Initialization

```python
delegator = BayesianDelegator(agent_name, all_agent_names, model_type, planner, none_action_prob)
```

Parameters:
- `agent_name`: Name of the agent using this delegator
- `all_agent_names`: List of all agent names in the environment
- `model_type`: Type of model to use:
  - `"bd"`: Bayesian Delegation
  - `"fb"`: Fixed Beliefs
  - `"up"`: Uniform Priors
  - `"dc"`: Divide & Conquer
  - `"greedy"`: Greedy
- `planner`: Navigation planner object
- `none_action_prob`: Probability of taking (0,0) action when doing nothing

#### Key Methods

**select_subtask(agent_name)**: Returns the subtask and assigned agents for a given agent with the highest probability.

**bayes_update(obs_tm1, actions_tm1, beta)**: Updates beliefs based on observed actions and previous state.

**set_priors(obs, incomplete_subtasks, priors_type)**: Sets prior probabilities over subtask allocations.

Sources: [gym_cooking/delegation_planner/bayesian_delegator.py:17-468]()

## Visualization API

The visualization system renders the environment state and provides image observations.

### GameImage

Extends the Game class to provide image-based observations of the environment.

```python
class GameImage(Game):
    def __init__(self, filename, world, sim_agents, record=False)
    def get_image_obs()
    def save_image_obs(t)
```

#### Initialization

```python
game = GameImage(filename, world, sim_agents, record)
```

Parameters:
- `filename`: Base filename for saved images
- `world`: World object to render
- `sim_agents`: List of SimAgent objects
- `record`: Whether to save images to disk

#### Key Methods

**get_image_obs()**: Returns the current state as an RGB image array.

**save_image_obs(t)**: Saves the current state as an image with timestep `t` in the filename.

Sources: [gym_cooking/misc/game/gameimage.py:9-42]()

## Core API Diagrams

### Environment Interface Diagram

```mermaid
classDiagram
    class "gym.Env" {
        +reset()
        +step(action)
        +close()
    }
    
    class "OvercookedEnvironment" {
        -world: World
        -sim_agents: List[SimAgent]
        -recipes: List[Recipe]
        -all_subtasks: List[Subtask]
        -collisions: List[CollisionRepr]
        -t: int
        +__init__(arglist)
        +reset()
        +step(action_dict)
        +close()
        +load_level(level, num_agents)
        +done()
        +reward()
        +check_collisions()
        +execute_navigation()
    }
    
    class "World" {
        -objects: Dict
        -distances: Dict
        -width: int
        -height: int
        +get_object_at(location, desired_obj, find_held_objects)
        +insert(obj)
        +make_reachability_graph()
    }
    
    class "SimAgent" {
        -name: string
        -location: Tuple
        -action: Tuple
        -holding: Object
        +get_repr()
    }
    
    "gym.Env" <|-- "OvercookedEnvironment"
    "OvercookedEnvironment" *-- "World"
    "OvercookedEnvironment" *-- "SimAgent"
```

Sources: [gym_cooking/envs/overcooked_environment.py:34-48](), [gym_cooking/envs/overcooked_environment.py:144-146]()

### Delegation and Planning System

```mermaid
classDiagram
    class "Delegator" {
        <<interface>>
        +select_subtask(agent_name)
    }
    
    class "BayesianDelegator" {
        -agent_name: string
        -all_agent_names: List[string]
        -model_type: string
        -priors: string
        -planner: NavigationPlanner
        -probs: SubtaskAllocDistribution
        +__init__(agent_name, all_agent_names, model_type, planner, none_action_prob)
        +select_subtask(agent_name)
        +bayes_update(obs_tm1, actions_tm1, beta)
        +set_priors(obs, incomplete_subtasks, priors_type)
        +get_subtask_alloc_probs()
        +subtask_alloc_is_doable(env, subtask, subtask_agent_names)
    }
    
    class "SubtaskAllocDistribution" {
        -subtask_allocs: List[List[SubtaskAllocation]]
        -probs: Dict
        +update(subtask_alloc, factor)
        +normalize()
        +get_max()
        +enumerate_subtask_allocs()
    }
    
    class "SubtaskAllocation" {
        +subtask: Subtask
        +subtask_agent_names: Tuple[string]
    }
    
    class "NavigationPlanner" {
        +get_next_action(env, subtask, subtask_agent_names, other_agent_planners)
        +Q(state, action, value_f)
    }
    
    "Delegator" <|-- "BayesianDelegator"
    "BayesianDelegator" --> "SubtaskAllocDistribution"
    "SubtaskAllocDistribution" --> "SubtaskAllocation"
    "BayesianDelegator" --> "NavigationPlanner"
```

Sources: [gym_cooking/delegation_planner/bayesian_delegator.py:17-22](), [gym_cooking/delegation_planner/bayesian_delegator.py:402-414]()

### Visualization System

```mermaid
flowchart TB
    subgraph "GameImage Class"
        A["GameImage.__init__(filename, world, sim_agents, record)"]
        B["GameImage.get_image_obs()"]
        C["GameImage.save_image_obs(t)"]
        D["Game.on_render()"]
    end
    
    subgraph "Environment Integration"
        E["OvercookedEnvironment.reset()"]
        F["OvercookedEnvironment.step(action_dict)"]
    end
    
    subgraph "Rendering Process"
        G["pygame.PixelArray()"]
        H["Convert to RGB array"]
        I["pygame.image.save()"]
    end
    
    E -->|"creates if record=True"| A
    F -->|"calls if record=True"| C
    B -->|"renders current state"| D
    C -->|"renders current state"| D
    D -->|"draws to screen"| G
    B --> G
    G --> H
    C --> I
```

Sources: [gym_cooking/misc/game/gameimage.py:9-42](), [gym_cooking/envs/overcooked_environment.py:168-176](), [gym_cooking/envs/overcooked_environment.py:204-210]()

## Environment Configuration

The environment can be configured through the `arglist` object passed to the `OvercookedEnvironment` constructor. The following are the main configuration parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `level` | string | Name of the level file to load |
| `num_agents` | int | Number of agents in the environment |
| `seed` | int | Random seed for reproducibility |
| `model1` | string | Model type for agent 1 |
| `model2` | string | Model type for agent 2 |
| `model3` | string | Model type for agent 3 |
| `model4` | string | Model type for agent 4 |
| `record` | bool | Whether to record environment states as images |
| `with_image_obs` | bool | Whether to return image observations |
| `max_num_timesteps` | int | Maximum episode length |
| `max_num_subtasks` | int | Maximum number of subtasks per recipe |

Sources: [gym_cooking/envs/overcooked_environment.py:37-40](), [gym_cooking/envs/overcooked_environment.py:77-89]()

## Action and Observation Spaces

### Action Space

The action space consists of directional movements and interactions:

| Action | Description |
|--------|-------------|
| `(0, 0)` | No movement |
| `(1, 0)` | Move right |
| `(-1, 0)` | Move left |
| `(0, 1)` | Move down |
| `(0, -1)` | Move up |

Actions are provided to the environment in a dictionary mapping agent names to actions.

### Observation Space

The environment provides two types of observations:

1. **State-based**: A copy of the environment object with the current state
2. **Image-based**: An RGB array representing the visual state (if enabled)

The state-based observation includes:
- World state (grid layout, object positions)
- Agent states (positions, held objects)
- Recipe states (subtasks, completion status)

Sources: [gym_cooking/envs/overcooked_environment.py:195-216]()