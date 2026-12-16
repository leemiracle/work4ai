<!-- source: DeepWiki mcp.deepwiki.com · repo mpSchrader/gym-sokoban · page 1 Overview · fetched 2026-12-07 -->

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

