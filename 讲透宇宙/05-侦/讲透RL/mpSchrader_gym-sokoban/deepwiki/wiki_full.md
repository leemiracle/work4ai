# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/rooms/Sokoban-Fixed-Targets-Example.png](docs/rooms/Sokoban-Fixed-Targets-Example.png)
- [docs/variations/README.md](docs/variations/README.md)
- [examples/Human_Playing_Commandline.py](examples/Human_Playing_Commandline.py)
- [gym_sokoban/envs/sokoban_env.py](gym_sokoban/envs/sokoban_env.py)

</details>



Gym-Sokoban is a reinforcement learning environment implementing the classic Sokoban puzzle game using the OpenAI Gym framework. It provides a challenging environment for testing and developing reinforcement learning algorithms, featuring procedurally generated puzzles that prevent overfitting to predefined room layouts.

For installation instructions, see [Installation & Setup](#1.1). For more detailed explanations of Sokoban game mechanics, see [Key Concepts](#1.2).

## Introduction to Sokoban

Sokoban ("warehouse keeper" in Japanese) is a transportation puzzle where the player must push boxes onto designated target locations. The key challenge in Sokoban is that boxes can only be pushed (not pulled), and only one box can be pushed at a time. This creates the possibility of irreversible states, making Sokoban particularly challenging for reinforcement learning algorithms, which typically struggle with long-term planning and avoiding irreversible errors.

The gym-sokoban environment implements this game according to rules established in DeepMind's paper "Imagination Augmented Agents for Deep Reinforcement Learning", with procedurally generated rooms to enable algorithm generalization.

Sources: [README.md:1-7]()

## System Architecture

Gym-Sokoban follows the standard OpenAI Gym interface pattern, with several components working together to create the environment.

### Core Components

```mermaid
graph TD
    subgraph "OpenAI Gym Integration"
        GymAPI["OpenAI Gym API"]
        EnvRegistry["Environment Registry"]
    end
    
    subgraph "Core Components"
        SokobanEnv["SokobanEnv (base class)"]
        RoomGen["Room Generation Utilities"]
        Renderer["Rendering System"]
        GameLogic["Game Logic"]
    end
    
    subgraph "Environment Variations"
        FixedTargets["FixedTargetsSokobanEnv"]
        TwoPlayer["TwoPlayerSokobanEnv"]
        PushAndPull["PushAndPullSokobanEnv"]
        Boxoban["BoxobanEnv"]
    end
    
    GymAPI --> SokobanEnv
    EnvRegistry --> SokobanEnv
    SokobanEnv --> RoomGen
    SokobanEnv --> Renderer
    SokobanEnv --> GameLogic
    SokobanEnv --> FixedTargets
    SokobanEnv --> TwoPlayer
    SokobanEnv --> PushAndPull
    SokobanEnv --> Boxoban
```

The architecture consists of:

1. **SokobanEnv**: The base class that implements the core game logic and interfaces with the OpenAI Gym API
2. **Room Generation Utilities**: Responsible for creating valid, solvable Sokoban puzzles
3. **Rendering System**: Converts the internal game state to various visual representations
4. **Game Logic**: Handles game mechanics such as movement, pushing, rewards, and win conditions
5. **Environment Variations**: Different versions of the Sokoban environment with modified rules or features

Sources: [gym_sokoban/envs/sokoban_env.py:10-296]()

### Environment Class Hierarchy

```mermaid
classDiagram
    class "gym.Env" {
        +step(action)
        +reset()
        +render(mode)
        +close()
    }
    
    class "SokobanEnv" {
        +room_state
        +room_fixed
        +player_position
        +step(action, observation_mode)
        +reset(second_player, render_mode)
        +_push(action)
        +_move(action)
        +_calc_reward()
        +_check_if_done()
    }
    
    class "FixedTargetsSokobanEnv" {
        +boxes_are_on_target
        +_calc_reward()
        +_update_box_mapping()
    }
    
    class "TwoPlayerSokobanEnv" {
        +player_positions
        +step(action, observation_mode)
        +reset(render_mode, second_player)
    }
    
    class "PushAndPullSokobanEnv" {
        +step(action, observation_mode)
        +_pull(action)
    }
    
    class "BoxobanEnv" {
        +reset()
        -select_room()
        -generate_room(select_map)
    }
    
    gym.Env <|-- SokobanEnv
    SokobanEnv <|-- FixedTargetsSokobanEnv
    SokobanEnv <|-- TwoPlayerSokobanEnv
    SokobanEnv <|-- PushAndPullSokobanEnv
    SokobanEnv <|-- BoxobanEnv
```

All environment variations extend the base `SokobanEnv` class, which implements the OpenAI Gym interface, providing a consistent API across all variations.

Sources: [gym_sokoban/envs/sokoban_env.py:10-296]()

## Environment Interface

The Gym-Sokoban environment follows the standard OpenAI Gym interface:

```mermaid
sequenceDiagram
    participant "Agent" as Agent
    participant "gym.make()" as Make
    participant "SokobanEnv" as Env
    participant "room_utils.generate_room()" as RoomGen
    participant "render_utils" as Render
    
    Agent->>Make: gym.make("Sokoban-v0")
    Make->>Env: Creates environment
    Env-->>Agent: Returns environment instance
    
    Agent->>Env: reset()
    Env->>RoomGen: generate_room()
    RoomGen-->>Env: room_fixed, room_state, box_mapping
    Env->>Render: room_to_rgb() or room_to_tiny_world_rgb()
    Render-->>Env: RGB observation
    Env-->>Agent: Initial observation
    
    loop Episode
        Agent->>Env: step(action)
        Env->>Env: Update game state
        Env->>Env: Calculate reward
        Env->>Render: room_to_rgb() or room_to_tiny_world_rgb()
        Render-->>Env: RGB observation
        Env-->>Agent: observation, reward, done, info
    end
    
    Agent->>Env: close()
```

This sequence diagram shows the typical interaction flow between an agent and the environment. The environment handles room generation, state updates, rendering, and reward calculation internally.

Sources: [gym_sokoban/envs/sokoban_env.py:55-92](), [examples/Human_Playing_Commandline.py:63-108]()

### Action Space

Gym-Sokoban provides a discrete action space with 9 possible actions:

| Action ID | Action Name | Description |
| :---: | :--- | :--- |
| 0 | No Operation | Does nothing |
| 1 | Push Up | Push a box upward if possible, otherwise move up |
| 2 | Push Down | Push a box downward if possible, otherwise move down |
| 3 | Push Left | Push a box to the left if possible, otherwise move left |
| 4 | Push Right | Push a box to the right if possible, otherwise move right |
| 5 | Move Up | Move the player up (without pushing) |
| 6 | Move Down | Move the player down (without pushing) |
| 7 | Move Left | Move the player left (without pushing) |
| 8 | Move Right | Move the player right (without pushing) |

Sources: [gym_sokoban/envs/sokoban_env.py:272-282](), [README.md:44-67]()

### Observation Space

The environment provides several observation formats:

1. **rgb_array**: A detailed RGB image representation of the game state
2. **tiny_rgb_array**: A simplified RGB representation where each cell is represented by a single pixel
3. **raw**: A set of binary arrays representing walls, goals, boxes, and player positions

Sources: [gym_sokoban/envs/sokoban_env.py:238-254](), [README.md:118-129]()

### Reward Structure

The environment uses a reward structure that encourages efficient puzzle solving:

| Event | Reward |
| :--- | :---: |
| Each step taken | -0.1 |
| Pushing a box onto a target | +1.0 |
| Pushing a box off a target | -1.0 |
| Completing the puzzle | +10.0 |

This reward structure encourages placing boxes on targets while minimizing the number of steps taken.

Sources: [gym_sokoban/envs/sokoban_env.py:158-186](), [README.md:68-79]()

## Room Generation Process

One of the key features of gym-sokoban is its procedural room generation, which creates unique, solvable puzzles for each episode.

```mermaid
flowchart TD
    Start["reset()"] --> Generate["generate_room()"]
    Generate --> Topology["Room Topology Generation"]
    Topology --> Placement["Place Boxes and Player"]
    Placement --> Reverse["Reverse Playing"]
    Reverse --> DFS["Depth-First Search"]
    DFS --> Validate{"Is Room Solvable?"}
    Validate -->|"Yes"| Return["Return room_fixed, room_state, box_mapping"]
    Validate -->|"No"| Retry{"Tries Remaining?"}
    Retry -->|"Yes"| Generate
    Retry -->|"No"| Error["Raise RuntimeWarning"]
```

The room generation process ensures that every puzzle is solvable by using a reverse playing approach:
1. Create the room topology (walls and floor)
2. Place the player and boxes randomly
3. Perform a reverse-playing DFS to find a valid initial state
4. If a solvable room can't be found after multiple attempts, retry or raise an error

Sources: [gym_sokoban/envs/sokoban_env.py:202-215](), [README.md:80-113]()

## Available Configurations

Gym-Sokoban provides various environment configurations with different room sizes and complexities:

| Environment ID | Room Size | Number of Boxes | Description |
| :--- | :---: | :---: | :--- |
| Sokoban-v0 | 10x10 | 3 | Standard size, relatively simple |
| Sokoban-v1 | 10x10 | 4 | Standard size, moderate difficulty |
| Sokoban-v2 | 10x10 | 5 | Standard size, challenging |
| Sokoban-small-v0 | 7x7 | 2 | Small room, simple |
| Sokoban-small-v1 | 7x7 | 3 | Small room, challenging |
| Sokoban-large-v0 | 13x11 | 3 | Large room, moderate difficulty |
| Sokoban-large-v1 | 13x11 | 4 | Large room, challenging |
| Sokoban-large-v2 | 13x11 | 5 | Large room, very challenging |
| Sokoban-huge-v0 | 13x13 | 5 | Huge room, very challenging |

Sources: [README.md:131-146]()

## Environment Variations

Beyond the standard Sokoban environment, several variations are available with modified rules:

| Variation | Description | Difficulty Change |
| :--- | :--- | :---: |
| Fixed Targets | Boxes must be placed on color-matching targets | Harder |
| Two Player | Two players can be controlled alternately | Harder |
| Push & Pull | Player can both push and pull boxes | Easier |
| Boxoban | Uses pre-generated puzzles from DeepMind | Similar |

For more details on each variation, see [Environment Variations](#3).

Sources: [README.md:148-156](), [docs/variations/README.md:1-20]()

## Basic Usage

To use the Gym-Sokoban environment:

1. **Install the package**:
   ```python
   pip install gym-sokoban
   ```

2. **Create an environment**:
   ```python
   import gym
   import gym_sokoban
   env = gym.make('Sokoban-v0')
   ```

3. **Interact with the environment**:
   ```python
   observation = env.reset()
   for _ in range(100):
       # Take a random action
       action = env.action_space.sample()
       observation, reward, done, info = env.step(action)
       env.render('human')  # Display the game state
       if done:
           observation = env.reset()
   env.close()
   ```

For more detailed usage examples, see [Examples & Usage](#4).

Sources: [README.md:14-27](), [examples/Human_Playing_Commandline.py:40-109]()

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [deploy.sh](deploy.sh)
- [docs/rooms/Sokoban-Fixed-Targets-Example.png](docs/rooms/Sokoban-Fixed-Targets-Example.png)
- [docs/variations/README.md](docs/variations/README.md)
- [setup.py](setup.py)

</details>



This page provides instructions on how to install the gym-sokoban package and set up the different Sokoban environments for reinforcement learning. For an overview of what gym-sokoban is and its purpose, see [Overview](#1). For information about the available environment variations, see [Environment Variations](#3).

## Installation Methods

There are two recommended methods to install the gym-sokoban package:

### Via PIP

The simplest way to install gym-sokoban is through PIP:

```bash
pip install gym-sokoban
```

This will download and install the latest version of gym-sokoban from PyPI along with all required dependencies.

### From Repository

If you need the latest development version or want to contribute to the project, you can install directly from the repository:

```bash
git clone git@github.com:mpSchrader/gym-sokoban.git
cd gym-sokoban
pip install -e .
```

The `-e` flag installs the package in "editable" mode, allowing you to modify the source code and immediately see the effects without reinstalling.

Sources: [README.md:16-26]()

## Dependencies

The gym-sokoban package requires the following dependencies, which will be automatically installed when using either installation method:

| Dependency | Minimum Version |
|------------|-----------------|
| gym        | 0.2.3           |
| numpy      | 1.14.1          |
| tqdm       | 4.32.1          |
| imageio    | 2.3.0           |
| requests   | 2.22.0          |

Sources: [setup.py:19]()

## Environment Registration Process

When you install gym-sokoban, the package automatically registers all its environments with the OpenAI Gym framework. This registration process makes the environments available through the standard Gym interface.

```mermaid
flowchart TD
    A["Install gym-sokoban"]
    B["Import gym and gym_sokoban"]
    C["Environment Registration"]
    D["Access Environments via gym.make()"]
    
    A --> B
    B --> C
    C --> D
    
    subgraph "Registration Process"
        C
    end
    
    subgraph "Usage Process"
        D
    end
```
*Diagram: Environment Registration and Access Flow*

Sources: [README.md:27]()

## Available Environments

Gym-sokoban provides various environment configurations with different room sizes, number of boxes, and game variations. You can access any of these environments using the `gym.make()` function.

```mermaid
classDiagram
    class "gym.make()" {
        Creates environments
    }
    
    class "SokobanEnv" {
        Base environment
    }
    
    class "FixedTargetsSokobanEnv" {
        Fixed target variation
    }
    
    class "TwoPlayerSokobanEnv" {
        Two player variation
    }
    
    class "PushAndPullSokobanEnv" {
        Push and pull variation
    }
    
    class "BoxobanEnv" {
        Boxoban variation
    }
    
    "gym.make()" --> "SokobanEnv" : id="Sokoban-v0"
    "gym.make()" --> "SokobanEnv" : id="Sokoban-v1"
    "gym.make()" --> "SokobanEnv" : id="Sokoban-v2"
    "gym.make()" --> "SokobanEnv" : id="Sokoban-small-v0"
    "gym.make()" --> "SokobanEnv" : id="Sokoban-small-v1"
    "gym.make()" --> "SokobanEnv" : id="Sokoban-large-v0"
    "gym.make()" --> "SokobanEnv" : id="Sokoban-large-v1"
    "gym.make()" --> "SokobanEnv" : id="Sokoban-large-v2"
    "gym.make()" --> "SokobanEnv" : id="Sokoban-huge-v0"
    "gym.make()" --> "FixedTargetsSokobanEnv" : id="FixedTargets-Sokoban-v0"
    "gym.make()" --> "TwoPlayerSokobanEnv" : id="TwoPlayer-Sokoban-v0"
    "gym.make()" --> "PushAndPullSokobanEnv" : id="PushAndPull-Sokoban-v0"
    "gym.make()" --> "BoxobanEnv" : id="Boxoban-v0"
```
*Diagram: Environment Class Hierarchy and IDs*

The standard environment configurations include:

| Environment ID | Grid Size | Pixel Size | Number of Boxes | Description |
|----------------|-----------|------------|----------------|-------------|
| Sokoban-v0 | 10x10 | 160x160 | 3 | Standard room |
| Sokoban-v1 | 10x10 | 160x160 | 4 | Standard room with more boxes |
| Sokoban-v2 | 10x10 | 160x160 | 5 | Standard room with even more boxes |
| Sokoban-small-v0 | 7x7 | 112x112 | 2 | Smaller room |
| Sokoban-small-v1 | 7x7 | 112x112 | 3 | Smaller room with more boxes |
| Sokoban-large-v0 | 13x11 | 208x176 | 3 | Larger room |
| Sokoban-large-v1 | 13x11 | 208x176 | 4 | Larger room with more boxes |
| Sokoban-large-v2 | 13x11 | 208x176 | 5 | Larger room with even more boxes |
| Sokoban-huge-v0 | 13x13 | 208x208 | 5 | Huge room |

Additional environment variations:

| Environment ID | Description |
|----------------|-------------|
| FixedTargets-Sokoban-v0 | Each box must be placed on a specific matching target |
| TwoPlayer-Sokoban-v0 | Two players can interact with the environment |
| PushAndPull-Sokoban-v0 | Player can both push and pull boxes |
| Boxoban-v0 | Uses pre-generated Sokoban puzzles from DeepMind |

Sources: [README.md:132-156]()

## Basic Usage

After installation, you can create and interact with a Sokoban environment using the standard OpenAI Gym interface:

```python
import gym
import gym_sokoban  # This import is necessary to register the environments

# Create environment
env = gym.make('Sokoban-v0')

# Reset environment and get initial observation
observation = env.reset()

# Take a random action
action = env.action_space.sample()
observation, reward, done, info = env.step(action)

# Render the environment
env.render('human')  # Displays the current state on screen
```

The interaction flow follows the standard Gym pattern:

```mermaid
sequenceDiagram
    participant "Agent" as agent
    participant "gym.make()" as make
    participant "SokobanEnv" as env
    participant "RoomUtils" as room
    participant "RenderUtils" as render
    
    agent->>make: gym.make("Sokoban-v0")
    make->>env: Create environment
    make-->>agent: Return environment
    
    agent->>env: reset()
    env->>room: Generate room
    room-->>env: Initial room state
    env->>render: Render observation
    render-->>env: RGB observation
    env-->>agent: Return initial observation
    
    loop Until episode is done
        agent->>env: step(action)
        env->>env: Update room state
        env->>env: Calculate reward
        env->>env: Check if done
        env->>render: Render new state
        render-->>env: RGB observation
        env-->>agent: Return (obs, reward, done, info)
    end
    
    agent->>env: close()
```
*Diagram: Environment Interaction Flow*

Sources: [README.md:27]()

## Rendering Options

The gym-sokoban environments support several rendering modes:

| Mode | Description |
|------|-------------|
| rgb_array | Returns a detailed 2D RGB image of the current state |
| human | Displays the current state on screen |
| tiny_rgb_array | Returns a simplified representation where each pixel represents one element |
| tiny_human | Displays the tiny_rgb_array on screen |

To use a specific rendering mode:

```python
# Standard rendering
env.render('human')

# Get an RGB array representation
rgb_image = env.render('rgb_array')

# Tiny world rendering with scale
tiny_image = env.render('tiny_rgb_array', scale=8)
```

Sources: [README.md:118-129]()

## Verification

To verify that your installation is working correctly, you can run a simple test script:

```python
import gym
import gym_sokoban

try:
    # Try to create and reset a simple environment
    env = gym.make('Sokoban-small-v0')
    observation = env.reset()
    
    # Render the environment
    env.render('human')
    
    print("Installation successful! The environment is working correctly.")
except Exception as e:
    print(f"Installation verification failed with error: {e}")
```

## Troubleshooting

### Common Issues

1. **Missing dependencies**: If you encounter errors about missing modules, ensure all dependencies are installed:
   ```bash
   pip install gym>=0.2.3 numpy>=1.14.1 tqdm>=4.32.1 imageio>=2.3.0 requests>=2.22.0
   ```

2. **Environment not found**: If you get an error like "No module named 'gym_sokoban'", make sure you've imported the module:
   ```python
   import gym_sokoban  # This is required for registration
   ```

3. **Rendering issues**: If you encounter rendering problems, it might be related to your display settings. Try using 'rgb_array' mode instead of 'human'.

4. **Slow environment creation**: For larger rooms, the generation process can take some time, especially on less powerful machines. This is normal behavior.

Sources: [README.md:146](), [setup.py:19]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/rooms/Sokoban-Fixed-Targets-Example.png](docs/rooms/Sokoban-Fixed-Targets-Example.png)
- [docs/variations/README.md](docs/variations/README.md)
- [examples/Human_Playing_Commandline.py](examples/Human_Playing_Commandline.py)
- [gym_sokoban/envs/sokoban_env.py](gym_sokoban/envs/sokoban_env.py)

</details>



This page explains the fundamental concepts of Sokoban puzzles and how they're implemented in the Gym-Sokoban environment. It covers the core mechanics, environment representation, action space, reward structure, and room generation process that form the foundation of all environment variations. For specific environment variations, see [Environment Variations](#3).

## 1. What is Sokoban?

Sokoban (倉庫番, "warehouse keeper" in Japanese) is a classic transportation puzzle game where a player must push boxes onto designated target locations within a warehouse. The player can only push boxes (not pull them) and can only push one box at a time. The challenging aspect of Sokoban is that many moves are irreversible, making it difficult to recover from mistakes.

Key characteristics that make Sokoban interesting for reinforcement learning:
- **Sparse rewards** - Significant rewards often come only after a sequence of correct moves
- **Irreversible states** - Some actions can lead to unsolvable states
- **Long-term planning** - Requires planning multiple steps ahead

Sources: [README.md:2-4]()

## 2. Environment Structure

The Gym-Sokoban environment follows the OpenAI Gym interface, implementing the standard methods: `reset()`, `step()`, `render()`, and `close()`. 

```mermaid
classDiagram
    class "gym.Env" {
        +step(action)
        +reset()
        +render(mode)
        +close()
    }
    
    class "SokobanEnv" {
        +room_state
        +room_fixed
        +player_position
        +boxes_on_target
        +step(action, observation_mode)
        +reset(second_player, render_mode)
        +render(mode, close, scale)
        -_push(action)
        -_move(action)
        -_calc_reward()
        -_check_if_done()
    }
    
    "gym.Env" <|-- "SokobanEnv"
```

The base `SokobanEnv` class maintains the current state of the environment, processes actions, calculates rewards, and generates observations. The environment is parameterized by:
- Room dimensions
- Number of boxes
- Maximum steps
- Generation complexity

Sources: [gym_sokoban/envs/sokoban_env.py:10-42](), [README.md:14-26]()

## 3. Room Representation

### 3.1 Room Elements

A Sokoban room consists of five main elements that can exist in different states:

| Element   | State       | Internal Value | Description                      |
|-----------|-------------|----------------|----------------------------------|
| Wall      | Static      | 0              | Impassable barrier               |
| Floor     | Empty       | 1              | Empty space                      |
| Box Target| Empty       | 2              | Goal location for boxes          |
| Box       | Off Target  | 3              | Box not on a target              |
| Box       | On Target   | 4              | Box correctly placed on target   |
| Player    | Off Target  | 5              | Player on regular floor          |
| Player    | On Target   | 6              | Player standing on a target      |

### 3.2 Internal Representation

The environment maintains two key arrays:

1. **`room_fixed`** - Static elements that don't change during an episode (walls, targets, empty spaces)
2. **`room_state`** - Current state including movable elements (player, boxes)

```mermaid
flowchart LR
    subgraph "Environment State"
        "room_fixed" --> "Static Elements"
        "room_state" --> "Dynamic Elements"
        "player_position" --> "Player Coordinates"
        "boxes_on_target" --> "Progress Tracking"
    end
```

Sources: [gym_sokoban/envs/sokoban_env.py:228-244](), [README.md:32-42]()

## 4. Action Space

The environment provides 9 discrete actions that the player can take:

| Action ID | Action Name  | Description                               |
|-----------|--------------|-------------------------------------------|
| 0         | No Operation | Does nothing                              |
| 1         | Push Up      | Push a box up or move up if no box        |
| 2         | Push Down    | Push a box down or move down if no box    |
| 3         | Push Left    | Push a box left or move left if no box    |
| 4         | Push Right   | Push a box right or move right if no box  |
| 5         | Move Up      | Move up (without pushing)                 |
| 6         | Move Down    | Move down (without pushing)               |
| 7         | Move Left    | Move left (without pushing)               |
| 8         | Move Right   | Move right (without pushing)              |

Actions are processed differently:
- **Push actions** (1-4): First try to push a box, fall back to moving if no box is present
- **Move actions** (5-8): Only move the player without affecting boxes
- **No Operation** (0): Does nothing but consumes a step

```mermaid
flowchart TD
    "step(action)" --> "action type?"
    "action type?" -->|"0"| "No Operation"
    "action type?" -->|"1-4"| "_push(action)"
    "action type?" -->|"5-8"| "_move(action)"
    
    "_push(action)" --> "Box Adjacent?"
    "Box Adjacent?" -->|"Yes"| "Can Push Box?"
    "Box Adjacent?" -->|"No"| "_move(action)"
    
    "Can Push Box?" -->|"Yes"| "Move Box and Player"
    "Can Push Box?" -->|"No"| "_move(action)"
    
    "_move(action)" --> "Space Free?"
    "Space Free?" -->|"Yes"| "Move Player"
    "Space Free?" -->|"No"| "No Change"
    
    "Move Box and Player" --> "_calc_reward()"
    "Move Player" --> "_calc_reward()"
    "No Change" --> "_calc_reward()"
    "No Operation" --> "_calc_reward()"
```

Sources: [gym_sokoban/envs/sokoban_env.py:55-92](), [gym_sokoban/envs/sokoban_env.py:94-156](), [README.md:44-66]()

## 5. Reward Structure

The reward system encourages efficient solutions and completing the puzzle:

| Event                     | Reward Value |
|---------------------------|--------------|
| Each step taken           | -0.1         |
| Pushing a box onto target | +1.0         |
| Pushing a box off target  | -1.0         |
| Completing the puzzle     | +10.0        |

The reward system is designed to:
1. Encourage efficient solutions through step penalties
2. Guide the agent to correctly position boxes
3. Provide a significant reward for completing the puzzle

Sources: [gym_sokoban/envs/sokoban_env.py:158-186](), [README.md:68-78]()

## 6. Room Generation

One of the key features of Gym-Sokoban is its procedural room generation that creates unique, solvable puzzles for each episode.

```mermaid
flowchart TD
    "reset()" --> "generate_room()"
    "generate_room()" --> "room_topology_generation"
    "room_topology_generation" --> "place_boxes_and_player"
    "place_boxes_and_player" --> "reverse_playing"
    "reverse_playing" --> "is solvable?"
    "is solvable?" -->|"Yes"| "Return Room"
    "is solvable?" -->|"No"| "Try Again"
    "Try Again" --> "room_topology_generation"
```

The generation process involves three key phases:

### 6.1 Topology Generation
Creates the basic layout of walls and floors using random walks with directional biases. This establishes the general structure of the room.

### 6.2 Element Placement
Randomly places the player and box targets on empty spaces within the room.

### 6.3 Reverse Playing
This crucial step ensures that the generated puzzle is solvable:
1. Starts with all boxes on their targets
2. Performs a series of random "pull" moves (the reverse of pushing)
3. Creates a trail of boxes and player movements
4. When played forward normally, this guarantees the puzzle has at least one solution

The room score (difficulty estimation) is calculated based on:
- Number of box swaps (changing which box to manipulate)
- Total box displacement (Manhattan distance from targets)

Sources: [README.md:80-113](), [gym_sokoban/envs/sokoban_env.py:202-216]()

## 7. Observation Space

The environment provides multiple ways to observe the current state:

### 7.1 RGB Array Observation
Returns a rendered RGB image of the current room state (default: `rgb_array` mode).

### 7.2 Tiny World Observation
Returns a simplified representation where each element is a single pixel (using `tiny_rgb_array` mode).

### 7.3 Raw Observation
Returns arrays representing walls, goals, boxes, and player positions separately (using `raw` mode).

```mermaid
flowchart LR
    "render(mode)" --> "Mode Type"
    "Mode Type" -->|"rgb_array"| "room_to_rgb()"
    "Mode Type" -->|"tiny_rgb_array"| "room_to_tiny_world_rgb()"
    "Mode Type" -->|"raw"| "Return Arrays"
    
    "room_to_rgb()" --> "Rendered Image"
    "room_to_tiny_world_rgb()" --> "Tiny Image"
    "Return Arrays" --> "Separate Element Arrays"
```

Sources: [gym_sokoban/envs/sokoban_env.py:223-256](), [README.md:118-129]()

## 8. Environment Variations

The Gym-Sokoban framework includes several variations that modify the basic gameplay:

| Variation     | Description                                        |
|---------------|----------------------------------------------------|
| Fixed Targets | Boxes must be placed on targets of matching colors |
| Two Player    | Two players cooperatively solve the puzzle         |
| Push & Pull   | Player can both push and pull boxes                |
| Boxoban       | Uses pre-generated levels from DeepMind            |

For details on these variations, see [Environment Variations](#3).

Sources: [README.md:130-156]()

---

# Page: Core Environment

# Core Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Human_Playing_Commandline.py](examples/Human_Playing_Commandline.py)
- [gym_sokoban/__init__.py](gym_sokoban/__init__.py)
- [gym_sokoban/envs/__init__.py](gym_sokoban/envs/__init__.py)
- [gym_sokoban/envs/sokoban_env.py](gym_sokoban/envs/sokoban_env.py)

</details>



The Core Environment in gym-sokoban is the foundation of all Sokoban variants implemented in this package. This page documents the `SokobanEnv` class, which serves as the base class for all environment variations and implements the OpenAI Gym interface. It provides the essential functionality for room generation, game mechanics, reward calculation, and rendering.

For specific information about environment interfaces (actions, observations, rewards), see [Environment Interface](#2.1). For details about room generation, see [Room Generation](#2.2). For information about the rendering system, see [Rendering System](#2.3).

## Environment Class Structure

```mermaid
classDiagram
    class "SokobanEnv" {
        +room_state: numpy.ndarray
        +room_fixed: numpy.ndarray
        +player_position: numpy.ndarray
        +boxes_on_target: int
        +num_env_steps: int
        +__init__(dim_room, max_steps, num_boxes, num_gen_steps, reset)
        +step(action, observation_mode): observation, reward, done, info
        +reset(second_player, render_mode): observation
        +render(mode, close, scale): image/boolean
        +get_image(mode, scale): image
        +close()
        +seed(seed): list
        -_push(action): moved_player, moved_box
        -_move(action): moved_player
        -_calc_reward()
        -_check_if_done(): boolean
        -_check_if_all_boxes_on_target(): boolean
        -_check_if_maxsteps(): boolean
    }
```

Sources: [gym_sokoban/envs/sokoban_env.py:10-266]()

## Initialization and Configuration

The `SokobanEnv` class initializes with several configurable parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `dim_room` | (10, 10) | Dimensions of the room (height, width) |
| `max_steps` | 120 | Maximum number of steps per episode |
| `num_boxes` | 4 | Number of boxes in the environment |
| `num_gen_steps` | None | Number of steps for room generation (defaults to 1.7 * (height + width)) |
| `reset` | True | Whether to initialize the room upon creation |

The environment also defines a reward structure:

| Reward Component | Value | Description |
|------------------|-------|-------------|
| `penalty_for_step` | -0.1 | Small penalty for each step to encourage efficiency |
| `penalty_box_off_target` | -1 | Penalty when a box moves off a target |
| `reward_box_on_target` | 1 | Reward when a box moves onto a target |
| `reward_finished` | 10 | Reward for completing the puzzle |

Sources: [gym_sokoban/envs/sokoban_env.py:16-49]()

## Action and Observation Spaces

The Sokoban environment supports 9 discrete actions:

```mermaid
graph TD
    subgraph "ACTION_LOOKUP"
        A0["0: no operation"]
        A1["1: push up"]
        A2["2: push down"]
        A3["3: push left"]
        A4["4: push right"]
        A5["5: move up"]
        A6["6: move down"]
        A7["7: move left"]
        A8["8: move right"]
    end
```

The observation space is a Box space containing RGB images of dimensions (`dim_room[0] * 16`, `dim_room[1] * 16`, `3`).

Sources: [gym_sokoban/envs/sokoban_env.py:272-282](), [gym_sokoban/envs/sokoban_env.py:42-45]()

## Core Game Loop

```mermaid
sequenceDiagram
    participant "Agent" as A
    participant "SokobanEnv" as E
    participant "Room State" as R
    
    A->>E: env = gym.make("Sokoban-v0")
    A->>E: observation = env.reset()
    
    loop Until done
        A->>E: action = agent.decide(observation)
        E->>E: step(action)
        
        alt action == 0
            Note over E: No operation
        else action < 5
            E->>E: _push(action)
            E->>R: Update room state (push box if possible)
        else action ≥ 5
            E->>E: _move(action)
            E->>R: Update room state (player movement)
        end
        
        E->>E: _calc_reward()
        E->>E: _check_if_done()
        E->>E: render(observation_mode)
        E-->>A: observation, reward, done, info
    end
    
    A->>E: env.close()
```

Sources: [gym_sokoban/envs/sokoban_env.py:55-92](), [examples/Human_Playing_Commandline.py:63-90]()

## Room State Representation

The `SokobanEnv` class uses two main arrays to represent the game state:

1. `room_fixed`: Represents the static elements (walls, targets)
2. `room_state`: Represents the dynamic elements (player, boxes)

```mermaid
graph TD
    subgraph "Room State Values"
        V0["0: Wall"]
        V1["1: Empty Space"]
        V2["2: Target"]
        V3["3: Box on Target"]
        V4["4: Box"]
        V5["5: Player"]
    end
```

During initialization and reset, these arrays are populated by the `generate_room` function, which creates a solvable Sokoban puzzle.

Sources: [gym_sokoban/envs/sokoban_env.py:204-218]()

## Game Mechanics

### Movement and Pushing

The environment implements two key mechanics:

1. **Movement** (`_move`): Moves the player to an adjacent empty space
2. **Pushing** (`_push`): Attempts to push a box in the direction of movement

```mermaid
flowchart TD
    Start["step(action)"] --> ActionType{{"Action type?"}}
    
    ActionType -->|"0 (no-op)"| NoOp["No change to state"]
    ActionType -->|"1-4 (push)"| PushAttempt["_push(action)"]
    ActionType -->|"5-8 (move)"| MoveAttempt["_move(action)"]
    
    PushAttempt --> BoxAhead{"Box ahead?"}
    BoxAhead -->|"Yes"| SpaceAfterBox{"Empty space after box?"}
    BoxAhead -->|"No"| MoveAttempt
    
    SpaceAfterBox -->|"Yes"| PushBox["Move player & box"]
    SpaceAfterBox -->|"No"| NoOp
    
    MoveAttempt --> SpaceAhead{"Empty space ahead?"}
    SpaceAhead -->|"Yes"| MovePlayer["Move player"]
    SpaceAhead -->|"No"| NoOp
    
    PushBox --> Reward["_calc_reward()"]
    MovePlayer --> Reward
    NoOp --> Reward
    
    Reward --> CheckDone["_check_if_done()"]
    CheckDone --> ReturnState["Return observation, reward, done, info"]
```

Sources: [gym_sokoban/envs/sokoban_env.py:94-156]()

### Reward Calculation

The reward system encourages efficient solutions and proper box placement:

1. Each step incurs a small penalty (`penalty_for_step`)
2. Moving a box onto a target earns a reward (`reward_box_on_target`)
3. Moving a box off a target incurs a penalty (`penalty_box_off_target`)
4. Solving the puzzle earns a large reward (`reward_finished`)

The method `_calc_reward` updates the `reward_last` attribute based on the current state.

Sources: [gym_sokoban/envs/sokoban_env.py:158-186]()

### Episode Termination

An episode ends when either:
1. All boxes are on targets (puzzle solved)
2. The maximum number of steps is reached

```mermaid
flowchart TD
    Start["_check_if_done()"] --> AllBoxes["_check_if_all_boxes_on_target()"]
    Start --> MaxSteps["_check_if_maxsteps()"]
    
    AllBoxes --> Done{"All boxes on targets\nOR\nMax steps reached?"}
    MaxSteps --> Done
    
    Done -->|"Yes"| ReturnTrue["Return True"]
    Done -->|"No"| ReturnFalse["Return False"]
```

Sources: [gym_sokoban/envs/sokoban_env.py:188-200]()

## Environment Reset and Initialization

When `reset()` is called, the environment:

1. Generates a new room using `generate_room`
2. Sets player position, step count, and reward to initial values
3. Returns an initial observation

If room generation fails (creates an unsolvable puzzle), it recursively tries again.

Sources: [gym_sokoban/envs/sokoban_env.py:202-221]()

## Rendering System

The environment supports multiple rendering modes:

| Render Mode | Description |
|-------------|-------------|
| `human` | Displays the environment in a window |
| `rgb_array` | Returns an RGB array representing the environment |
| `tiny_human` | Displays a simplified version in a window |
| `tiny_rgb_array` | Returns a simplified RGB array |
| `raw` | Returns raw arrays for walls, goals, boxes, and player |

The rendering is handled by utility functions in the `render_utils` module.

```mermaid
flowchart TD
    Start["render(mode, close, scale)"] --> Mode{{"Mode?"}}
    
    Mode -->|"rgb_array/tiny_rgb_array"| GetImage["get_image(mode, scale)"]
    Mode -->|"human/tiny_human"| GetImage --> Display["Display using SimpleImageViewer"]
    Mode -->|"raw"| ReturnRaw["Return raw arrays"]
    
    GetImage --> ReturnImg["Return image"]
    Display --> ReturnBool["Return is_open"]
    
    subgraph "get_image(mode, scale)"
        CheckTiny{"mode.startswith('tiny_')?"}
        CheckTiny -->|"Yes"| TinyRGB["room_to_tiny_world_rgb()"]
        CheckTiny -->|"No"| StandardRGB["room_to_rgb()"]
    end
```

Sources: [gym_sokoban/envs/sokoban_env.py:223-256]()

## Registration and Usage

The `SokobanEnv` class is registered with OpenAI Gym via the `__init__.py` files, making it available through the standard Gym interface:

```python
import gym
import gym_sokoban
env = gym.make('Sokoban-v0')
```

Sources: [gym_sokoban/__init__.py:1-19](), [gym_sokoban/envs/__init__.py:1-5]()

## Extension Points

The `SokobanEnv` class is designed to be extended by subclasses for different environment variations. Key methods that are commonly overridden include:

- `_calc_reward`: To implement custom reward schemes
- `reset`: To implement custom initialization
- `step`: To implement custom mechanics
- `_check_if_done`: To implement custom termination conditions

For more information on creating custom environments, see [Creating New Environments](#5.2).

---

# Page: Environment Interface

# Environment Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/.gitignore](examples/.gitignore)
- [examples/Human_Playing_Commandline.py](examples/Human_Playing_Commandline.py)
- [examples/Profile_Performance.py](examples/Profile_Performance.py)
- [examples/Random_Sampling.py](examples/Random_Sampling.py)
- [gym_sokoban/envs/sokoban_env.py](gym_sokoban/envs/sokoban_env.py)

</details>



This page documents the interface between agents and the Sokoban environment, detailing how agents can interact with the environment, receive observations, and earn rewards. This documentation focuses on the core elements of the environment interface defined in the base `SokobanEnv` class. For information about the environment variations that extend this base class, see [Environment Variations](#3).

## Action Space

The Sokoban environment provides a discrete action space with 9 possible actions (0-8). These actions allow the agent to move the player character and push boxes within the puzzle.

```mermaid
flowchart LR
    subgraph "SokobanEnv Action Space"
        A0["0: No Operation"] --- A["Agent Actions"]
        A --- P["Push Actions"]
        A --- M["Move Actions"]
        P --- P1["1: Push Up"]
        P --- P2["2: Push Down"]
        P --- P3["3: Push Left"]
        P --- P4["4: Push Right"]
        M --- M1["5: Move Up"]
        M --- M2["6: Move Down"]
        M --- M3["7: Move Left"]
        M --- M4["8: Move Right"]
    end
```

The action space is implemented as a `gym.spaces.Discrete` object initialized with the length of `ACTION_LOOKUP`. The mapping between action indices and their meanings is defined in the `ACTION_LOOKUP` dictionary.

Sources: [gym_sokoban/envs/sokoban_env.py:43](), [gym_sokoban/envs/sokoban_env.py:272-282]()

### Push vs. Move Actions

The environment distinguishes between "push" and "move" actions:

- **Push actions (1-4)**: Attempt to move the player and push a box if one is adjacent in the direction of movement. If no box can be pushed, the action falls back to a regular move.
- **Move actions (5-8)**: Only move the player without pushing boxes.

```mermaid
sequenceDiagram
    title "Action Execution Process"
    participant "Agent" as A
    participant "SokobanEnv.step()" as S
    participant "SokobanEnv._push()" as P
    participant "SokobanEnv._move()" as M
    
    A->>S: "action (0-8)"
    alt action == 0
        S->>S: "No operation"
    else action < 5
        S->>P: "Execute push"
        alt Box adjacent in push direction
            P->>P: "Push box and move player"
        else No box to push
            P->>M: "Fall back to move"
        end
    else action >= 5
        S->>M: "Execute move"
    end
    S->>S: "Calculate reward"
    S->>S: "Check if done"
    S->>A: "Return observation, reward, done, info"
```

Sources: [gym_sokoban/envs/sokoban_env.py:55-92](), [gym_sokoban/envs/sokoban_env.py:94-156]()

## Observation Space

The observation space of the environment is a 3D RGB image representing the current state of the Sokoban room.

```mermaid
graph TD
    subgraph "SokobanEnv Observation Space"
        OS["Box(low=0, high=255, shape=(height, width, 3), dtype=uint8)"]
        RS["Room State Matrix"]
        RF["Room Fixed Matrix"]
        
        RS --> Render["render_utils.room_to_rgb()"]
        RF --> Render
        Render --> RGB["RGB Image Observation"]
        RGB --> OS
    end
```

The dimensions of the observation are determined by the room size:
- Height = room_height * 16 pixels
- Width = room_width * 16 pixels
- 3 color channels (RGB)

The image is rendered from two internal matrices:
- `room_state`: Represents the current state of movable elements (player, boxes)
- `room_fixed`: Represents the fixed elements of the room (walls, targets)

Sources: [gym_sokoban/envs/sokoban_env.py:44-45](), [gym_sokoban/envs/sokoban_env.py:249-255]()

### Room State Representation

The room state is represented by a 2D grid with the following encoding:

| Value | Meaning |
|-------|---------|
| 0 | Wall |
| 1 | Empty floor |
| 2 | Box target |
| 3 | Box on target |
| 4 | Box not on target |
| 5 | Player |

Sources: [gym_sokoban/envs/sokoban_env.py:238-243]()

## Reward Structure

The reward system incentivizes efficient solutions and box placement on targets.

```mermaid
flowchart TD
    subgraph "SokobanEnv Reward Structure"
        Step["Step Penalty: -0.1"]
        BoxOff["Box Off Target: -1"]
        BoxOn["Box On Target: +1"]
        Finish["Puzzle Completion: +10"]
        
        Action["Agent Action"] --> CalcReward["_calc_reward()"]
        CalcReward --> Step
        CalcReward --> CheckBoxes["Check boxes on/off target"]
        CheckBoxes --> BoxChange{Box position changed?}
        BoxChange -- "Box moved off target" --> BoxOff
        BoxChange -- "Box moved onto target" --> BoxOn
        CalcReward --> CheckDone["Check if puzzle completed"]
        CheckDone -- "All boxes on targets" --> Finish
    end
```

The environment's reward parameters:
- `penalty_for_step`: -0.1 (small penalty for each step to encourage efficient solutions)
- `penalty_box_off_target`: -1 (penalty when a box is moved off a target)
- `reward_box_on_target`: +1 (reward when a box is placed on a target)
- `reward_finished`: +10 (reward for completing the puzzle)

The reward is calculated after each action in the `_calc_reward()` method.

Sources: [gym_sokoban/envs/sokoban_env.py:33-38](), [gym_sokoban/envs/sokoban_env.py:158-186]()

## Termination Conditions

An episode terminates under two conditions:

1. **Puzzle Completion**: All boxes are placed on targets
2. **Maximum Steps Reached**: The agent has taken the maximum allowed number of steps

```mermaid
flowchart LR
    subgraph "SokobanEnv Termination Conditions"
        Step["Agent Step"] --> Check["_check_if_done()"]
        Check --> AllBoxes["_check_if_all_boxes_on_target()"]
        Check --> MaxSteps["_check_if_maxsteps()"]
        AllBoxes -- "true" --> Done["Episode Terminates"]
        MaxSteps -- "true" --> Done
    end
```

The maximum number of steps defaults to 120 but can be configured when initializing the environment or later using `set_maxsteps()`.

Sources: [gym_sokoban/envs/sokoban_env.py:188-200](), [gym_sokoban/envs/sokoban_env.py:43](), [gym_sokoban/envs/sokoban_env.py:262-263]()

## Rendering Options

The environment supports multiple rendering modes to visualize or obtain the current state.

```mermaid
flowchart TD
    subgraph "SokobanEnv Rendering System"
        Render["render(mode, close, scale)"]
        GetImage["get_image(mode, scale)"]
        
        Render --> Mode{mode?}
        Mode -- "rgb_array" --> GetImage
        Mode -- "tiny_rgb_array" --> GetImage
        Mode -- "human" --> GetImage --> Display["Display using SimpleImageViewer"]
        Mode -- "tiny_human" --> GetImage --> Display
        Mode -- "raw" --> Raw["Return raw grid representations"]
        
        GetImage --> RenderMode{mode?}
        RenderMode -- "tiny_*" --> TinyRGB["room_to_tiny_world_rgb()"]
        RenderMode -- "other" --> StandardRGB["room_to_rgb()"]
    end
```

Available rendering modes:
- `rgb_array`: Returns a standard RGB image of the environment
- `tiny_rgb_array`: Returns a smaller, simplified RGB image
- `human`: Displays the standard RGB image in a window
- `tiny_human`: Displays the smaller RGB image in a window
- `raw`: Returns numpy arrays representing walls, goals, boxes, and player positions

The `scale` parameter (default=1) can be used to adjust the size of the rendered image.

Sources: [gym_sokoban/envs/sokoban_env.py:223-246](), [gym_sokoban/envs/sokoban_env.py:249-255](), [gym_sokoban/envs/sokoban_env.py:11-14]()

## Basic Usage

Below is the basic flow of interacting with the Sokoban environment:

```mermaid
sequenceDiagram
    title "SokobanEnv Interaction Flow"
    participant Agent
    participant Environment as SokobanEnv
    
    Agent->>Environment: "gym.make('Sokoban-v0')"
    Environment-->>Agent: "env instance"
    
    Agent->>Environment: "reset()"
    Environment->>Environment: "generate_room()"
    Environment->>Environment: "initialize state variables"
    Environment-->>Agent: "initial observation"
    
    loop Until done
        Agent->>Environment: "step(action)"
        Environment->>Environment: "process action"
        Environment->>Environment: "_calc_reward()"
        Environment->>Environment: "_check_if_done()"
        Environment-->>Agent: "observation, reward, done, info"
        
        Agent->>Environment: "render(mode)"
        Environment-->>Agent: "visualization or image"
    end
    
    Agent->>Environment: "close()"
```

### Example Code

Here's a basic example of using the environment:

```python
import gym
import gym_sokoban

# Create environment
env = gym.make('Sokoban-v0')
ACTION_LOOKUP = env.unwrapped.get_action_lookup()

# Reset environment and get initial observation
observation = env.reset()

# Main interaction loop
for t in range(100):
    # Render the environment
    env.render(mode='human')
    
    # Sample a random action
    action = env.action_space.sample()
    
    # Take step in environment
    observation, reward, done, info = env.step(action)
    
    print(f"Action: {ACTION_LOOKUP[action]}, Reward: {reward}, Done: {done}")
    
    if done:
        print(f"Episode finished after {t+1} steps")
        break

# Close the environment
env.close()
```

Sources: [examples/Random_Sampling.py:9-34](), [examples/Human_Playing_Commandline.py:40-109]()

## Info Dictionary

When calling `step()`, besides the observation, reward, and done flag, the environment also returns an info dictionary with additional information:

```python
info = {
    "action.name": ACTION_LOOKUP[action],  # The name of the executed action
    "action.moved_player": moved_player,   # Whether the player moved
    "action.moved_box": moved_box,         # Whether a box was moved
}
```

If the episode is done, additional keys are added:
```python
if done:
    info["maxsteps_used"] = self._check_if_maxsteps()  # Whether max steps were reached
    info["all_boxes_on_target"] = self._check_if_all_boxes_on_target()  # Whether all boxes are on targets
```

This info dictionary can be useful for debugging and tracking detailed metrics about the agent's performance.

Sources: [gym_sokoban/envs/sokoban_env.py:83-91]()

---

# Page: Room Generation

# Room Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Human_Playing_Commandline.py](examples/Human_Playing_Commandline.py)
- [gym_sokoban/envs/room_utils.py](gym_sokoban/envs/room_utils.py)
- [gym_sokoban/envs/sokoban_env.py](gym_sokoban/envs/sokoban_env.py)

</details>



## Purpose and Scope

This document describes the room generation system in Gym-Sokoban, which creates procedurally generated, solvable Sokoban puzzles. The system ensures that each generated room has a valid solution by using a "reverse playing" technique to validate puzzle solvability. This page focuses on the room generation algorithm, room representation, and solvability verification process.

For information about how generated rooms are rendered, see [Rendering System](#2.3).

## Room Representation

In Gym-Sokoban, rooms are represented as 2D integer arrays (NumPy arrays) where each integer corresponds to a specific element in the Sokoban environment.

| Value | Element Type      | Description                           |
|-------|-------------------|---------------------------------------|
| 0     | Wall              | Fixed boundary that cannot be crossed |
| 1     | Empty Space       | Floor where player and boxes can move |
| 2     | Box Target        | Goal location for boxes               |
| 3     | Box on Target     | Box correctly placed on target        |
| 4     | Box not on Target | Box on regular floor                  |
| 5     | Player            | Player character                      |

The environment actually maintains two separate room arrays:
- `room_structure` (or `room_fixed`): Contains only the immovable elements (walls, floor, targets)
- `room_state`: Contains the current state including movable elements (player, boxes)

Sources: [gym_sokoban/envs/room_utils.py:1-47](), [gym_sokoban/envs/room_utils.py:322-329]()

## Room Generation Process

The room generation process consists of three main steps:

```mermaid
flowchart LR
    Start["generate_room()"] --> A["Room Topology\nGeneration"]
    A --> B["Object\nPlacement"]
    B --> C["Solvability\nVerification"]
    C -->|"Not Solvable"| A
    C -->|"Solvable"| D["Return Valid Room"]
```

Sources: [gym_sokoban/envs/room_utils.py:6-47]()

### Room Topology Generation

The first step creates the basic room structure with walls and floor spaces using a random walk algorithm.

```mermaid
flowchart TD
    Start["room_topology_generation()"] --> A["Initialize empty room\nwith all walls (0s)"]
    A --> B["Select random starting position"]
    B --> C["Begin random walk"]
    
    subgraph "Random Walk Process"
        C --> D["Apply random mask\nat current position"]
        D --> E["Change direction\nwith probability p"]
        E --> F["Move to next position"]
        F -->|"Repeat for\nnum_steps"| D
    end
    
    subgraph "Masks (convert cells to floor)"
        M1["Horizontal\n###\n"]
        M2["Vertical\n#\n#\n#"]
        M3["Corner 1\n##\n #"]
        M4["Corner 2\n##\n##"]
        M5["Corner 3\n ##\n #"]
    end
    
    F --> G["Ensure outer boundary\nremains walls"]
    G --> H["Return room topology"]
```

The algorithm uses a set of masks that are applied at each step of the random walk to create varied structures of floor spaces. Each mask converts specific cells relative to the current position from walls to floors.

Sources: [gym_sokoban/envs/room_utils.py:50-124]()

### Object Placement

After generating the basic room topology, the algorithm places the player(s) and boxes at random positions within the available floor spaces.

```mermaid
flowchart TD
    Start["place_boxes_and_player()"] --> A["Find all floor positions\n(room == 1)"]
    A --> B{{"Enough positions\nfor boxes + player(s)?"}}
    B -->|"No"| C["Raise RuntimeError"]
    B -->|"Yes"| D["Place player at\nrandom floor position"]
    D --> E{{"Second player\nenabled?"}}
    E -->|"Yes"| F["Place second player\nat random position"]
    E -->|"No"| G["Place boxes at\nrandom positions"]
    F --> G
    G --> H["Return completed room"]
```

Sources: [gym_sokoban/envs/room_utils.py:127-166]()

### Solvability Verification

The most complex part of room generation is verifying that the generated puzzle is actually solvable. Gym-Sokoban uses a technique called "reverse playing" to ensure solvability.

```mermaid
flowchart TD
    Start["reverse_playing()"] --> A["Initialize box mapping\n(target → current location)"]
    A --> B["Begin depth-first search"]
    
    subgraph "Depth-First Search"
        B --> C["For each possible action"]
        C --> D["Apply reverse move\n(player moves + box pulls)"]
        D --> E["Calculate box displacement score"]
        E --> F["Update best room if score improved"]
        F --> G{{"TTL > 0 and\nstate unexplored?"}}
        G -->|"Yes"| C
    end
    
    B --> H["Return best room state,\nscore, and box mapping"]
```

In reverse playing:
1. The algorithm starts with boxes on targets
2. It simulates the player moving around and pulling boxes (reverse of pushing)
3. It uses depth-first search to explore possible states
4. It scores states based on box displacement from original targets
5. It selects the state with the highest score as the initial game state

This approach guarantees that the puzzle is solvable, as the player can reach the solution by reversing the steps taken during reverse playing.

Sources: [gym_sokoban/envs/room_utils.py:177-319]()

## Integration with Environment

The room generation process is primarily called during environment initialization and reset.

```mermaid
sequenceDiagram
    participant User as "Agent/User"
    participant Env as "SokobanEnv"
    participant Gen as "generate_room()"
    participant Topo as "room_topology_generation()"
    participant Place as "place_boxes_and_player()"
    participant Verify as "reverse_playing()"
    
    User->>Env: env = gym.make("Sokoban-v0")
    User->>Env: observation = env.reset()
    
    Env->>Gen: generate_room(dim, num_steps, num_boxes)
    Gen->>Topo: room_topology_generation()
    Topo-->>Gen: room
    Gen->>Place: place_boxes_and_player(room, num_boxes)
    Place-->>Gen: room with boxes and player
    Gen->>Verify: reverse_playing(room_state, room_structure)
    Verify-->>Gen: valid room_state, score, box_mapping
    
    alt Room is solvable (score > 0)
        Gen-->>Env: room_structure, room_state, box_mapping
    else Room not solvable
        Gen->>Topo: Try again with new room
    end
    
    Env->>Env: Initialize with generated room
    Env-->>User: Return initial observation
```

When the `reset()` method is called on a Sokoban environment, it attempts to generate a solvable room. If generation fails (produces an unsolvable room), it retries until successful or until it raises an error after multiple failed attempts.

Sources: [gym_sokoban/envs/sokoban_env.py:202-221]()

## Error Handling

The room generation process includes error handling for cases where:
1. There aren't enough floor spaces to place all boxes and players
2. Multiple tries don't produce a solvable room

```mermaid
flowchart TD
    Start["generate_room()"] --> A{{"Try < max_tries?"}}
    A -->|"Yes"| B["Generate room topology"]
    B --> C["Place boxes and player"]
    C --> D["Verify solvability"]
    D --> E{{"Score > 0?"}}
    E -->|"No"| A
    E -->|"Yes"| F["Return valid room"]
    A -->|"No"| G["Raise RuntimeWarning"]
```

Sources: [gym_sokoban/envs/room_utils.py:6-47](), [gym_sokoban/envs/sokoban_env.py:203-213]()

## Design Considerations

The room generation algorithm balances several factors:

1. **Diversity**: Uses random walks with various masks to create diverse room layouts
2. **Difficulty control**: Parameters like `num_gen_steps` and `num_boxes` affect puzzle complexity
3. **Solvability guarantee**: Reverse playing ensures puzzles have at least one solution
4. **Performance**: Depth-first search is limited by time-to-live (TTL) and state exploration limits

For custom room dimensions or complexity, you can adjust the parameters when creating the environment:

```python
env = gym.make('Sokoban-v0', dim_room=(15, 15), num_boxes=5, num_gen_steps=30)
```

Sources: [gym_sokoban/envs/sokoban_env.py:16-28](), [gym_sokoban/envs/room_utils.py:222-223]()

---

# Page: Rendering System

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Human_Playing_Commandline.py](examples/Human_Playing_Commandline.py)
- [gym_sokoban/envs/render_utils.py](gym_sokoban/envs/render_utils.py)
- [gym_sokoban/envs/sokoban_env.py](gym_sokoban/envs/sokoban_env.py)
- [gym_sokoban/envs/sokoban_env_fixed_targets.py](gym_sokoban/envs/sokoban_env_fixed_targets.py)

</details>



## Purpose and Scope

The Rendering System in gym-sokoban provides mechanisms to visualize the Sokoban environment in various formats. This documentation covers the components responsible for converting the internal room state representation into visual outputs, including RGB images and raw arrays. For information about how environments are constructed, see [Core Environment](#2).

Sources: [gym_sokoban/envs/sokoban_env.py:10-14](), [gym_sokoban/envs/sokoban_env.py:223-247]()

## Rendering Modes Overview

The gym-sokoban environment supports multiple rendering modes to accommodate different visualization needs:

| Rendering Mode | Description | Return Type | Display Method |
|----------------|-------------|-------------|----------------|
| `rgb_array` | Standard RGB image | NumPy array | Returned to caller |
| `human` | Standard RGB image | Boolean | Displayed on screen |
| `tiny_rgb_array` | Simplified, smaller RGB representation | NumPy array | Returned to caller |
| `tiny_human` | Simplified, smaller RGB representation | Boolean | Displayed on screen |
| `raw` | Raw state arrays | Tuple of arrays | Returned to caller |

The rendering modes are defined in the `SokobanEnv` class metadata and supported by the rendering implementation.

```mermaid
flowchart TD
    A["render() method"] --> B{"Rendering Mode?"}
    B -->|"human\ntiny_human"| C["get_image()"]
    B -->|"rgb_array\ntiny_rgb_array"| C
    B -->|"raw"| D["Return Raw Arrays"]
    C --> E["Display Image\n(human modes)"]
    C --> F["Return Image\n(array modes)"]
    
    subgraph "Raw Arrays"
        G["walls array"]
        H["goals array"]
        I["boxes array"]
        J["player array"]
    end
    
    D --> G
    D --> H
    D --> I
    D --> J
```

Sources: [gym_sokoban/envs/sokoban_env.py:11-13](), [gym_sokoban/envs/sokoban_env.py:223-247](), [gym_sokoban/envs/sokoban_env.py:296]()

## Rendering Architecture

The rendering system comprises several interconnected components that transform the room state into visual representations:

```mermaid
classDiagram
    class SokobanEnv {
        +room_state
        +room_fixed
        +player_position
        +render(mode, close, scale)
        +get_image(mode, scale)
    }
    
    class FixedTargetsSokobanEnv {
        +box_mapping
        +get_image(mode, scale)
    }
    
    class RenderUtils {
        +room_to_rgb(room, room_structure)
        +room_to_tiny_world_rgb(room, room_structure, scale)
        +room_to_rgb_FT(room, box_mapping, room_structure)
        +room_to_tiny_world_rgb_FT(room, box_mapping, room_structure, scale)
    }
    
    class ImageResources {
        +wall.png
        +floor.png
        +box.png
        +box_target.png
        +box_on_target.png
        +player.png
        +player_on_target.png
    }
    
    SokobanEnv --> RenderUtils : uses
    FixedTargetsSokobanEnv --|> SokobanEnv : extends
    FixedTargetsSokobanEnv --> RenderUtils : uses FT versions
    RenderUtils --> ImageResources : loads for standard rendering
```

Sources: [gym_sokoban/envs/sokoban_env.py:223-256](), [gym_sokoban/envs/sokoban_env_fixed_targets.py:21-28](), [gym_sokoban/envs/render_utils.py:6-87]()

## Rendering Process

### Standard Rendering Flow

1. The environment's `render()` method is called with a specified mode
2. The method delegates to `get_image()` to generate the appropriate visual representation
3. Depending on the mode, the image is either returned or displayed using a viewer
4. For `raw` mode, the state is converted to separate arrays representing walls, goals, boxes, and player positions

```mermaid
sequenceDiagram
    participant User as "User/Agent"
    participant Env as "SokobanEnv"
    participant GetImg as "get_image()"
    participant RenderUtils as "render_utils"
    participant Viewer as "SimpleImageViewer"
    
    User->>Env: render(mode)
    Env->>GetImg: get_image(mode, scale)
    
    alt mode starts with 'tiny_'
        GetImg->>RenderUtils: room_to_tiny_world_rgb(room_state, room_fixed, scale)
    else standard rendering
        GetImg->>RenderUtils: room_to_rgb(room_state, room_fixed)
    end
    
    RenderUtils-->>GetImg: Return RGB image
    GetImg-->>Env: Return image
    
    alt mode contains 'human'
        Env->>Viewer: imshow(image)
        Viewer-->>Env: Return isopen status
        Env-->>User: Return viewer.isopen
    else mode contains 'rgb_array'
        Env-->>User: Return image
    else mode is 'raw'
        Env-->>User: Return (walls, goals, boxes, player)
    end
```

Sources: [gym_sokoban/envs/sokoban_env.py:223-256](), [examples/Human_Playing_Commandline.py:68]()

### Image Generation

The rendering system provides two main approaches for generating visual representations:

1. **Standard RGB Rendering**: Uses pre-loaded PNG images for each element (16×16 pixels each)
2. **Tiny World Rendering**: Uses simple color blocks for a more compact representation

#### Standard RGB Rendering Process

1. Loads image files for each element (wall, floor, box, etc.)
2. Creates an empty RGB array with dimensions (room_height×16, room_width×16, 3)
3. For each cell in the room:
   - Determines the appropriate surface based on room state
   - Places the corresponding 16×16 image in the RGB array
4. Returns the complete RGB image

#### Tiny World Rendering Process

1. Defines RGB color values for each element type
2. Creates an empty RGB array with dimensions (room_height×scale, room_width×scale, 3)
3. For each cell in the room:
   - Determines the appropriate color based on room state
   - Fills the corresponding area in the RGB array with that color
4. Returns the compact RGB image

Sources: [gym_sokoban/envs/render_utils.py:6-87]()

## Fixed Targets Rendering

The Fixed Targets variation of Sokoban uses specialized rendering functions that visualize box-target mappings:

1. `room_to_rgb_FT`: Extended version of standard rendering that distinguishes between different boxes and targets
2. `room_to_tiny_world_rgb_FT`: Extended version of tiny rendering that uses different colors for each box-target pair

The key difference is the handling of the `box_mapping` parameter, which maps specific boxes to their designated targets.

```mermaid
flowchart TD
    A["FixedTargetsSokobanEnv.get_image()"] --> B{"Mode starts with 'tiny_'?"}
    B -->|"Yes"| C["room_to_tiny_world_rgb_FT()"]
    B -->|"No"| D["room_to_rgb_FT()"]
    
    C --> E["For each box/target:"]
    D --> E
    
    E --> F["Determine box ID from box_mapping"]
    F --> G["Select appropriate color/image based on\nbox ID and situation (target/on_target/etc)"]
    G --> H["Place in final image"]
```

Sources: [gym_sokoban/envs/sokoban_env_fixed_targets.py:21-28](), [gym_sokoban/envs/render_utils.py:89-274]()

## Raw Mode Rendering

The `raw` rendering mode provides direct access to the environment state as numeric arrays rather than visual representations:

| Array | Description | Data Type |
|-------|-------------|-----------|
| `arr_walls` | Binary array where 1 indicates walls | np.int8 |
| `arr_goals` | Binary array where 1 indicates target positions | np.int8 |
| `arr_boxes` | Binary array where 1 indicates box positions | np.int8 |
| `arr_player` | Binary array where 1 indicates player position | np.int8 |

This mode is particularly useful for agents that prefer to work with the state representation directly rather than processing visual input.

Sources: [gym_sokoban/envs/sokoban_env.py:238-244]()

## Integration with Environment Loop

The rendering system is integrated into the environment's main interaction loop:

1. During `reset()`, rendering generates the initial observation
2. Within `step()`, rendering converts the updated state to an observation
3. Both methods use the specified observation mode to determine rendering format

```mermaid
flowchart TB
    A["Environment Interaction"] --> B["env.reset()"]
    A --> C["env.step(action)"]
    
    B --> D["Generate room, place player and boxes"]
    D --> E["room_state, room_fixed initialized"]
    E --> F["render(render_mode)"]
    F --> G["Return initial observation"]
    
    C --> H["Update room_state based on action"]
    H --> I["Calculate rewards"]
    I --> J["Check if done"]
    J --> K["render(observation_mode)"]
    K --> L["Return observation, reward, done, info"]
```

Sources: [gym_sokoban/envs/sokoban_env.py:55-92](), [gym_sokoban/envs/sokoban_env.py:202-221]()

## Usage in Human Play Mode

The Human Playing example demonstrates how the rendering system enables human interaction with the environment:

1. Environment is created and reset
2. In each step:
   - The environment is rendered using the specified mode
   - The user selects an action
   - The environment updates and renders again
3. Optionally, images from each step can be saved and compiled into GIFs

This process showcases the dual role of the rendering system: providing visual feedback for human players and generating observations for learning agents.

Sources: [examples/Human_Playing_Commandline.py:62-92]()

## Customization and Extension

The rendering system can be customized through:

1. **Scale parameter**: Adjusts the size of the tiny world rendering (default is 1)
2. **Specialized rendering functions**: Environment variations (like FixedTargetsSokobanEnv) can override `get_image()`
3. **Image resources**: The standard rendering functions load images from the 'surface' directory

To create new rendering modes or visualizations, developers can extend:
- The `get_image()` method in environment classes
- The utility functions in `render_utils.py`

Sources: [gym_sokoban/envs/sokoban_env.py:249-256](), [gym_sokoban/envs/sokoban_env_fixed_targets.py:21-28]()

---

# Page: Environment Variations

# Environment Variations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/rooms/Sokoban-Fixed-Targets-Example.png](docs/rooms/Sokoban-Fixed-Targets-Example.png)
- [docs/variations/Boxoban.md](docs/variations/Boxoban.md)
- [docs/variations/README.md](docs/variations/README.md)
- [gym_sokoban/envs/available_envs.json](gym_sokoban/envs/available_envs.json)
- [gym_sokoban/envs/sokoban_env_variations.py](gym_sokoban/envs/sokoban_env_variations.py)

</details>



## Purpose and Scope

This document describes the various environment variations implemented in the gym-sokoban package. These variations modify the standard Sokoban rules to create different learning challenges with varying difficulty levels for reinforcement learning research. Each variation maintains the core Sokoban mechanics while introducing specific rule changes that affect gameplay dynamics.

For information about the base Sokoban environment, see [Core Environment](#2). For details on rendering and observation spaces, see [Rendering System](#2.3).

## Variation Architecture

The gym-sokoban package implements four main variations of the Sokoban puzzle:

1. **Fixed Targets**: Boxes must be pushed to specific matching color targets
2. **Push & Pull**: Player can both push and pull boxes
3. **Two Player**: Two players can interact with the environment
4. **Boxoban**: Uses pre-generated levels from DeepMind

Each variation inherits from the base `SokobanEnv` class and extends it with specialized functionality.

### Class Hierarchy

```mermaid
classDiagram
    class "SokobanEnv" {
        +step(action)
        +reset()
        +render(mode)
        +_calc_reward()
        +_check_if_done()
    }
    
    class "FixedTargetsSokobanEnv" {
        +boxes_are_on_target
        -_calc_reward()
        -_update_box_mapping()
        -_check_if_all_boxes_on_target()
    }
    
    class "PushAndPullSokobanEnv" {
        +step(action, observation_mode)
        -_pull(action)
    }
    
    class "TwoPlayerSokobanEnv" {
        +player_positions
        +step(action, observation_mode)
        +reset(render_mode, second_player)
    }
    
    class "BoxobanEnv" {
        +reset()
        -select_room()
        -generate_room(select_map)
    }
    
    "SokobanEnv" <|-- "FixedTargetsSokobanEnv"
    "SokobanEnv" <|-- "PushAndPullSokobanEnv"
    "SokobanEnv" <|-- "TwoPlayerSokobanEnv"
    "SokobanEnv" <|-- "BoxobanEnv"
```

Sources: [gym_sokoban/envs/sokoban_env_variations.py:1-5]()

## Variation Details

### Fixed Targets Variation

The Fixed Targets variation increases the difficulty of standard Sokoban by requiring each box to be pushed onto a specific target of the same color, rather than any available target.

**Key Characteristics:**
- Each box can only be placed on a matching color target
- Boxes on non-matching targets don't count toward completion
- Requires more strategic planning to solve puzzles

```mermaid
flowchart TD
    subgraph "FixedTargetsSokobanEnv"
        BoxMapping["Box-Target Mapping"]
        FixedTargetsReward["Modified Reward Function"]
        TargetCheck["Color-Matching Check"]
    end

    Action["Take Action"] --> UpdateState["Update Room State"]
    UpdateState --> BoxMapping
    BoxMapping --> TargetCheck
    TargetCheck --> FixedTargetsReward
    FixedTargetsReward --> Done["Check if Done"]
```

**Available Configurations:**

| Environment ID | Room Size | Number of Boxes |
|----------------|-----------|-----------------|
| FixedTarget-Sokoban-v0 | 10x10 | 3 |
| FixedTarget-Sokoban-v1 | 10x10 | 4 |
| FixedTarget-Sokoban-v2 | 7x7 | 2 |
| FixedTarget-Sokoban-v3 | 7x7 | 3 |

Sources: [README.md:153-154](), [gym_sokoban/envs/sokoban_env_variations.py:115-168](), [gym_sokoban/envs/available_envs.json:39-53]()

### Push & Pull Variation

The Push & Pull variation simplifies the standard Sokoban by allowing the player to both push and pull boxes. This eliminates irreversible moves, making the environment easier for learning algorithms.

**Key Characteristics:**
- Player can pull boxes in addition to pushing them
- Significantly reduces the risk of unsolvable states
- Provides a more forgiving environment for initial reinforcement learning experiments

```mermaid
flowchart TD
    subgraph "PushAndPullSokobanEnv"
        PullMechanic["Pull Mechanic"]
        ModifiedStep["Extended Step Function"]
    end

    Action["Take Action"] --> ActionType{"Action Type?"}
    ActionType -->|"Push (1-4)"| PushAction["Execute Push"]
    ActionType -->|"Pull (5-8)"| PullMechanic
    ActionType -->|"Move (5-8) without box behind"| MoveAction["Execute Move"]
    PushAction --> UpdateState["Update State"]
    PullMechanic --> UpdateState
    MoveAction --> UpdateState
```

**Available Configurations:**

| Environment ID | Room Size | Number of Boxes |
|----------------|-----------|-----------------|
| PushAndPull-Sokoban-v0 | 10x10 | 3 |
| PushAndPull-Sokoban-v1 | 10x10 | 4 |
| PushAndPull-Sokoban-v2 | 7x7 | 2 |
| PushAndPull-Sokoban-v3 | 7x7 | 3 |
| PushAndPull-Sokoban-v4 | 13x11 | 4 |
| PushAndPull-Sokoban-v5 | 13x11 | 5 |

Sources: [README.md:156](), [gym_sokoban/envs/sokoban_env_variations.py:171-252](), [gym_sokoban/envs/available_envs.json:55-77]()

### Two Player Variation

The Two Player variation increases difficulty by introducing two players that can be controlled in the environment. This adds strategic complexity as the agent must coordinate the actions of both players.

**Key Characteristics:**
- Two players exist in the same room
- In each step, one player can be moved
- No enforced turn order between players
- Player coordination required for efficient solutions

```mermaid
flowchart TD
    subgraph "TwoPlayerSokobanEnv"
        PlayerPositions["Track Multiple Player Positions"]
        PlayerSelection["Player Selection"]
        ExtendedReset["Modified Reset"]
    end

    Action["Take Action"] --> PlayerSelection
    PlayerSelection --> SelectedPlayer["Selected Player"]
    SelectedPlayer --> ExecuteAction["Execute Action"]
    ExecuteAction --> UpdateState["Update Room State"]
    Reset["Environment Reset"] --> ExtendedReset
    ExtendedReset --> PlacePlayers["Place Both Players"]
```

**Available Configurations:**

| Environment ID | Room Size | Number of Boxes |
|----------------|-----------|-----------------|
| TwoPlayer-Sokoban-v0 | 7x7 | 2 |
| TwoPlayer-Sokoban-v1 | 7x7 | 3 |
| TwoPlayer-Sokoban-v2 | 10x10 | 3 |
| TwoPlayer-Sokoban-v3 | 10x10 | 4 |
| TwoPlayer-Sokoban-v4 | 13x11 | 3 |
| TwoPlayer-Sokoban-v5 | 13x11 | 4 |

Sources: [README.md:154-155](), [gym_sokoban/envs/sokoban_env_variations.py:255-331](), [gym_sokoban/envs/available_envs.json:79-101]()

### Boxoban Variation

The Boxoban variation uses pre-generated puzzles from DeepMind's boxoban-levels repository instead of randomly generating new puzzles. This allows for standardized training, validation, and testing scenarios.

**Key Characteristics:**
- Uses pre-generated levels rather than procedurally generated ones
- Levels are downloaded and cached locally on first use
- Divided into training, validation, and test sets
- Includes different difficulty levels: "unfiltered" and "medium"

```mermaid
flowchart TD
    subgraph "BoxobanEnv"
        LevelSelection["Level Selection"]
        CacheMechanism["Level Caching System"]
        DifficultySettings["Difficulty Settings"]
    end

    Reset["Environment Reset"] --> CacheMechanism
    CacheMechanism -->|"First Run"| DownloadLevels["Download Levels"]
    CacheMechanism -->|"Cache Available"| LoadCache["Load from Cache"]
    DownloadLevels --> StoreLevels["Store in .sokoban_cache"]
    StoreLevels --> LevelSelection
    LoadCache --> LevelSelection
    LevelSelection --> DifficultySettings
    DifficultySettings --> SplitSelection["Select from Train/Val/Test"]
    SplitSelection --> InitializeRoom["Initialize Room"]
```

**Available Configurations:**

| Environment ID | Difficulty | Dataset Split |
|----------------|------------|---------------|
| Boxoban-Train-v0 | unfiltered | train |
| Boxoban-Test-v0 | unfiltered | test |
| Boxoban-Val-v0 | unfiltered | valid |
| Boxoban-Train-v1 | medium | train |
| Boxoban-Val-v1 | medium | valid |

Sources: [docs/variations/Boxoban.md:1-36](), [gym_sokoban/envs/sokoban_env_variations.py:333-390](), [gym_sokoban/envs/available_envs.json:103-121]()

## Environment Registration

All environment variations are registered with OpenAI Gym through the `available_envs.json` file. This allows users to instantiate any variation using the standard `gym.make()` API.

```mermaid
flowchart TD
    subgraph "Environment Registration"
        EnvJSON["available_envs.json"]
        RegisterEnv["Gym Registration"]
        EnvID["Environment IDs"]
    end
    
    EnvJSON --> RegisterEnv
    RegisterEnv --> EnvID
    EnvID --> User["User/Agent"]
    User -->|"gym.make('VariationName-vX')"| Instance["Environment Instance"]
```

Sources: [gym_sokoban/envs/available_envs.json:1-122]()

## Environment Configuration Summary

The table below summarizes all available environment variations and their key parameters:

| Category | Environment IDs | Room Sizes | Box Count | Special Features |
|----------|----------------|------------|-----------|------------------|
| Standard | Sokoban-v0, v1, v2, small-v0, small-v1, large-v0, large-v1, large-v2, huge-v0 | 7x7 to 13x13 | 2-5 | Basic Sokoban rules |
| Fixed Targets | FixedTarget-Sokoban-v0, v1, v2, v3 | 7x7, 10x10 | 2-4 | Color-matched targets |
| Push & Pull | PushAndPull-Sokoban-v0 to v5 | 7x7, 10x10, 13x11 | 2-5 | Can pull boxes |
| Two Player | TwoPlayer-Sokoban-v0 to v5 | 7x7, 10x10, 13x11 | 2-4 | Two controllable players |
| Boxoban | Boxoban-Train/Test/Val-v0, Train/Val-v1 | 10x10 | 4 | Pre-generated levels |

Sources: [README.md:150-156](), [gym_sokoban/envs/sokoban_env_variations.py:8-390](), [gym_sokoban/envs/available_envs.json:1-122]()

## Usage Example

To use any of the environment variations, instantiate them using `gym.make()` with the appropriate environment ID:

```python
import gym
import gym_sokoban

# Standard Sokoban
env = gym.make('Sokoban-v0')

# Fixed Targets variation
fixed_targets_env = gym.make('FixedTarget-Sokoban-v1')

# Push & Pull variation
push_pull_env = gym.make('PushAndPull-Sokoban-v3')

# Two Player variation
two_player_env = gym.make('TwoPlayer-Sokoban-v2')

# Boxoban variation
boxoban_env = gym.make('Boxoban-Train-v0')
```

For more detailed examples of how to use these environments, see [Examples & Usage](#4).

---

# Page: Fixed Targets

# Fixed Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/variations/FixedTargets.md](docs/variations/FixedTargets.md)
- [gym_sokoban/envs/render_utils.py](gym_sokoban/envs/render_utils.py)
- [gym_sokoban/envs/sokoban_env_fixed_targets.py](gym_sokoban/envs/sokoban_env_fixed_targets.py)

</details>



This documentation page covers the Fixed Targets variation of the Sokoban environment, where boxes must be placed on specific matching targets instead of any target. This variation introduces a more challenging puzzle that requires strategic planning to match each box with its corresponding target. For information about other environment variations, see [Environment Variations](#3).

## 1. Overview

The Fixed Targets variation modifies the standard Sokoban environment by:

1. Color-coding boxes and targets to indicate which boxes must go on which targets
2. Only rewarding players when a box is placed on its correct matching target
3. Only considering the puzzle solved when all boxes are on their specific targets

This creates a more complex puzzle environment where the agent must learn not just to place boxes on targets, but to match the correct boxes with the correct targets.

```mermaid
graph TD
    subgraph "FixedTargetsSokoban Environment"
        A["Player"] -- "pushes" --> B["Box 1"]
        A -- "pushes" --> C["Box 2"]
        A -- "pushes" --> D["Box 3"]
        B -. "must match" .-> E["Target 1"]
        C -. "must match" .-> F["Target 2"]
        D -. "must match" .-> G["Target 3"]
    end
```

Sources: [gym_sokoban/envs/sokoban_env_fixed_targets.py:1-72](), [docs/variations/FixedTargets.md:1-26]()

## 2. Implementation Details

The Fixed Targets variation is implemented through the `FixedTargetsSokobanEnv` class which extends the base `SokobanEnv`. This class adds functionality to track box-target matching and modifies the reward calculation and termination conditions.

### 2.1 Class Structure

```mermaid
classDiagram
    class SokobanEnv {
        +room_state
        +room_fixed
        +box_mapping
        +step(action)
        +reset()
        +render()
    }
    
    class FixedTargetsSokobanEnv {
        +boxes_are_on_target
        -_calc_reward()
        -_update_box_mapping()
        -_check_if_all_boxes_on_target()
    }
    
    SokobanEnv <|-- FixedTargetsSokobanEnv
```

Sources: [gym_sokoban/envs/sokoban_env_fixed_targets.py:6-20]()

### 2.2 Box-Target Tracking

The `FixedTargetsSokobanEnv` class tracks whether each box is on its correct target using the `boxes_are_on_target` array, where each element corresponds to a box's current state:

```python
self.boxes_are_on_target = [False] * num_boxes
```

The class uses a `box_mapping` dictionary to maintain the relationship between targets (keys) and box positions (values). A box is considered to be on its correct target when its position matches the corresponding target position (i.e., when the key equals the value for that entry).

Sources: [gym_sokoban/envs/sokoban_env_fixed_targets.py:17](), [gym_sokoban/envs/sokoban_env_fixed_targets.py:60-64]()

### 2.3 Reward Mechanism

The reward calculation is modified to only provide positive rewards when a box is placed on its specific target, and penalties when a box is removed from its correct target:

```mermaid
flowchart TB
    Start("_calc_reward()") --> A["Apply step penalty"]
    A --> B["For each box check"]
    B --> C{"Was box on target\nbefore move?"}
    C -->|"Yes"| D{"Is box still\non target?"}
    C -->|"No"| E{"Is box now\non target?"}
    D -->|"No"| F["Apply penalty for\nbox off target"]
    D -->|"Yes"| G["No change in reward"]
    E -->|"Yes"| H["Apply reward for\nbox on target"]
    E -->|"No"| G
    F --> End
    G --> End
    H --> End
    End("Update boxes_are_on_target")
```

The key steps in reward calculation are:

1. Apply a small penalty for each step to encourage shorter solutions
2. For each box, check if its state (on correct target or not) has changed
3. Apply rewards or penalties based on state changes:
   - Penalty for moving a box off its target
   - Reward for placing a box on its correct target
   - No additional reward/penalty if the state remains the same

Sources: [gym_sokoban/envs/sokoban_env_fixed_targets.py:36-58]()

### 2.4 Termination Condition

The puzzle is only considered solved when all boxes are on their specific targets, which is checked by the `_check_if_all_boxes_on_target` method:

```python
def _check_if_all_boxes_on_target(self):
    for key in self.box_mapping.keys():
        if not key == self.box_mapping[key]:
            return False
    return True
```

This method iterates through each box-target pair and checks if the box position matches its target position.

Sources: [gym_sokoban/envs/sokoban_env_fixed_targets.py:66-72]()

## 3. Rendering System

The Fixed Targets variation uses specialized rendering functions to visually distinguish between different box-target pairs through color coding.

### 3.1 Rendering Functions

Two key rendering functions are used:

1. `room_to_rgb_FT` - Creates a standard RGB image of the room with color-coded boxes and targets
2. `room_to_tiny_world_rgb_FT` - Creates a simplified RGB representation with color-coded boxes and targets

```mermaid
flowchart TD
    A["get_image(mode, scale)"] --> B{"mode.startsWith('tiny_')?"}
    B -->|"Yes"| C["room_to_tiny_world_rgb_FT"]
    B -->|"No"| D["room_to_rgb_FT"]
    C --> E["Return RGB image"]
    D --> E
```

Sources: [gym_sokoban/envs/sokoban_env_fixed_targets.py:21-28](), [gym_sokoban/envs/render_utils.py:89-176](), [gym_sokoban/envs/render_utils.py:178-274]()

### 3.2 Visual Representation

The rendering system uses different colors to visually represent the box-target matches:

```mermaid
graph TD
    subgraph "Box-Target Visual Representation"
        A["Box 0 (Blue)"] -.- E["Target 0 (Blue)"]
        B["Box 1 (Purple)"] -.- F["Target 1 (Purple)"]
        C["Box 2 (Red)"] -.- G["Target 2 (Red)"]
        D["Box 3 (Orange)"] -.- H["Target 3 (Orange)"]
    end
    subgraph "Box States"
        I["Box on correct target"]
        J["Box on wrong target"]
        K["Box not on any target"]
    end
```

The rendering system applies different colors based on:
1. The box/target ID (0-3, supporting up to 4 different box-target pairs)
2. The situation (target, box, box on correct target, box on wrong target)

Sources: [gym_sokoban/envs/render_utils.py:149-175](), [gym_sokoban/envs/render_utils.py:213-274]()

## 4. Available Configurations

The Fixed Targets variation comes with multiple predefined environment configurations:

| Room ID | Grid Size | Pixels | Boxes | Max Steps |
|---------|-----------|--------|-------|-----------|
| FixedTarget-Sokoban-v0 | 10x10 | 160x160 | 3 | 120 |
| FixedTarget-Sokoban-v1 | 10x10 | 160x160 | 4 | 120 |
| FixedTarget-Sokoban-v2 | 7x7 | 112x112 | 2 | 120 |
| FixedTarget-Sokoban-v3 | 7x7 | 112x112 | 3 | 120 |

The environments differ primarily in grid size and number of boxes, which affects the puzzle complexity.

Sources: [docs/variations/FixedTargets.md:18-26](), [gym_sokoban/envs/sokoban_env_fixed_targets.py:8-14]()

## 5. Usage Example

To use the Fixed Targets environment, you can create an instance through the OpenAI Gym interface:

```python
import gym
import gym_sokoban

# Create a Fixed Target Sokoban environment
env = gym.make('FixedTarget-Sokoban-v0')

# Reset the environment to get the initial state
observation = env.reset()

# Example loop
done = False
while not done:
    # Take a random action
    action = env.action_space.sample() 
    
    # Step the environment
    observation, reward, done, info = env.step(action)
    
    # Render the environment
    env.render(mode='human')
```

Sources: [gym_sokoban/envs/sokoban_env_fixed_targets.py:30-34]()

## 6. Technical Considerations

1. **Initialization**: The `FixedTargetsSokobanEnv` initializes with the same parameters as the base environment plus the `boxes_are_on_target` array.

2. **Box Mapping Updates**: When a box is moved, the `_update_box_mapping` method is called to update the box position in the mapping dictionary.

3. **Reward Structure**: The reward system encourages placing boxes on their specific targets and discourages moving boxes off targets:
   - Small penalty for each step (`penalty_for_step`)
   - Penalty for pushing a box off its target (`penalty_box_off_target`)
   - Reward for pushing a box onto its target (`reward_box_on_target`)

4. **Observation Space**: The observation space is a Box with shape (height, width, 3) and values ranging from 0 to 255, representing an RGB image of the environment.

Sources: [gym_sokoban/envs/sokoban_env_fixed_targets.py:8-19](), [gym_sokoban/envs/sokoban_env_fixed_targets.py:36-58]()

---

# Page: Push & Pull

# Push & Pull

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Animations/pushAndPull_solved_0.gif](docs/Animations/pushAndPull_solved_0.gif)
- [docs/Animations/pushAndPull_solved_1.gif](docs/Animations/pushAndPull_solved_1.gif)
- [docs/Animations/pushAndPull_solved_2.gif](docs/Animations/pushAndPull_solved_2.gif)
- [docs/variations/PushAndPull.md](docs/variations/PushAndPull.md)
- [gym_sokoban/envs/boxoban_env.py](gym_sokoban/envs/boxoban_env.py)
- [gym_sokoban/envs/sokoban_env_pull.py](gym_sokoban/envs/sokoban_env_pull.py)

</details>



The Push & Pull environment is a variation of the Sokoban environment in the gym-sokoban package that extends the standard gameplay mechanics. In addition to pushing boxes, players can also pull boxes, creating additional strategic possibilities and making the environment more complex and flexible for reinforcement learning agents. For information about other environment variations, see [Environment Variations](#3).

## 1. Overview

In standard Sokoban, the player can only push boxes forward, which can lead to unsolvable states if boxes are pushed against walls or into corners. The Push & Pull variation adds the ability to pull boxes, making previously unsolvable situations potentially solvable and creating a more complex action space for agents to master.

Sources:
- [docs/variations/PushAndPull.md:8-11]()

## 2. Class Structure

The Push & Pull environment is implemented as the `PushAndPullSokobanEnv` class, which inherits from the standard `SokobanEnv` class.

### Class Inheritance Diagram

```mermaid
classDiagram
    class SokobanEnv {
        +room_state
        +room_fixed
        +player_position
        +step(action, observation_mode)
        +reset(second_player, render_mode)
        +render(mode, close, scale)
        -_push(action)
        -_move(action)
        -_calc_reward()
        -_check_if_done()
    }
    
    class PushAndPullSokobanEnv {
        +ACTION_LOOKUP
        +step(action, observation_mode)
        -_pull(action)
    }
    
    SokobanEnv <|-- PushAndPullSokobanEnv
```

The `PushAndPullSokobanEnv` class inherits most of its functionality from the base `SokobanEnv` class, but overrides the `step` method to handle the additional pull actions and adds a new `_pull` method to implement the pulling logic.

Sources:
- [gym_sokoban/envs/sokoban_env_pull.py:6-21]()

## 3. Action Space

The Push & Pull environment features an expanded action space with 13 actions (compared to 8 in the standard environment):

| Action ID | Action Description |
| --------- | ------------------ |
| 0 | No Operation |
| 1 | Push Up |
| 2 | Push Down |
| 3 | Push Left |
| 4 | Push Right |
| 5 | Move Up |
| 6 | Move Down |
| 7 | Move Left |
| 8 | Move Right |
| 9 | Pull Up |
| 10 | Pull Down |
| 11 | Pull Left |
| 12 | Pull Right |

These actions are defined in the `ACTION_LOOKUP` dictionary at [gym_sokoban/envs/sokoban_env_pull.py:102-116]().

Sources:
- [gym_sokoban/envs/sokoban_env_pull.py:102-116]()
- [docs/variations/PushAndPull.md:13-28]()

## 4. Action Flow

When an agent takes an action in the Push & Pull environment, the action is processed according to its ID value in the `step` method:

### Action Processing Diagram

```mermaid
flowchart TB
    AgentStep["Agent calls step(action)"] --> ActionCheck{"Check action type in step()"}
    ActionCheck -->|"action < 5"| Push["_push(action)"]
    ActionCheck -->|"5 <= action < 9"| Move["_move(action)"]
    ActionCheck -->|"action >= 9"| Pull["_pull(action)"]
    
    Push --> UpdateState["Update room_state"]
    Move --> UpdateState
    Pull --> UpdateState
    
    UpdateState --> CalcReward["_calc_reward()"]
    CalcReward --> CheckDone["_check_if_done()"]
    CheckDone --> Render["render(observation_mode)"]
    Render --> ReturnValues["Return tuple"]
```

The `step` method first determines the type of action based on its ID:
- If `action < 5`, it calls the `_push` method (inherited from `SokobanEnv`)
- If `5 <= action < 9`, it calls the `_move` method (inherited from `SokobanEnv`)
- If `action >= 9`, it calls the new `_pull` method

After updating the game state, it calculates the reward, checks if the episode is done, renders the observation, and returns the result tuple.

Sources:
- [gym_sokoban/envs/sokoban_env_pull.py:22-60]()

## 5. Pull Mechanism

The `_pull` method implements the logic for pulling boxes:

### Pull Method Flow Diagram

```mermaid
flowchart TD
    PullStart["_pull(action)"] --> CalcPositions["Calculate positions"]
    
    CalcPositions --> CheckNewPos{"Check if new position
    is empty or a target"}
    
    CheckNewPos -->|"Yes"| MovePlayerTo["Move player to new position"]
    
    CheckNewPos -->|"No"| ReturnFalseStatus["Return (False, False)"]
    
    MovePlayerTo --> BoxBehindPlayer{"Is there a box
    behind the player?"}
    
    BoxBehindPlayer -->|"Yes"| MoveBoxTo["Move box to player's old position"]
    
    BoxBehindPlayer -->|"No"| ReturnTrueFalseStatus["Return (True, False)"]
    
    MoveBoxTo --> ReturnTrueTrueStatus["Return (True, True)"]
```

The specific logic for pulling boxes is implemented in the `_pull` method at [gym_sokoban/envs/sokoban_env_pull.py:62-93]():

1. Calculate the position changes based on the action using `CHANGE_COORDINATES[(action - 1) % 4]`
2. Check if the new player position is valid (contains `1` or `2` in `room_state`, representing empty field or empty box target)
3. If valid, move the player to the new position and update `room_state`
4. Check if there's a box behind the player (contains `3` or `4` in `room_state`, representing box or box on target)
5. If there is, determine the box type and move the box to the player's previous position
6. Return a tuple of boolean values: whether the player moved and whether a box was moved

Sources:
- [gym_sokoban/envs/sokoban_env_pull.py:62-93]()

## 6. Room Configurations

The Push & Pull environment is available in the following configurations:

| Environment ID | Grid Size | Pixel Size | Boxes |
| -------------- | --------- | ---------- | ----- |
| PushAndPull-Sokoban-v0 | 10x10 | 160x160 | 3 |
| PushAndPull-Sokoban-v1 | 10x10 | 160x160 | 4 |
| PushAndPull-Sokoban-v2 | 7x7 | 112x112 | 2 |
| PushAndPull-Sokoban-v3 | 7x7 | 112x112 | 3 |
| PushAndPull-Sokoban-v4 | 13x11 | 208x176 | 4 |
| PushAndPull-Sokoban-v5 | 13x11 | 208x176 | 5 |

These configurations vary in grid size and number of boxes, offering a range of difficulty levels.

Sources:
- [docs/variations/PushAndPull.md:32-42]()

## 7. Examples

Here are some examples of the Push & Pull environment in action:

![Game 1](/docs/Animations/pushAndPull_solved_0.gif?raw=true)
![Game 2](/docs/Animations/pushAndPull_solved_1.gif?raw=true)
![Game 3](/docs/Animations/pushAndPull_solved_2.gif?raw=true)

Sources:
- [docs/variations/PushAndPull.md:3-5]()
- [docs/Animations/pushAndPull_solved_2.gif]()

---

# Page: Two Player

# Two Player

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/variations/TwoPlayer.md](docs/variations/TwoPlayer.md)
- [gym_sokoban/envs/sokoban_env_two_player.py](gym_sokoban/envs/sokoban_env_two_player.py)

</details>



## Purpose and Overview

This page documents the Two Player environment variation within the gym-sokoban framework. The Two Player environment extends the base Sokoban environment by introducing a second player character, allowing for more complex problem-solving scenarios. This variation maintains the core Sokoban mechanics while enabling actions to be performed by either of two distinct player avatars within the same puzzle environment.

Sources: [gym_sokoban/envs/sokoban_env_two_player.py:8-9](), [docs/variations/TwoPlayer.md:8-9]()

## Architecture

The Two Player environment is implemented through the `TwoPlayerSokobanEnv` class, which inherits from the base `SokobanEnv` class. This inheritance allows it to maintain the core functionality while extending it to support the second player.

```mermaid
classDiagram
    class "SokobanEnv" {
        +room_state
        +room_fixed
        +player_position
        +step(action)
        +reset()
        +_push(action)
        +_move(action)
    }
    
    class "TwoPlayerSokobanEnv" {
        +player_positions: dict
        +step(action, observation_mode)
        +reset(render_mode, second_player)
        +get_image(mode, scale)
    }
    
    SokobanEnv <|-- TwoPlayerSokobanEnv
```

**Key Component Relationships in Two Player Environment**

Sources: [gym_sokoban/envs/sokoban_env_two_player.py:8-16]()

## Implementation Details

### Initialization and State Management

The `TwoPlayerSokobanEnv` class initializes with similar parameters as the base environment but maintains additional state information for both players. Instead of a single player position, it tracks a dictionary of player positions.

```mermaid
flowchart TD
    subgraph "TwoPlayerSokobanEnv Initialization"
        Init["__init__(dim_room, max_steps, num_boxes, num_gen_steps)"] --> ParentInit["Call SokobanEnv.__init__"]
        ParentInit --> SetupPlayers["Initialize player_positions dictionary"]
        SetupPlayers --> ResetEnv["Call reset() with second_player=True"]
    end
```

Sources: [gym_sokoban/envs/sokoban_env_two_player.py:10-24]()

### Action Space

The Two Player environment significantly expands the action space to accommodate both players. The action space includes:

- Action `0`: No operation (NOOP)
- Actions `1-8`: Actions for Player 1 (green avatar)
- Actions `9-16`: Actions for Player 2 (blue avatar)

Each player has the same set of possible actions, which include pushing boxes in four directions and moving without pushing in four directions.

| Action Type | Player 1 Action IDs | Player 2 Action IDs |
|-------------|---------------------|---------------------|
| No Operation | 0 | - |
| Push Up | 1 | 9 |
| Push Down | 2 | 10 |
| Push Left | 3 | 11 |
| Push Right | 4 | 12 |
| Move Up | 5 | 13 |
| Move Down | 6 | 14 |
| Move Left | 7 | 15 |
| Move Right | 8 | 16 |

Sources: [gym_sokoban/envs/sokoban_env_two_player.py:104-122](), [docs/variations/TwoPlayer.md:13-29]()

### Step Function and Action Processing

The step function in the Two Player environment determines which player should be active based on the action number and then processes the movement or pushing action accordingly.

```mermaid
flowchart TD
    subgraph "Step Function Flow"
        Step["step(action, observation_mode)"] --> ValidateAction["Validate action is in ACTION_LOOKUP"]
        ValidateAction --> DeterminePlayer["Determine active player\n0 for actions 1-8\n1 for actions 9-16"]
        DeterminePlayer --> SetPosition["Set player_position to active player's position"]
        SetPosition --> ProcessAction["Process player action:\n- Push (actions 1-4, 9-12)\n- Move (actions 5-8, 13-16)\n- NOOP (action 0)"]
        ProcessAction --> UpdatePosition["Update player_positions dictionary"]
        UpdatePosition --> CalcReward["Calculate reward"]
        CalcReward --> CheckDone["Check if done"]
        CheckDone --> RenderObservation["Render observation"]
        RenderObservation --> ReturnResults["Return observation, reward, done, info"]
    end
```

Sources: [gym_sokoban/envs/sokoban_env_two_player.py:36-84]()

### Reset Function

The reset function initializes both players' positions by identifying where the player tokens are in the room state. In two-player mode, there will be two locations with player tokens (value 5 in the room state array).

```mermaid
flowchart TD
    subgraph "Reset Function Flow"
        Reset["reset(render_mode, second_player)"] --> ParentReset["Call SokobanEnv.reset with second_player=True"]
        ParentReset --> FindPlayers["Find positions of both players in room_state"]
        FindPlayers --> StorePositions["Store positions in player_positions dictionary"]
        StorePositions --> Render["Render environment in specified mode"]
        Render --> ReturnObs["Return observation"]
    end
```

Sources: [gym_sokoban/envs/sokoban_env_two_player.py:26-34]()

### Custom Rendering

The `TwoPlayerSokobanEnv` extends the rendering system to display both players with different colors. The green player is the default player inherited from the base environment, while a blue player is added to represent the second player.

```mermaid
flowchart TD
    subgraph "Rendering System"
        GetImage["get_image(mode, scale)"] --> CheckMode["Check if tiny mode"]
        CheckMode -->|"yes"| TinyRender["Call room_to_tiny_world_rgb()"]
        CheckMode -->|"no"| StandardRender["Call room_to_rgb()"]
        TinyRender --> ColorTinyP2["Call color_tiny_player_two()"]
        StandardRender --> ColorP2["Call color_player_two()"]
        ColorTinyP2 --> ReturnImg["Return rendered image"]
        ColorP2 --> ReturnImg
    end
```

Sources: [gym_sokoban/envs/sokoban_env_two_player.py:86-95](), [gym_sokoban/envs/sokoban_env_two_player.py:4]()

## Environment Configurations

The Two Player Sokoban environment comes in multiple configurations that vary in grid size, number of boxes, and visual rendering size.

| Environment ID | Grid Size | Rendered Size (pixels) | Number of Boxes |
|----------------|-----------|------------------------|----------------|
| TwoPlayer-Sokoban-v0 | 7×7 | 160×160 | 2 |
| TwoPlayer-Sokoban-v1 | 7×7 | 160×160 | 3 |
| TwoPlayer-Sokoban-v2 | 10×10 | 112×112 | 3 |
| TwoPlayer-Sokoban-v3 | 10×10 | 112×112 | 4 |
| TwoPlayer-Sokoban-v4 | 13×11 | 160×160 | 3 |
| TwoPlayer-Sokoban-v5 | 13×11 | 160×160 | 4 |

Sources: [docs/variations/TwoPlayer.md:34-46]()

## Game Mechanics and Rules

The Two Player environment follows the same core game mechanics as the standard Sokoban environment:
- The goal is to push all boxes onto target locations
- Players cannot pull boxes, only push them
- Players cannot move through walls or boxes
- The game ends when all boxes are on targets or the maximum number of steps is reached

The key difference is that in each step, the agent must decide which player to move and what action that player should take. This adds an additional layer of complexity to the environment, as effective solutions may require coordinated movements between both players.

```mermaid
sequenceDiagram
    participant "Agent" as A
    participant "TwoPlayerSokobanEnv" as TP
    participant "Player 1" as P1
    participant "Player 2" as P2
    
    A->>TP: step(action=3) [P1 push left]
    TP->>P1: Activate
    P1->>TP: Push box to the left
    TP-->>A: Return observation, reward, done, info
    
    A->>TP: step(action=13) [P2 move up]
    TP->>P2: Activate
    P2->>TP: Move up
    TP-->>A: Return observation, reward, done, info
    
    A->>TP: step(action=0) [NOOP]
    TP-->>A: Return observation, reward, done, info (no state change)
```

Sources: [gym_sokoban/envs/sokoban_env_two_player.py:36-84](), [docs/variations/TwoPlayer.md:12-32]()

## Conclusion

The Two Player Sokoban environment extends the standard Sokoban environment by introducing a second player, which significantly increases the action space and problem complexity. This environment can be particularly useful for studying multi-agent coordination and more complex planning problems in reinforcement learning research.

For information about other environment variations, see:
- [Fixed Targets](#3.1) for environments where boxes must be placed on specific matching targets
- [Push & Pull](#3.2) for environments where players can both push and pull boxes
- [Boxoban](#3.4) for environments using pre-generated levels from DeepMind

---

# Page: Boxoban

# Boxoban

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_sokoban/envs/boxoban_env.py](gym_sokoban/envs/boxoban_env.py)
- [gym_sokoban/envs/sokoban_env_pull.py](gym_sokoban/envs/sokoban_env_pull.py)

</details>



## Overview

The Boxoban environment is a specialized variation of the Sokoban environment that utilizes pre-generated puzzle levels from DeepMind's boxoban-levels repository instead of procedurally generating new levels. This provides a standardized benchmark set for reinforcement learning research, allowing for more consistent and reproducible experiments.

For information about the base Sokoban environment, see [Core Environment](#2). For other environment variations, see [Environment Variations](#3).

Sources: [gym_sokoban/envs/boxoban_env.py:12-22]()

## Implementation Details

The `BoxobanEnv` class inherits from the base `SokobanEnv` class but overrides several methods to use pre-generated levels instead of procedurally generated ones.

### Key Properties

| Property | Value | Description |
|----------|-------|-------------|
| `num_boxes` | 4 | The number of boxes in each puzzle |
| `dim_room` | (10, 10) | The dimensions of each room (10x10 grid) |
| `max_steps` | 120 | Maximum steps allowed per episode (default) |

### Constructor Parameters

- `difficulty`: Level of difficulty for the puzzles ("unfiltered" by default)
- `split`: Dataset split to use ("train" by default)

The `BoxobanEnv` initializes without a predefined number of generation steps since it relies on pre-generated levels.

```mermaid
classDiagram
    class SokobanEnv {
        +room_state
        +room_fixed
        +player_position
        +step(action)
        +reset()
    }
    
    class BoxobanEnv {
        +num_boxes: 4
        +dim_room: (10, 10)
        -difficulty: string
        -split: string
        -cache_path: string
        -train_data_dir: string
        +reset()
        -select_room()
        -generate_room(select_map)
    }
    
    SokobanEnv <|-- BoxobanEnv
```

Sources: [gym_sokoban/envs/boxoban_env.py:12-22]()

## Level Loading and Caching

When the environment is reset, Boxoban automatically downloads and caches the pre-generated levels from DeepMind's repository if they haven't been downloaded already.

### Level Download and Caching Process

```mermaid
flowchart TD
    Reset["reset()"] --> CacheExists{"Cache exists?"}
    CacheExists -->|"No"| Download["Download levels from GitHub"]
    Download --> Extract["Extract zip file"]
    Extract --> SelectRoom
    CacheExists -->|"Yes"| SelectRoom["select_room()"]
    SelectRoom --> RandomFile["Choose random level file"]
    RandomFile --> ParseFile["Parse level file"]
    ParseFile --> RandomLevel["Select random level"]
    RandomLevel --> GenerateRoom["generate_room()"]
    GenerateRoom --> InitializeState["Initialize environment state"]
    InitializeState --> ReturnObservation["Return initial observation"]
```

The level files are downloaded from the DeepMind GitHub repository, extracted, and stored in a `.sokoban_cache` directory. This ensures that the levels are only downloaded once and can be reused for future environments.

Sources: [gym_sokoban/envs/boxoban_env.py:25-60]()

## Level Selection and Parsing

The `select_room()` method is responsible for choosing a random level from the pre-generated set:

1. Select a random level file from the specified difficulty and split directories
2. Parse the level file, which contains multiple puzzle definitions
3. Select a random puzzle from the file
4. Generate the room state and fixed room arrays based on the selected puzzle

### Level File Structure

Each level file contains multiple Sokoban puzzles separated by semicolons. Each puzzle is defined as a grid where:
- `#` represents walls
- `@` represents the player
- `$` represents boxes
- `.` represents target locations
- Other characters represent empty floor spaces

```mermaid
flowchart TD
    SelectRoom["select_room()"] --> ListFiles["List all level files"]
    ListFiles --> RandomFile["Choose random file"]
    RandomFile --> ReadFile["Read file contents"]
    ReadFile --> ParseMaps["Parse maps from file"]
    ParseMaps --> RandomMap["Select random map"]
    RandomMap --> GenerateRoom["generate_room(selected_map)"]
    GenerateRoom --> ProcessMap["Process map characters"]
    ProcessMap --> CreateArrays["Create room_fixed and room_state arrays"]
    CreateArrays --> Return["Return room arrays and box mapping"]
    
    subgraph "Map Character Mapping"
        Wall["'#' → Wall (0)"]
        Player["'@' → Player (5)"]
        Box["'$' → Box (4)"]
        Target["'.' → Target (2)"]
        Floor["other → Floor (1)"]
    end
```

Sources: [gym_sokoban/envs/boxoban_env.py:62-86](), [gym_sokoban/envs/boxoban_env.py:88-130]()

## Room Generation

Unlike the base Sokoban environment that employs a procedural generation algorithm with complexity analysis, the Boxoban environment simply translates the pre-generated level text representation into the internal numpy array representations needed by the environment.

### Room Representation

The `generate_room()` method converts the text-based level representation into two key numpy arrays:

1. `room_fixed`: Contains the static elements of the room
   - 0: Wall
   - 1: Floor
   - 2: Target

2. `room_state`: Contains the dynamic elements of the room
   - 0: Wall
   - 1: Empty floor
   - 2: Empty target
   - 3: Box on target
   - 4: Box not on target
   - 5: Player

The method also tracks the positions of the player, boxes, and targets as it processes the level text representation.

```mermaid
graph TD
    subgraph "Input Text Map"
        InputMap["
        ########
        #......#
        #.$#...#
        #.##...#
        #.@....#
        ########
        "]
    end

    subgraph "Internal Representation"
        RoomFixed["room_fixed:
        0 0 0 0 0 0 0 0
        0 1 1 1 1 1 1 0
        0 1 2 0 1 1 1 0
        0 1 0 0 1 1 1 0
        0 1 1 1 1 1 1 0
        0 0 0 0 0 0 0 0
        "]
        
        RoomState["room_state:
        0 0 0 0 0 0 0 0
        0 2 2 2 2 2 2 0
        0 4 2 0 1 1 1 0
        0 1 0 0 1 1 1 0
        0 5 1 1 1 1 1 0
        0 0 0 0 0 0 0 0
        "]
    end
    
    InputMap --> GenerateRoom["generate_room()"]
    GenerateRoom --> RoomFixed
    GenerateRoom --> RoomState
```

Sources: [gym_sokoban/envs/boxoban_env.py:88-130]()

## Usage Example

To use the Boxoban environment in a reinforcement learning project:

```python
import gym
import gym_sokoban

# Create the environment
env = gym.make('Boxoban-v0')  # Default: unfiltered difficulty, train split

# For a specific difficulty and split
env = gym.make('Boxoban-v0', difficulty='medium', split='valid')

# Standard RL loop
observation = env.reset()
done = False
while not done:
    action = agent.choose_action(observation)  # Your RL agent
    observation, reward, done, info = env.step(action)
    env.render()  # Optional: visualize the environment
```

Sources: [gym_sokoban/envs/boxoban_env.py:12-22](), [gym_sokoban/envs/boxoban_env.py:25-60]()

## Comparison with Other Sokoban Variants

The following table highlights the key differences between Boxoban and other environment variations:

| Feature | Boxoban | Base Sokoban | Fixed Targets | Push & Pull |
|---------|---------|--------------|--------------|-------------|
| Level Generation | Pre-generated (DeepMind) | Procedural | Procedural | Procedural |
| Number of Boxes | Fixed (4) | Configurable | Configurable | Configurable |
| Room Size | Fixed (10x10) | Configurable | Configurable | Configurable |
| Box Placement | Pre-defined | Random | Random | Random |
| Solvability Check | Pre-verified | DFS algorithm | DFS algorithm | DFS algorithm |
| Action Space | Push only | Push only | Push only | Push and pull |

Boxoban's use of pre-generated levels makes it particularly suitable for benchmarking and comparison of different reinforcement learning algorithms, as all algorithms face exactly the same puzzles.

Sources: [gym_sokoban/envs/boxoban_env.py:12-22](), [gym_sokoban/envs/boxoban_env.py:25-60](), [gym_sokoban/envs/sokoban_env_pull.py:6-21]()

---

# Page: Examples & Usage

# Examples & Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/.gitignore](examples/.gitignore)
- [examples/Human_Playing_Commandline.py](examples/Human_Playing_Commandline.py)
- [examples/Profile_Performance.py](examples/Profile_Performance.py)
- [examples/Random_Sampling.py](examples/Random_Sampling.py)
- [gym_sokoban/envs/sokoban_env.py](gym_sokoban/envs/sokoban_env.py)

</details>



This document provides practical examples of how to use the Gym-Sokoban environments. It demonstrates typical usage patterns, showing how both automated agents and human players can interact with the environments. For information about the core environment functionality and available variations, see [Core Environment](#2) and [Environment Variations](#3).

## Basic Environment Interaction

Using Gym-Sokoban follows the standard OpenAI Gym pattern. Here's the basic workflow:

1. Import the necessary packages
2. Create an environment using `gym.make()`
3. Reset the environment to get the initial observation
4. Enter the main loop:
   - Take actions
   - Process observations, rewards, and other feedback
   - Render the environment (optional)
   - Check if the episode is complete

```mermaid
sequenceDiagram
    participant "Agent" as agent
    participant "gym" as gym
    participant "SokobanEnv" as env
    
    agent->>gym: gym.make("Sokoban-v0")
    gym->>env: Create environment
    gym-->>agent: Return environment
    
    agent->>env: reset()
    env-->>agent: Return initial observation
    
    loop Until episode ends
        agent->>env: step(action)
        env->>env: Update state
        env->>env: Calculate reward
        env->>env: Check if done
        env-->>agent: Return (observation, reward, done, info)
        
        agent->>env: render()
        env-->>agent: Display visualization
    end
    
    agent->>env: close()
```

*Basic interaction flow with the Sokoban environment*

Sources: [gym_sokoban/envs/sokoban_env.py:54-92](), [examples/Random_Sampling.py:8-34]()

## Example 1: Random Agent

The simplest way to interact with the environment is to use random actions. This approach requires minimal setup and is useful for testing and understanding the environment's dynamics.

```mermaid
graph TD
    A["Import Libraries"] --> B["Create Environment"]
    B --> C["Reset Environment"]
    C --> D["Main Loop"]
    
    subgraph "Main Loop"
        D1["Sample Random Action"] --> D2["Execute Action via step()"]
        D2 --> D3["Render Environment"]
        D3 --> D4["Check if Done"]
        D4 --> |"No"| D1
        D4 --> |"Yes"| E["Close Environment"]
    end
```

*Random agent interaction flow*

### Code Walkthrough

Here's how to implement a random agent:

1. **Setup**: Import the necessary libraries and create the environment

```python
import gym
import gym_sokoban
import time

env_name = 'Sokoban-v0'
env = gym.make(env_name)
```

2. **Get Action Meanings**: For interpretability, retrieve the action mapping

```python
ACTION_LOOKUP = env.unwrapped.get_action_lookup()
```

3. **Interaction Loop**: Repeatedly sample and execute random actions

```python
observation = env.reset()

for t in range(100):
    env.render(mode='human')
    action = env.action_space.sample()
    
    observation, reward, done, info = env.step(action)
    
    if done:
        print("Episode finished after {} timesteps".format(t+1))
        break
```

Sources: [examples/Random_Sampling.py:1-34]()

## Example 2: Human Playing via Command Line

Gym-Sokoban includes a command-line interface for human players to interact with the environment directly. This is valuable for game testing, understanding the environment dynamics, and generating demonstration data.

```mermaid
flowchart TD
    A["Environment Setup"] --> B["Reset Environment"]
    B --> C["Enter Game Loop"]
    
    subgraph "Game Loop"
        C1["Render Current State"] --> C2["Prompt for Action Input"]
        C2 --> C3["Process Input"]
        C3 --> |"Invalid"| C2
        C3 --> |"Valid"| C4["Execute Action"]
        C4 --> C5["Display Results"]
        C5 --> C6["Check if Done"]
        C6 --> |"No"| C1
        C6 --> |"Yes"| D["Close Environment"]
    end
    
    subgraph "Optional"
        C4 --> E["Save Images"]
        D --> F["Generate GIFs"]
    end
```

*Human player interaction flow*

### Command Line Arguments

The human playing script supports several command-line arguments:

| Argument | Description | Default |
|----------|-------------|---------|
| `--rounds`, `-r` | Number of rounds to play | 1 |
| `--steps`, `-s` | Maximum steps per round | 300 |
| `--env`, `-e` | Environment ID to load | 'Sokoban-v0' |
| `--save` | Save images of each step | False |
| `--gifs` | Generate GIF files from images | False |
| `--render_mode`, `-m` | Rendering mode | 'human' |

### Implementation Details

The human playing interface works by:

1. Creating a Sokoban environment with the specified parameters
2. Displaying the current state using the requested render mode
3. Prompting for input via the command line
4. Converting the input to an action and executing it
5. Displaying the results (action name, reward, done status, info)
6. Optionally saving screenshots and generating GIFs

When an invalid action is entered, the system displays a list of available actions:

```
Action out of Range!
Available Actions:
Key: 0 - Action: no operation
Key: 1 - Action: push up
Key: 2 - Action: push down
Key: 3 - Action: push left
Key: 4 - Action: push right
Key: 5 - Action: move up
Key: 6 - Action: move down
Key: 7 - Action: move left
Key: 8 - Action: move right
```

Sources: [examples/Human_Playing_Commandline.py:1-111](), [gym_sokoban/envs/sokoban_env.py:271-282]()

## Advanced Usage Patterns

### Environment Observation Modes

Gym-Sokoban supports multiple observation and rendering modes:

```mermaid
graph TD
    A["env.render(mode)"] --> B{"Render Mode?"}
    
    B -->|"rgb_array"| C["room_to_rgb()"]
    B -->|"tiny_rgb_array"| D["room_to_tiny_world_rgb()"]
    B -->|"human"| E["Display Image via viewer"]
    B -->|"tiny_human"| F["Display Tiny Image via viewer"]
    B -->|"raw"| G["Return Raw Arrays"]
    
    C --> H["Return RGB Image"]
    D --> H
    
    subgraph "Raw Mode Returns"
        G1["Walls Array"] 
        G2["Goals Array"]
        G3["Boxes Array"]
        G4["Player Array"]
    end
    
    G --> G1
    G --> G2
    G --> G3
    G --> G4
```

*Rendering modes and their processing paths*

### Handling Environment Feedback

When calling `env.step(action)`, the environment returns a tuple with four elements:

| Return Value | Type | Description |
|--------------|------|-------------|
| observation | varies | State representation (depends on render mode) |
| reward | float | Reward for the action taken |
| done | boolean | Whether the episode has ended |
| info | dict | Additional information about the current state |

The `info` dictionary contains:
- `action.name`: The name of the action taken
- `action.moved_player`: Whether the player moved
- `action.moved_box`: Whether a box was moved
- Additional keys when the episode ends:
  - `maxsteps_used`: Whether the episode ended due to reaching max steps
  - `all_boxes_on_target`: Whether all boxes are on targets

Sources: [gym_sokoban/envs/sokoban_env.py:54-92](), [gym_sokoban/envs/sokoban_env.py:222-256]()

### Reward Structure

Understanding the reward structure is crucial for reinforcement learning agents:

```mermaid
flowchart TD
    A["Step Penalty"] -->|"Applied every step"| R["Total Reward"]
    B["Box on Target"] -->|"+1 for each new box on target"| R
    C["Box off Target"] -->|"-1 for each box moved off target"| R
    D["Game Completion"] -->|"+10 if all boxes on targets"| R
```

*Reward components in Sokoban*

The reward calculation process:
1. Start with the step penalty (-0.1 by default)
2. Add rewards for boxes pushed onto targets 
3. Add penalties for boxes pushed off targets
4. Add completion reward if the game is won

Sources: [gym_sokoban/envs/sokoban_env.py:158-186]()

## Practical Tips

1. **Environment Selection**: Choose the appropriate environment variation based on your needs. For example, use `Sokoban-v0` for the standard game or `PushAndPull-Sokoban-v0` for environments where boxes can be both pushed and pulled.

2. **Performance Profiling**: For resource-intensive applications, you may want to profile the environment's performance. The repository includes a profiling script that measures reset times.

3. **Custom Configuration**: You can modify environment parameters like room size, number of boxes, and maximum steps by passing arguments to the environment constructor:
   ```python
   env = gym.make('Sokoban-v0')
   env.unwrapped.set_maxsteps(200)
   ```

4. **Saving Gameplay**: When using the human playing script, you can save individual frames and generate GIFs of your gameplay using the `--save` and `--gifs` flags.

Sources: [examples/Profile_Performance.py:1-35](), [gym_sokoban/envs/sokoban_env.py:16-48](), [gym_sokoban/envs/sokoban_env.py:262-263]()

---

# Page: Random Sampling

# Random Sampling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/.gitignore](examples/.gitignore)
- [examples/Profile_Performance.py](examples/Profile_Performance.py)
- [examples/Random_Sampling.py](examples/Random_Sampling.py)

</details>



## Purpose and Scope

This document details how to use random action sampling to interact with the Gym-Sokoban environments. Random sampling provides a baseline method for exploring the environment, testing functionality, and understanding the observation and reward structures. For information on human play interfaces, see [Human Playing](#4.2).

## Overview of Random Sampling

Random sampling involves selecting actions randomly from the environment's action space and observing the resulting state changes. This approach serves several purposes:

1. Environment testing and verification
2. Understanding environment dynamics
3. Establishing performance baselines for reinforcement learning algorithms
4. Debugging environment configurations

```mermaid
flowchart TD
    Start["Start Episode"] --> Reset["env.reset()"]
    Reset --> GetObservation["Initial Observation"]
    GetObservation --> ActionLoop["For each timestep"]
    ActionLoop --> SampleAction["action = env.action_space.sample()"]
    SampleAction --> ExecuteAction["env.step(action)"]
    ExecuteAction --> ProcessResults["Process observation, reward, done, info"]
    ProcessResults --> CheckDone{"done?"}
    CheckDone -->|"Yes"| EndEpisode["End Episode"]
    CheckDone -->|"No"| ActionLoop
    EndEpisode --> NextEpisode{"More episodes?"}
    NextEpisode -->|"Yes"| Reset
    NextEpisode -->|"No"| End["End Program"]
```

Sources: [examples/Random_Sampling.py:15-32]()

## Setting Up the Environment

To begin random sampling with Gym-Sokoban, you need to import the required packages and create an environment instance.

```python
import gym
import gym_sokoban
import time

# Create a Sokoban environment
env_name = 'Sokoban-v0'
env = gym.make(env_name)
```

The `import gym_sokoban` statement is crucial as it registers all Sokoban environments with the Gym framework, making them available through `gym.make()`.

Sources: [examples/Random_Sampling.py:1-10]()

## Action Space and Lookup

The Sokoban environment has a discrete action space. To understand what each action number represents, you can use the action lookup functionality:

```python
ACTION_LOOKUP = env.unwrapped.get_action_lookup()
```

This lookup table maps numerical action values to human-readable action names, which is useful for debugging and visualization.

| Action Value | Meaning in Sokoban |
|--------------|-------------------|
| 0 | Move Up |
| 1 | Move Down |
| 2 | Move Left |
| 3 | Move Right |
| 4 | Push Up (in Pull environments) |
| 5 | Push Down (in Pull environments) |
| 6 | Push Left (in Pull environments) |
| 7 | Push Right (in Pull environments) |

Note: The actual action mapping may vary based on the specific environment variation.

Sources: [examples/Random_Sampling.py:12]()

## Random Sampling Implementation

The core of random sampling consists of episodes where the agent takes random actions and observes the results. Here's how this process works:

```mermaid
sequenceDiagram
    participant User
    participant Env as "SokobanEnv"
    participant ActionSpace as "action_space"
    
    User->>Env: reset()
    Env-->>User: initial observation
    
    loop For each timestep
        User->>Env: render(mode='human')
        User->>ActionSpace: sample()
        ActionSpace-->>User: random action
        User->>Env: step(action)
        Env-->>User: observation, reward, done, info
        User->>User: Process results & check if done
    end
    
    User->>Env: close()
```

Sources: [examples/Random_Sampling.py:15-32]()

### Implementation Details

The basic implementation follows this pattern:

1. **Reset the environment to start a new episode**:
   ```python
   observation = env.reset()
   ```

2. **For each timestep, sample a random action**:
   ```python
   action = env.action_space.sample()
   ```

3. **Execute the action and process the results**:
   ```python
   observation, reward, done, info = env.step(action)
   ```

4. **Track and display information**:
   ```python
   print(ACTION_LOOKUP[action], reward, done, info)
   if done:
       print("Episode finished after {} timesteps".format(t+1))
       break
   ```

Sources: [examples/Random_Sampling.py:16-30]()

## Visualization and Control

To visualize the environment as actions are taken, use the rendering functionality:

```python
env.render(mode='human')
```

For a smoother viewing experience when watching random actions, you can add a delay between actions:

```python
time.sleep(1)  # Pause for 1 second between actions
```

This delay makes it easier to observe how each action affects the environment state.

Sources: [examples/Random_Sampling.py:19-23]()

## Complete Example

The complete code for random sampling with the Sokoban environment is shown below. This example runs one episode with up to 100 timesteps, taking a random action at each step:

```python
# Import necessary packages
import gym
import gym_sokoban
import time

# Create environment
env_name = 'Sokoban-v0'
env = gym.make(env_name)

# Get action lookup for interpreting actions
ACTION_LOOKUP = env.unwrapped.get_action_lookup()
print("Created environment: {}".format(env_name))

# Run episodes
for i_episode in range(1):
    observation = env.reset()

    for t in range(100):
        env.render(mode='human')
        action = env.action_space.sample()

        # Sleep makes the actions visible for users
        time.sleep(1)
        observation, reward, done, info = env.step(action)

        print(ACTION_LOOKUP[action], reward, done, info)
        if done:
            print("Episode finished after {} timesteps".format(t+1))
            env.render()
            break

    env.close()
```

Sources: [examples/Random_Sampling.py:1-34]()

## Performance Considerations

For performance profiling or testing the environment's reset performance, you can use a similar approach as shown in the `Profile_Performance.py` example:

```python
import time

start = time.time()
for i in range(n):
    env.reset()
end = time.time()

# Calculate and display timing information
delta = end - start
print(f'Reset {n} times in {delta:.2f} seconds')
print(f'Average reset time: {delta/n:.4f} seconds')
```

This is useful for determining if your environment initialization is efficient, especially when running multiple episodes for reinforcement learning training.

Sources: [examples/Profile_Performance.py:22-34]()

## Practical Applications

Random sampling serves several practical purposes in reinforcement learning work:

1. **Environment Validation**: Verify that the environment responds correctly to actions
2. **Baseline Performance**: Establish how well a random policy performs for comparison
3. **Bug Detection**: Identify edge cases or inconsistencies in environment behavior
4. **Exploration Analysis**: Understand how easy it is to explore the state space randomly

For most Sokoban environments, a random policy performs poorly as the puzzle requires careful planning rather than random movements. This makes the random baseline an important reference point for evaluating learning algorithms.

Sources: [examples/Random_Sampling.py:1-34]()

## Connection to the Core Environment

Random sampling interacts with the `SokobanEnv` class through the OpenAI Gym interface. The diagram below shows how the random sampling example connects to the core environment components:

```mermaid
graph TD
    RandomSampling["Random Sampling Example"] -->|"imports"| GymSokoban["gym_sokoban package"]
    RandomSampling -->|"calls"| GymMake["gym.make()"]
    GymMake -->|"creates"| SokobanEnv["SokobanEnv instance"]
    
    RandomSampling -->|"calls"| Reset["env.reset()"]
    RandomSampling -->|"calls"| Sample["env.action_space.sample()"]
    RandomSampling -->|"calls"| Step["env.step(action)"]
    RandomSampling -->|"calls"| Render["env.render()"]
    
    Reset -->|"implemented by"| SokobanEnv
    Sample -->|"provided by"| ActionSpace["Discrete Action Space"]
    Step -->|"implemented by"| SokobanEnv
    Render -->|"implemented by"| SokobanEnv
    
    SokobanEnv -->|"uses"| RoomState["room_state"]
    SokobanEnv -->|"uses"| GameLogic["Game Logic (_push, _move)"]
    SokobanEnv -->|"uses"| RewardCalc["_calc_reward()"]
    
    Step -->|"returns"| StepResults["observation, reward, done, info"]
```

Sources: [examples/Random_Sampling.py:1-34]()

---

# Page: Human Playing

# Human Playing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Human_Playing_Commandline.py](examples/Human_Playing_Commandline.py)
- [gym_sokoban/envs/sokoban_env.py](gym_sokoban/envs/sokoban_env.py)

</details>



This document explains how to use the command-line interface provided by Gym-Sokoban to allow human players to interact with and play the Sokoban environments. For information about random action sampling, see [Random Sampling](#4.1).

The human playing functionality enables users to test environments interactively, understand game mechanics, and evaluate level difficulty directly through keyboard input. It also provides options for saving gameplay images and generating GIFs of completed games.

## Setup and Command-Line Usage

The human playing interface is implemented in the `Human_Playing_Commandline.py` script, which provides several configuration options through command-line arguments.

```
python Human_Playing_Commandline.py [options]
```

Available command-line options:

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--rounds` | `-r` | Number of rounds to play | 1 |
| `--steps` | `-s` | Maximum steps per round | 300 |
| `--env` | `-e` | Environment to load | Sokoban-v0 |
| `--save` | - | Save images of each step | False |
| `--gifs` | - | Generate GIF files from images | False |
| `--render_mode` | `-m` | Rendering mode | human |

Example usage:
```
python Human_Playing_Commandline.py --env Sokoban-v1 --render_mode human --steps 500
```

Sources: [examples/Human_Playing_Commandline.py:9-31]()

## User Interaction Flow

The following diagram illustrates how a human player interacts with the Sokoban environment through the command-line interface:

```mermaid
sequenceDiagram
    participant "User" as User
    participant "Human_Playing_Commandline.py" as CLI
    participant "SokobanEnv" as Env
    
    CLI->>Env: gym.make(env_name)
    CLI->>Env: get_action_lookup()
    CLI->>Env: reset()
    Env-->>CLI: initial observation
    
    loop Until game completion or max steps
        CLI->>Env: render(render_mode)
        Env-->>CLI: display game state
        CLI->>User: show rendered environment
        CLI->>User: prompt "Select action:"
        User-->>CLI: input action number
        
        alt Valid action
            CLI->>Env: step(action)
            Env-->>CLI: observation, reward, done, info
            CLI->>User: show action result and game state
        else Invalid action
            CLI->>User: show available actions list
        end
        
        alt done == True
            CLI->>User: "Episode finished"
            CLI->>Env: render(render_mode)
            break
        end
    end
    
    alt generate_gifs == True
        CLI->>CLI: create GIF from saved images
    end
    
    CLI->>Env: close()
```

Sources: [examples/Human_Playing_Commandline.py:63-109]()

## Available Actions

When playing the game, the user inputs a number corresponding to an action. The available actions are retrieved from the environment's `get_action_lookup()` method.

In the standard Sokoban environment, the following actions are available:

| Key | Action |
|-----|--------|
| 0 | no operation |
| 1 | push up |
| 2 | push down |
| 3 | push left |
| 4 | push right |
| 5 | move up |
| 6 | move down |
| 7 | move left |
| 8 | move right |

When an invalid action is input, the script displays the complete list of available actions.

Sources: [gym_sokoban/envs/sokoban_env.py:272-282](), [examples/Human_Playing_Commandline.py:46-60]()

## Technical Implementation

The human playing functionality is implemented as a script that interacts with the Gym-Sokoban environment through the standard Gym interface. The script acts as an intermediary between the user's inputs and the environment's methods.

```mermaid
graph TD
    subgraph "Human_Playing_Commandline.py"
        Init["Initialize Environment"]
        ParseArgs["Parse Command Line Arguments"]
        GameLoop["Game Loop"]
        InputHandler["Handle User Input"]
        ImageSaver["Save Images/Generate GIFs"]
    end
    
    subgraph "gym_sokoban.envs.SokobanEnv"
        EnvInit["Initialize Environment"]
        Step["step(action)"]
        Reset["reset()"]
        Render["render(mode)"]
        GetActionLookup["get_action_lookup()"]
    end
    
    User["Human Player"] -->|"Input Action Number"| InputHandler
    ParseArgs --> Init
    Init -->|"gym.make()"| EnvInit
    Init -->|"Request Actions"| GetActionLookup
    GameLoop -->|"Request Render"| Render
    InputHandler -->|"Validate Input"| InputHandler
    InputHandler -->|"Submit Action"| Step
    Step -->|"Return Results"| GameLoop
    GameLoop -->|"Display Results"| User
    GameLoop -->|"If enabled"| ImageSaver
    
    class User,EnvInit,Step,Reset,Render,GetActionLookup,Init,ParseArgs,GameLoop,InputHandler,ImageSaver nodeClass;
```

Sources: [examples/Human_Playing_Commandline.py]()

## Core Components

### Environment Initialization

The script initializes the specified Sokoban environment using `gym.make()` and retrieves the action lookup table that maps numeric inputs to game actions.

```python
env = gym.make(env_name)
ACTION_LOOKUP = env.unwrapped.get_action_lookup()
```

Sources: [examples/Human_Playing_Commandline.py:40-43]()

### Game Loop

The main game loop handles:
1. Rendering the current state
2. Accepting user input
3. Executing the action in the environment
4. Processing the results (observation, reward, done state)
5. Optionally saving images for GIF creation

This loop continues until the game is completed (all boxes on targets) or the maximum number of steps is reached.

Sources: [examples/Human_Playing_Commandline.py:63-91]()

### Input Handling

User input is parsed as an integer corresponding to an action in the action lookup table. If the input is invalid, the script displays the available actions.

```python
action = input('Select action: ')
try:
    action = int(action)
    if not action in range(len(ACTION_LOOKUP)):
        raise ValueError
except ValueError:
    print_available_actions()
    continue
```

Sources: [examples/Human_Playing_Commandline.py:70-79]()

### Image Saving and GIF Generation

When enabled, the script saves an image of each step and can generate a GIF animation of the complete gameplay:

```python
if save_images:
    img = Image.fromarray(np.array(env.render(render_mode, scale=scale_image)), 'RGB')
    img.save(os.path.join('images', 'observation_{}_{}.png'.format(i_episode, t)))
```

```python
if generate_gifs:
    with imageio.get_writer(os.path.join('images', 'round_{}.gif'.format(i_episode)), mode='I', fps=1) as writer:
        for t in range(n_steps):
            try:
                filename = os.path.join('images', 'observation_{}_{}.png'.format(i_episode, t))
                image = imageio.imread(filename)
                writer.append_data(image)
            except:
                pass
```

Sources: [examples/Human_Playing_Commandline.py:84-107]()

## Environment Integration

The human playing script interacts with the standard methods of the SokobanEnv class:

1. `env.reset()` - Initializes a new game
2. `env.render(mode, scale)` - Visualizes the current state
3. `env.step(action, observation_mode)` - Executes an action and returns results
4. `env.unwrapped.get_action_lookup()` - Gets the mapping of action numbers to names

This consistent interface allows the same script to work with all environment variations (Fixed Targets, Push & Pull, Two Player, Boxoban) without modification.

Sources: [gym_sokoban/envs/sokoban_env.py:55-92](), [gym_sokoban/envs/sokoban_env.py:202-222](), [gym_sokoban/envs/sokoban_env.py:223-247](), [gym_sokoban/envs/sokoban_env.py:266-267]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy.sh](deploy.sh)
- [gym_sokoban/__init__.py](gym_sokoban/__init__.py)
- [gym_sokoban/envs/__init__.py](gym_sokoban/envs/__init__.py)
- [setup.py](setup.py)

</details>



This guide is intended for developers who want to extend or modify the gym-sokoban package. It covers the package structure, environment registration process, and instructions for creating new environment variations. If you're looking for information about using existing environments, see [Examples & Usage](#4).

## Package Structure

The gym-sokoban repository is organized as follows:

```mermaid
graph TD
    Root["gym-sokoban/"] --> Setup["setup.py: Package configuration"]
    Root --> Package["gym_sokoban/: Main package"]
    Root --> Examples["example/: Usage examples"]
    Root --> Deploy["deploy.sh: Deployment script"]
    
    Package --> Init["__init__.py: Environment registration"]
    Package --> Envs["envs/: Environment implementations"]
    
    Envs --> EnvsInit["__init__.py: Exports classes"]
    Envs --> Base["sokoban_env.py: SokobanEnv class"]
    Envs --> Variations["sokoban_env_variations.py: Variations"]
    Envs --> RoomUtils["room_utils.py: Room generation"]
    Envs --> RenderUtils["render_utils.py: Rendering functions"]
    Envs --> Surface["surface/: Image assets"]
    Envs --> EnvJSON["available_envs.json: Environment registry"]
    
    Init -->|"reads"| EnvJSON
    EnvsInit -->|"imports"| Base
    EnvsInit -->|"imports"| Variations
    Init -->|"registers with"| GymRegistry["gym.envs.registration"]
```

Sources: [setup.py:1-30](), [gym_sokoban/__init__.py:1-20](), [gym_sokoban/envs/__init__.py:1-6](), [deploy.sh:1-4]()

### Key Components

- **Main Package** (`gym_sokoban/`): Contains all environment code
- **Environment Module** (`gym_sokoban/envs/`): Contains environment implementations
- **Setup Script** (`setup.py`): Defines package metadata and dependencies
- **Environment Registry** (`available_envs.json`): Configures environment registration

## Environment Registration

Environments are registered with OpenAI Gym through a dynamic registration process:

```mermaid
flowchart TD
    A["gym_sokoban/__init__.py"] -->|"imports"| B["gym.envs.registration"]
    A -->|"loads"| C["available_envs.json"]
    C -->|"provides"| D["Environment Definitions"]
    D -->|"for each env"| E["register(id, entry_point)"]
    B -->|"provides"| E
    E -->|"makes available"| F["gym.make('Sokoban-v0')"]
```

Sources: [gym_sokoban/__init__.py:1-20]()

The registration process works as follows:

1. When the package is imported, `gym_sokoban/__init__.py` executes
2. It loads environment definitions from `available_envs.json`
3. For each environment definition, it calls the Gym `register` function
4. This makes environments available through the `gym.make()` function

The registration code in `gym_sokoban/__init__.py` reads environment definitions from a JSON file and registers each one:

```python
# Load environment configurations
with open(env_json) as f:
    envs = json.load(f)
    
    # Register each environment with Gym
    for env in envs:
        register(
            id=env["id"],
            entry_point=env["entry_point"]
        )
```

## Creating New Environment Variations

### Environment Class Hierarchy

To extend the package, you need to understand the inheritance structure of the environments:

```mermaid
classDiagram
    class "gym.Env" {
        +step(action)
        +reset()
        +render(mode)
        +close()
    }
    
    class "SokobanEnv" {
        +room_state
        +room_fixed
        +player_position
        +step(action, observation_mode)
        +reset(second_player, render_mode)
        +render(mode, close, scale)
        -_push(action)
        -_move(action)
        -_calc_reward()
        -_check_if_done()
    }
    
    class "FixedTargetsSokobanEnv" {
        -_calc_reward()
        -_check_if_all_boxes_on_target()
    }
    
    class "TwoPlayerSokobanEnv" {
        +step(action, observation_mode)
        +reset(render_mode, second_player)
    }
    
    class "PushAndPullSokobanEnv" {
        +step(action, observation_mode)
        -_pull(action)
    }
    
    class "BoxobanEnv" {
        +reset()
        -select_room()
    }
    
    class "NewEnvironment" {
        -_custom_behavior()
    }
    
    "gym.Env" <|-- "SokobanEnv"
    "SokobanEnv" <|-- "FixedTargetsSokobanEnv"
    "SokobanEnv" <|-- "TwoPlayerSokobanEnv"
    "SokobanEnv" <|-- "PushAndPullSokobanEnv"
    "SokobanEnv" <|-- "BoxobanEnv"
    "SokobanEnv" <|-- "NewEnvironment"
```

Sources: [gym_sokoban/envs/__init__.py:1-6]()

The `SokobanEnv` class is the base class for all Sokoban environments and implements the core game mechanics. Various environment variations extend this base class to provide different functionalities.

### Implementation Steps

Follow these steps to create a new environment:

1. **Create a New Environment Class**:
   
   Create a new Python class that inherits from `SokobanEnv` or one of its variations:

   ```python
   from gym_sokoban.envs import SokobanEnv, ACTION_LOOKUP, CHANGE_COORDINATES
   
   class MySokobanEnv(SokobanEnv):
       def __init__(self, dim_room=(10, 10), max_steps=120, num_boxes=4, num_gen_steps=None):
           super(MySokobanEnv, self).__init__(
               dim_room=dim_room, max_steps=max_steps, 
               num_boxes=num_boxes, num_gen_steps=num_gen_steps
           )
           # Initialize custom properties
   
       def _calc_reward(self):
           # Override to implement custom reward calculation
           reward = super(MySokobanEnv, self)._calc_reward()
           # Add custom reward logic
           return reward
   
       def step(self, action, observation_mode='rgb_array'):
           # Override to implement custom step behavior
           return super(MySokobanEnv, self).step(action, observation_mode)
   ```

2. **Add Your Environment to the Package**:
   
   Add your new environment class to `gym_sokoban/envs/sokoban_env_variations.py` or create a new file.

3. **Import Your Environment**:
   
   Make sure your environment is imported in `gym_sokoban/envs/__init__.py`:

   ```python
   from gym_sokoban.envs.sokoban_env import SokobanEnv, ACTION_LOOKUP, CHANGE_COORDINATES
   from gym_sokoban.envs.sokoban_env_variations import *
   from gym_sokoban.envs.my_sokoban_env import MySokobanEnv  # If in a separate file
   ```

4. **Register Your Environment**:
   
   Add your environment to `gym_sokoban/envs/available_envs.json`:

   ```json
   {
     "id": "MySokoban-v0",
     "entry_point": "gym_sokoban.envs:MySokobanEnv"
   }
   ```

Sources: [gym_sokoban/__init__.py:1-20](), [gym_sokoban/envs/__init__.py:1-6]()

### Common Customization Points

When creating a new environment variation, you may want to customize:

| Component | Purpose | Common Customizations |
|-----------|---------|------------------------|
| Initialization | Set up environment parameters | Room dimensions, number of boxes, maximum steps |
| Step Function | Handle agent actions | Add new action types, modify state transitions |
| Reward Calculation | Define reinforcement signal | Change incentives, add penalties or bonuses |
| Observation Space | Define what agent perceives | Modify rendering, add/remove information |
| Room Generation | Create puzzle layouts | Custom room topologies, special constraints |

## Environment Registration Flow

The complete flow from creating an environment to using it follows this sequence:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Pkg as "gym_sokoban Package"
    participant Gym as "OpenAI Gym"
    participant User as "End User"
    
    Dev->>Pkg: Create new environment class
    Dev->>Pkg: Add entry to available_envs.json
    Dev->>Dev: Build & distribute package
    User->>Pkg: import gym_sokoban
    Pkg->>Gym: Register environments
    User->>Gym: gym.make("MySokoban-v0")
    Gym->>User: Return environment instance
```

Sources: [gym_sokoban/__init__.py:1-20]()

## Building and Deploying

To build and deploy the package, use the provided scripts or standard Python package tools:

```bash
# Build the package
python setup.py sdist bdist_wheel

# Install locally for development
pip install -e .

# Deploy to PyPI test server
python -m twine upload --repository-url https://test.pypi.org/legacy/ dist/*

# Deploy to production PyPI
twine upload dist/*
```

The `deploy.sh` script provides a shorthand for building and deploying to the test PyPI server.

Sources: [setup.py:1-30](), [deploy.sh:1-4]()

## Best Practices

1. **Maintain Gym Compatibility**: Your environment should follow the OpenAI Gym interface
2. **Document Your Code**: Add docstrings and comments to explain your implementation
3. **Follow Naming Conventions**: Use consistent naming with the rest of the package
4. **Test Your Environment**: Verify that your environment works correctly with different actions
5. **Update Documentation**: Add information about your environment to the repository documentation

By following these guidelines, you can extend the gym-sokoban package with new environment variations that maintain compatibility with the existing codebase and the OpenAI Gym framework.

Sources: [gym_sokoban/__init__.py:1-20](), [setup.py:1-30]()

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/variations/Boxoban.md](docs/variations/Boxoban.md)
- [gym_sokoban/__init__.py](gym_sokoban/__init__.py)
- [gym_sokoban/envs/__init__.py](gym_sokoban/envs/__init__.py)
- [gym_sokoban/envs/available_envs.json](gym_sokoban/envs/available_envs.json)
- [gym_sokoban/envs/sokoban_env_variations.py](gym_sokoban/envs/sokoban_env_variations.py)

</details>



## Purpose and Scope

This page documents the organization of the gym-sokoban package, explaining how its components are structured and how various Sokoban environments are registered with the OpenAI Gym framework. It provides developers with the necessary knowledge to navigate the codebase, understand the environment registration system, and locate specific environment implementations.

For information about creating new environments, see [Creating New Environments](#5.2).

## Overall Package Structure

The gym-sokoban package follows a standard Python package structure with the main functionality organized into the `gym_sokoban` module. The package uses OpenAI Gym's registration mechanism to expose numerous Sokoban environment variations.

```mermaid
graph TD
    subgraph "gym_sokoban Package"
        Init["__init__.py\n(registers environments)"]
        EnvsDir["envs/\n(environment implementations)"]
        EnvsInit["envs/__init__.py\n(imports environments)"]
        AvailableEnvs["envs/available_envs.json\n(environment configurations)"]
        SokobanEnv["envs/sokoban_env.py\n(base environment)"]
        EnvVariations["envs/sokoban_env_variations.py\n(environment subclasses)"]
        RoomUtils["envs/room_utils.py\n(room generation)"]
        RenderUtils["envs/render_utils.py\n(visualization)"]
        OtherUtils["envs/other utility modules"]
    end

    Init --> AvailableEnvs
    Init --> EnvsDir
    EnvsDir --> EnvsInit
    EnvsInit --> SokobanEnv
    EnvsInit --> EnvVariations
    EnvsInit --> RoomUtils
    EnvsInit --> RenderUtils
    EnvsInit --> OtherUtils
    EnvVariations --> SokobanEnv
```

Sources: 
- [gym_sokoban/__init__.py:1-19]()
- [gym_sokoban/envs/__init__.py:1-6]()
- [gym_sokoban/envs/sokoban_env_variations.py:1-5]()

## Environment Registration System

The gym-sokoban package registers all of its environments with the OpenAI Gym framework during package initialization. This allows users to create environments using the standard `gym.make("Environment-Id")` syntax.

```mermaid
flowchart TD
    subgraph "Environment Registration Flow"
        A["__init__.py\nLoads environment configurations"] --> B["Read available_envs.json"]
        B --> C["For each environment definition"]
        C --> D["Register with gym.envs.registration.register"]
        D --> E["Environment available via gym.make()"]
    end
```

The registration process is handled in the package's `__init__.py` file, which:
1. Loads the environment configurations from `envs/available_envs.json`
2. Iterates through each environment definition
3. Registers each environment with OpenAI Gym using its ID and entry point

```mermaid
classDiagram
    class "Environment Definition" {
        +String id
        +String entry_point
    }
    
    class "Registration Process" {
        +load_json()
        +register_environments()
    }
    
    "Registration Process" --> "Environment Definition" : processes
```

Sources:
- [gym_sokoban/__init__.py:1-19]()
- [gym_sokoban/envs/available_envs.json:1-122]()

## Environment Class Hierarchy

All Sokoban environments in the package extend from the base `SokobanEnv` class, which implements the OpenAI Gym interface. The variations introduce specific features or modifications to the base implementation.

```mermaid
classDiagram
    direction TB
    
    class "gym.Env" {
        OpenAI Gym base class
    }
    
    class "SokobanEnv" {
        Base Sokoban environment
    }
    
    class "FixedTargetsSokobanEnv" {
        Boxes must go to specific targets
    }
    
    class "PushAndPullSokobanEnv" {
        Can both push and pull boxes
    }
    
    class "TwoPlayerSokobanEnv" {
        Environment with two players
    }
    
    class "BoxobanEnv" {
        Uses DeepMind's pre-generated levels
    }
    
    "gym.Env" <|-- "SokobanEnv"
    "SokobanEnv" <|-- "FixedTargetsSokobanEnv"
    "SokobanEnv" <|-- "PushAndPullSokobanEnv"
    "SokobanEnv" <|-- "TwoPlayerSokobanEnv"
    "SokobanEnv" <|-- "BoxobanEnv"
    
    class "SokobanEnv_Variations" {
        Multiple size/difficulty variations
    }
    
    class "FixedTargets_Variations" {
        Different room and box configurations
    }
    
    class "PushAndPull_Variations" {
        Different room and box configurations
    }
    
    class "TwoPlayer_Variations" {
        Different room and box configurations
    }
    
    class "Boxoban_Variations" {
        Train/Test/Validation splits
    }
    
    "SokobanEnv" <|-- "SokobanEnv_Variations"
    "FixedTargetsSokobanEnv" <|-- "FixedTargets_Variations"
    "PushAndPullSokobanEnv" <|-- "PushAndPull_Variations"
    "TwoPlayerSokobanEnv" <|-- "TwoPlayer_Variations"
    "BoxobanEnv" <|-- "Boxoban_Variations"
```

Sources:
- [gym_sokoban/envs/sokoban_env_variations.py:1-391]()

## Environment Variation Classes

The `sokoban_env_variations.py` file contains numerous environment classes that extend the base environment types. Each variation configures parameters like room size, number of boxes, and maximum steps.

```mermaid
graph TD
    subgraph "Base Environment Types"
        SokobanEnv["SokobanEnv\n(Standard Sokoban rules)"]
        FixedTargets["FixedTargetsSokobanEnv\n(Fixed target matching)"]
        PushAndPull["PushAndPullSokobanEnv\n(Can pull boxes)"]
        TwoPlayer["TwoPlayerSokobanEnv\n(Two players)"]
        Boxoban["BoxobanEnv\n(Pre-generated levels)"]
    end
    
    subgraph "Environment Variations"
        Standard["SokobanEnv1, SokobanEnv2\nSokobanEnv_Small0, SokobanEnv_Small1\nSokobanEnv_Large0, SokobanEnv_Large1\nSokobanEnv_Huge0"]
        Fixed["FixedTargets_Env_v0\nFixedTargets_Env_v1\nFixedTargets_Env_v2\nFixedTargets_Env_v3"]
        PushPull["PushAndPull_Env_v0 to v5"]
        TwoPlayerVar["TwoPlayer_Env0 to Env5"]
        BoxobanVar["Boxban_Env0, Boxban_Env0_val\nBoxban_Env0_test, Boxban_Env1\nBoxban_Env1_val"]
    end
    
    SokobanEnv --> Standard
    FixedTargets --> Fixed
    PushAndPull --> PushPull
    TwoPlayer --> TwoPlayerVar
    Boxoban --> BoxobanVar
```

Sources:
- [gym_sokoban/envs/sokoban_env_variations.py:8-391]()

## Environment Registration Details

Each environment is registered with OpenAI Gym using a unique ID and corresponding entry point. The entry point specifies the class that implements the environment.

### Registration Configuration Structure

The environment registration is defined in `available_envs.json`, which has the following structure:

```mermaid
classDiagram
    class "EnvironmentRegistration" {
        +String id
        +String entry_point
    }
    
    note for "EnvironmentRegistration" "Example:\n{\n  'id': 'Sokoban-v0',\n  'entry_point': 'gym_sokoban.envs:SokobanEnv1'\n}"
```

Sources:
- [gym_sokoban/envs/available_envs.json:1-122]()

## Available Environments

The package registers a wide variety of Sokoban environments, organized into several categories:

1. **Standard Sokoban Environments** - Basic Sokoban puzzles with different room sizes and box counts
2. **Fixed Targets Environments** - Environments where boxes must be placed on specific matching targets
3. **Push and Pull Environments** - Environments where the player can both push and pull boxes
4. **Two Player Environments** - Environments with two players
5. **Boxoban Environments** - Environments using pre-generated levels from DeepMind

Below is a table of environment IDs and their corresponding implementation classes:

| Environment ID | Entry Point | Description |
|----------------|-------------|-------------|
| Sokoban-v0 | gym_sokoban.envs:SokobanEnv1 | Standard environment with 3 boxes and max 200 steps |
| Sokoban-v1 | gym_sokoban.envs:SokobanEnv | Standard environment with default parameters |
| Sokoban-v2 | gym_sokoban.envs:SokobanEnv2 | Standard environment with 5 boxes and max 200 steps |
| Sokoban-small-v0 | gym_sokoban.envs:SokobanEnv_Small0 | Small room (7×7) with 2 boxes |
| Sokoban-small-v1 | gym_sokoban.envs:SokobanEnv_Small1 | Small room (7×7) with 3 boxes |
| Sokoban-large-v0 | gym_sokoban.envs:SokobanEnv_Large0 | Large room (13×11) with 3 boxes |
| Sokoban-large-v1 | gym_sokoban.envs:SokobanEnv_Large1 | Large room (13×11) with 4 boxes |
| Sokoban-large-v2 | gym_sokoban.envs:SokobanEnv_Large2 | Large room (13×11) with 5 boxes |
| Sokoban-huge-v0 | gym_sokoban.envs:SokobanEnv_Huge0 | Huge room (13×13) with 5 boxes |
| FixedTarget-Sokoban-v0 | gym_sokoban.envs:FixedTargets_Env_v0 | Fixed targets, 10×10 room, 3 boxes |
| FixedTarget-Sokoban-v1 | gym_sokoban.envs:FixedTargets_Env_v1 | Fixed targets, 10×10 room, 4 boxes |
| FixedTarget-Sokoban-v2 | gym_sokoban.envs:FixedTargets_Env_v2 | Fixed targets, 7×7 room, 2 boxes |
| FixedTarget-Sokoban-v3 | gym_sokoban.envs:FixedTargets_Env_v3 | Fixed targets, 7×7 room, 3 boxes |
| PushAndPull-Sokoban-v0 | gym_sokoban.envs:PushAndPull_Env_v0 | Push and pull, 10×10 room, 3 boxes |
| PushAndPull-Sokoban-v1 | gym_sokoban.envs:PushAndPull_Env_v1 | Push and pull, 10×10 room, 4 boxes |
| PushAndPull-Sokoban-v2 | gym_sokoban.envs:PushAndPull_Env_v2 | Push and pull, 7×7 room, 2 boxes |
| PushAndPull-Sokoban-v3 | gym_sokoban.envs:PushAndPull_Env_v3 | Push and pull, 7×7 room, 3 boxes |
| PushAndPull-Sokoban-v4 | gym_sokoban.envs:PushAndPull_Env_v4 | Push and pull, 13×11 room, 4 boxes |
| PushAndPull-Sokoban-v5 | gym_sokoban.envs:PushAndPull_Env_v5 | Push and pull, 13×11 room, 5 boxes |
| TwoPlayer-Sokoban-v0 | gym_sokoban.envs:TwoPlayer_Env0 | Two players, 7×7 room, 2 boxes |
| TwoPlayer-Sokoban-v1 | gym_sokoban.envs:TwoPlayer_Env1 | Two players, 7×7 room, 3 boxes |
| TwoPlayer-Sokoban-v2 | gym_sokoban.envs:TwoPlayer_Env2 | Two players, 10×10 room, 3 boxes |
| TwoPlayer-Sokoban-v3 | gym_sokoban.envs:TwoPlayer_Env3 | Two players, 10×10 room, 4 boxes |
| TwoPlayer-Sokoban-v4 | gym_sokoban.envs:TwoPlayer_Env4 | Two players, 13×11 room, 3 boxes |
| TwoPlayer-Sokoban-v5 | gym_sokoban.envs:TwoPlayer_Env5 | Two players, 13×11 room, 4 boxes |
| Boxoban-Train-v0 | gym_sokoban.envs:Boxban_Env0 | Boxoban unfiltered training set |
| Boxoban-Test-v0 | gym_sokoban.envs:Boxban_Env0_test | Boxoban unfiltered test set |
| Boxoban-Val-v0 | gym_sokoban.envs:Boxban_Env0_val | Boxoban unfiltered validation set |
| Boxoban-Train-v1 | gym_sokoban.envs:Boxban_Env1 | Boxoban medium difficulty training set |
| Boxoban-Val-v1 | gym_sokoban.envs:Boxban_Env1_val | Boxoban medium difficulty validation set |

Sources:
- [gym_sokoban/envs/available_envs.json:1-122]()
- [gym_sokoban/envs/sokoban_env_variations.py:8-391]()
- [docs/variations/Boxoban.md:1-36]()

## Environment Usage Flow

The following diagram illustrates how the package structure supports the typical usage flow, from importing the package to using a specific environment:

```mermaid
sequenceDiagram
    participant User
    participant GymMake as "gym.make()"
    participant GymRegistry as "Gym Registry"
    participant InitPy as "gym_sokoban/__init__.py"
    participant EnvClass as "Environment Class"
    
    Note over InitPy: Package import time
    InitPy->>GymRegistry: Register all environments
    
    Note over User: Runtime
    User->>GymMake: gym.make("Sokoban-v0")
    GymMake->>GymRegistry: Look up "Sokoban-v0"
    GymRegistry->>GymMake: Return "gym_sokoban.envs:SokobanEnv1"
    GymMake->>EnvClass: Instantiate SokobanEnv1
    EnvClass->>User: Return environment instance
```

Sources:
- [gym_sokoban/__init__.py:1-19]()
- [gym_sokoban/envs/available_envs.json:1-122]()

---

# Page: Creating New Environments

# Creating New Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/variations/Boxoban.md](docs/variations/Boxoban.md)
- [examples/Human_Playing_Commandline.py](examples/Human_Playing_Commandline.py)
- [gym_sokoban/envs/available_envs.json](gym_sokoban/envs/available_envs.json)
- [gym_sokoban/envs/sokoban_env.py](gym_sokoban/envs/sokoban_env.py)
- [gym_sokoban/envs/sokoban_env_variations.py](gym_sokoban/envs/sokoban_env_variations.py)

</details>



## Purpose and Scope

This document provides a comprehensive guide for developers who want to create custom Sokoban environment variations in the gym-sokoban package. It covers extending the base environment, customizing parameters, implementing new game mechanics, and registering environments with the OpenAI Gym framework. For information about the existing environment variations, see [Environment Variations](#3).

## Environment Architecture Overview

Before creating a new environment, it's important to understand the existing architecture. The gym-sokoban package follows a hierarchical structure where all environments inherit from the base `SokobanEnv` class, which implements the OpenAI Gym interface.

```mermaid
classDiagram
    class "gym.Env" {
        +step(action)
        +reset()
        +render(mode)
        +close()
    }
    
    class "SokobanEnv" {
        +room_state
        +room_fixed
        +player_position
        +step(action, observation_mode)
        +reset(second_player, render_mode)
        +render(mode, close, scale)
        -_push(action)
        -_move(action)
        -_calc_reward()
        -_check_if_done()
    }
    
    class "FixedTargetsSokobanEnv" {
        -_calc_reward()
        -_update_box_mapping()
        -_check_if_all_boxes_on_target()
    }
    
    class "PushAndPullSokobanEnv" {
        +step(action, observation_mode)
        -_pull(action)
    }
    
    class "TwoPlayerSokobanEnv" {
        +player_positions
        +step(action, observation_mode)
        +reset(render_mode, second_player)
    }
    
    class "BoxobanEnv" {
        +reset()
        -select_room()
        -generate_room(select_map)
    }
    
    class "CustomEnv" {
        +__init__(**kwargs)
        +custom_method()
    }
    
    "gym.Env" <|-- "SokobanEnv"
    "SokobanEnv" <|-- "FixedTargetsSokobanEnv"
    "SokobanEnv" <|-- "PushAndPullSokobanEnv"
    "SokobanEnv" <|-- "TwoPlayerSokobanEnv"
    "SokobanEnv" <|-- "BoxobanEnv"
    "SokobanEnv" <|-- "CustomEnv"
```

Sources: [gym_sokoban/envs/sokoban_env.py:10-270](), [gym_sokoban/envs/sokoban_env_variations.py:1-5]()

## Basic Environment Creation

Creating a new Sokoban environment typically involves the following steps:

1. Decide which base environment to extend
2. Create a new class inheriting from the chosen base
3. Configure environment parameters
4. Override methods as needed for custom behavior
5. Register the environment with the OpenAI Gym framework

```mermaid
flowchart TD
    Start["Start Development"] --> DecideBase["Decide which base environment to extend"]
    DecideBase --> CreateClass["Create new class inheriting from base"]
    CreateClass --> ConfigParams["Configure environment parameters"]
    ConfigParams --> OverrideMethods["Override methods for custom behavior"]
    OverrideMethods --> RegisterEnv["Register environment with OpenAI Gym"]
    RegisterEnv --> TestEnv["Test your environment"]
    TestEnv --> End["End Development"]
```

Sources: [gym_sokoban/envs/sokoban_env_variations.py:8-391]()

## Step-by-Step Guide

### 1. Extending the Base Environment

The first step is to create a new class that inherits from `SokobanEnv` or one of its specialized variants. The choice depends on what type of environment you want to create:

- `SokobanEnv`: Standard Sokoban game
- `FixedTargetsSokobanEnv`: Each box must be placed on a specific target
- `PushAndPullSokobanEnv`: Player can both push and pull boxes
- `TwoPlayerSokobanEnv`: Two players can interact with the environment
- `BoxobanEnv`: Uses pre-generated levels from DeepMind

Here's how to create a simple variation of the standard environment:

```python
# Import the base environment
from .sokoban_env import SokobanEnv

# Create a new environment class
class CustomSokobanEnv(SokobanEnv):
    metadata = {
        'render.modes': ['human', 'rgb_array', 'tiny_human', 'tiny_rgb_array'],
        'render_modes': ['human', 'rgb_array', 'tiny_human', 'tiny_rgb_array'],
    }

    def __init__(self, **kwargs):
        # Set custom parameters with defaults
        kwargs['dim_room'] = kwargs.get('dim_room', (10, 10))
        kwargs['max_steps'] = kwargs.get('max_steps', 150)
        kwargs['num_boxes'] = kwargs.get('num_boxes', 4)
        kwargs['num_gen_steps'] = kwargs.get('num_gen_steps', 50)
        
        # Initialize the parent class
        super(CustomSokobanEnv, self).__init__(**kwargs)
```

Sources: [gym_sokoban/envs/sokoban_env_variations.py:8-17](), [gym_sokoban/envs/sokoban_env.py:16-49]()

### 2. Customizable Parameters

The `SokobanEnv` class supports several parameters that can be customized:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `dim_room` | Dimensions of the room as (height, width) | (10, 10) |
| `max_steps` | Maximum number of steps before episode termination | 120 |
| `num_boxes` | Number of boxes in the room | 4 |
| `num_gen_steps` | Number of steps for room generation | 1.7 * (dim_room[0] + dim_room[1]) |

Examples from existing environments:

```python
# Small environment with few boxes
class SokobanEnv_Small0(SokobanEnv):
    def __init__(self, **kwargs):
        kwargs['dim_room'] = kwargs.get('dim_room', (7, 7))
        kwargs['max_steps'] = kwargs.get('max_steps', 200)
        kwargs['num_boxes'] = kwargs.get('num_boxes', 2)
        super(SokobanEnv_Small0, self).__init__(**kwargs)

# Large environment with more boxes
class SokobanEnv_Large0(SokobanEnv):
    def __init__(self, **kwargs):
        kwargs['dim_room'] = kwargs.get('dim_room', (13, 11))
        kwargs['max_steps'] = kwargs.get('max_steps', 300)
        kwargs['num_boxes'] = kwargs.get('num_boxes', 3)
        kwargs['num_gen_steps'] = kwargs.get('num_gen_steps', 43)
        super(SokobanEnv_Large0, self).__init__(**kwargs)
```

Sources: [gym_sokoban/envs/sokoban_env_variations.py:33-70](), [gym_sokoban/envs/sokoban_env.py:16-49]()

### 3. Implementing Custom Game Mechanics

To implement new game mechanics, you'll need to override specific methods of the base environment. Here are some common methods to override:

| Method | Purpose | When to Override |
|--------|---------|------------------|
| `step(action, observation_mode)` | Processes actions and returns observations | When changing core gameplay mechanics |
| `_calc_reward()` | Calculates rewards based on game state | When modifying the reward structure |
| `reset()` | Initializes or reinitializes the environment | When changing room generation or initialization |
| `_check_if_done()` | Determines if the episode is complete | When adding new termination conditions |

For example, to add a custom reward structure:

```python
class CustomRewardSokobanEnv(SokobanEnv):
    def __init__(self, **kwargs):
        # Set custom parameters
        super(CustomRewardSokobanEnv, self).__init__(**kwargs)
        
        # Custom reward parameters
        self.custom_reward = 5.0
        
    def _calc_reward(self):
        # Call parent method first
        super()._calc_reward()
        
        # Add custom reward logic
        if some_condition:
            self.reward_last += self.custom_reward
```

Sources: [gym_sokoban/envs/sokoban_env.py:158-186]()

## Registering New Environments

Once you've created your custom environment class, you need to register it with the OpenAI Gym framework to make it accessible through the `gym.make()` function. The gym-sokoban package registers environments through the `available_envs.json` file.

### Registration Process

1. Add your environment class to an appropriate module (usually in `gym_sokoban/envs/`)
2. Add an entry to `available_envs.json` with an ID and entry point
3. Make sure the entry point refers to the correct class path

Here's an example entry from `available_envs.json`:

```json
{
  "id": "Custom-Sokoban-v0",
  "entry_point": "gym_sokoban.envs:CustomSokobanEnv"
}
```

Where `CustomSokobanEnv` is the name of your environment class, and `gym_sokoban.envs` is the module where it's defined.

Sources: [gym_sokoban/envs/available_envs.json:1-122]()

## Examples and Patterns

Let's look at some common patterns for creating environment variations:

### 1. Size Variations

One of the simplest variations is changing the room size and number of boxes:

```python
class SokobanEnv_Small(SokobanEnv):
    def __init__(self, **kwargs):
        kwargs['dim_room'] = kwargs.get('dim_room', (7, 7))
        kwargs['num_boxes'] = kwargs.get('num_boxes', 2)
        super(SokobanEnv_Small, self).__init__(**kwargs)

class SokobanEnv_Large(SokobanEnv):
    def __init__(self, **kwargs):
        kwargs['dim_room'] = kwargs.get('dim_room', (13, 11))
        kwargs['num_boxes'] = kwargs.get('num_boxes', 4)
        super(SokobanEnv_Large, self).__init__(**kwargs)
```

Sources: [gym_sokoban/envs/sokoban_env_variations.py:33-70]()

### 2. New Game Mechanics

Adding new game mechanics involves overriding core methods. For example, the `PushAndPullSokobanEnv` extends the standard environment by allowing the player to pull boxes:

```python
class PushAndPullSokobanEnv(SokobanEnv):
    def step(self, action, observation_mode='rgb_array'):
        # Handle pull actions (typically actions 9-12)
        if action > 8:
            moved_player, moved_box = self._pull(action - 8)
        else:
            # Use the standard step method for other actions
            return super().step(action, observation_mode)
            
    def _pull(self, action):
        # Implement box pulling logic
        # ...
```

Sources: [gym_sokoban/envs/sokoban_env_variations.py:171-238]()

### 3. Custom Room Generation

The `BoxobanEnv` variation uses pre-generated levels instead of randomly generating them:

```python
class BoxobanEnv(SokobanEnv):
    def reset(self):
        # Select a pre-generated room instead of generating one
        room_fixed, room_state, box_mapping = self.select_room()
        self.room_fixed = room_fixed
        self.room_state = room_state
        self.box_mapping = box_mapping
        
        # Rest of reset logic
        # ...
```

Sources: [gym_sokoban/envs/sokoban_env_variations.py:333-367](), [docs/variations/Boxoban.md:1-36]()

## Environment Testing

Once you've created your custom environment, it's important to test it to ensure it works as expected. The repository includes an example script (`Human_Playing_Commandline.py`) that allows you to interact with the environment manually, which can be useful for testing.

To test your environment using this script:

1. Make sure your environment is registered
2. Run the script with your environment ID:
   ```
   python examples/Human_Playing_Commandline.py --env Custom-Sokoban-v0
   ```

Sources: [examples/Human_Playing_Commandline.py:1-111]()

## Best Practices

When creating new environments, consider these best practices:

1. **Clear Naming**: Use descriptive names for your environment classes and their corresponding IDs
2. **Parameter Flexibility**: Allow parameters to be overridden through the constructor
3. **Code Reuse**: Extend existing specialized environments when possible rather than duplicating code
4. **Documentation**: Document your environment's rules, parameters, and any custom mechanics
5. **Version Numbering**: Use versioning in your environment IDs (e.g., v0, v1) to allow for future improvements

A good structure for the environment ID is `{Mechanic}-Sokoban-{Size}-v{Version}`, such as `PushAndPull-Sokoban-Small-v0`.

## Conclusion

Creating custom Sokoban environments allows you to tailor the challenge to specific research needs or learning objectives. By extending the base environments and customizing parameters, you can create a wide variety of puzzle challenges while maintaining compatibility with the OpenAI Gym interface.

The flexibility of the architecture makes it easy to implement new game mechanics, reward structures, or room configurations while leveraging the existing code for rendering, room generation, and player control.