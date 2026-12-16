<!-- source: DeepWiki mcp.deepwiki.com · repo mpSchrader/gym-sokoban · page 3 Environment Variations · fetched 2026-12-07 -->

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

