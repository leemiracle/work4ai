<!-- source: DeepWiki mcp.deepwiki.com · repo oxwhirl/pymarl · page 4 StarCraft II Environment · fetched 2026-11-13 -->

# StarCraft II Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install_sc2.sh](install_sc2.sh)
- [src/config/envs/sc2.yaml](src/config/envs/sc2.yaml)
- [src/config/envs/sc2_beta.yaml](src/config/envs/sc2_beta.yaml)
- [src/main.py](src/main.py)

</details>



This document provides a comprehensive guide to the StarCraft II environment in PyMARL. It covers configuration options, observation spaces, reward mechanisms, and available scenarios. For information about running experiments with this environment, see [Running Experiments](#5).

## Overview

The StarCraft II environment in PyMARL is built on top of the StarCraft Multi-Agent Challenge (SMAC), which leverages Blizzard's StarCraft II API to create scenarios for testing multi-agent reinforcement learning algorithms. This environment provides controlled micromanagement scenarios where each unit is controlled by an individual agent that must coordinate with other agents to defeat enemy units.

```mermaid
graph TD
    subgraph "PyMARL Framework"
        Runner["Runner System"]
        Config["Configuration System"]
        Algs["MARL Algorithms"]
    end
    
    subgraph "SC2 Environment"
        SC2Env["SC2Env Class"]
        SMAC["SMAC Interface"]
        MapDef["Map Definitions"]
        ObsBuilder["Observation Builder"]
        Rewards["Reward Calculation"]
    end
    
    subgraph "StarCraft II Resources"
        SC2API["SC2 API"]
        Maps["SMAC Map Files"]
    end
    
    Config --> |"env_args"| SC2Env
    Runner --> |"interact with"| SC2Env
    SC2Env --> |"use"| SMAC
    SMAC --> |"load"| MapDef
    SMAC --> |"generate"| ObsBuilder
    SMAC --> |"calculate"| Rewards
    SMAC --> |"communicate with"| SC2API
    SC2API --> |"loads"| Maps
    Algs --> |"consume observations"| ObsBuilder
    Algs --> |"receive rewards"| Rewards
```

Sources: [src/config/envs/sc2.yaml](), [install_sc2.sh]()

## Installation

The StarCraft II environment requires both the StarCraft II game client and SMAC maps. PyMARL includes a convenience script to handle the installation process:

1. The `install_sc2.sh` script downloads and installs StarCraft II v4.10
2. It sets up the appropriate environment variables
3. It downloads and installs the SMAC maps into the correct directory

```bash
# Execute from your PyMARL directory
./install_sc2.sh
```

Sources: [install_sc2.sh:1-42]()

## Configuration Options

The SC2 environment can be configured through YAML files located in `src/config/envs/`. The default configuration is in `sc2.yaml`, with an alternative in `sc2_beta.yaml`.

### Core Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `map_name` | Specifies which SMAC scenario to load | `"3m"` |
| `difficulty` | Controls the difficulty of the enemy AI | `"7"` |
| `step_mul` | Controls the game speed (higher = faster) | `8` |
| `move_amount` | Distance units move when given a move command | `2` |
| `seed` | Random seed for reproducibility | `null` |

### Observation Space Configuration

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `obs_all_health` | Include health of all units | `True` |
| `obs_own_health` | Include health of agent's own unit | `True` |
| `obs_last_action` | Include agent's previous action in observation | `False` |
| `obs_pathing_grid` | Include pathing information | `False` |
| `obs_terrain_height` | Include terrain height in observation | `False` |
| `obs_instead_of_state` | Use agent observations instead of global state | `False` |
| `state_last_action` | Include last actions in global state | `True` |
| `state_timestep_number` | Include timestep in global state | `False` |

### Reward Configuration

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `reward_death_value` | Reward/penalty for unit death | `10` |
| `reward_win` | Reward for winning the scenario | `200` |
| `reward_defeat` | Reward for losing the scenario | `0` |
| `reward_negative_scale` | Scale factor for negative rewards | `0.5` |
| `reward_only_positive` | If True, only positive rewards are given | `True` |
| `reward_scale` | Whether to scale rewards | `True` |
| `reward_scale_rate` | Rate at which to scale rewards | `20` |
| `reward_sparse` | If True, only terminal rewards are given | `False` |

### Debugging Configuration

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `debug` | Enable debug mode | `False` |
| `replay_dir` | Directory to save replays | `""` |
| `replay_prefix` | Prefix for replay files | `""` |

Sources: [src/config/envs/sc2.yaml:1-40](), [src/config/envs/sc2_beta.yaml:1-39]()

## Configuration Flow

The following diagram illustrates how SC2 environment configurations are loaded and processed:

```mermaid
flowchart TD
    A["Command Line Arguments"] --> B["main.py"]
    B --> |"--env-config=sc2"| C["Load SC2 Configuration"]
    
    subgraph "Configuration Loading"
        C --> D["src/config/envs/sc2.yaml"]
        F["src/config/default.yaml"] --> G["Base Configuration"]
        D --> G
    end
    
    G --> H["Complete Configuration"]
    H --> I["Environment Initialization"]
    I --> J["SC2Env Instance"]
    
    J --> K["Reset Environment"]
    K --> L["Episode Start"]
    L --> M["Agent-Environment Interaction"]
```

Sources: [src/main.py:73-98](), [src/config/envs/sc2.yaml]()

## SMAC Scenarios

The StarCraft II environment includes various map scenarios, each presenting different challenges for coordination. Maps are specified via the `map_name` parameter in the configuration.

### Available Map Types

1. **Symmetric Maps**: Equal number and types of units on both sides
   - `3m`: 3 Marines vs 3 Marines
   - `8m`: 8 Marines vs 8 Marines
   - `25m`: 25 Marines vs 25 Marines
   - `5m_vs_6m`: 5 Marines vs 6 Marines

2. **Asymmetric Maps**: Different unit compositions
   - `MMM`: 1 Medivac, 2 Marauders, 7 Marines vs same
   - `MMM2`: 1 Medivac, 2 Marauders, 7 Marines vs 1 Medivac, 3 Marauders, 8 Marines
   - `2s3z`: 2 Stalkers & 3 Zealots vs same
   - `3s5z`: 3 Stalkers & 5 Zealots vs same
   - `1c3s5z`: 1 Colossus, 3 Stalkers & 5 Zealots vs same

3. **Micro-trick Maps**: Require specific micromanagement techniques
   - `corridor`: 6 Zealots vs 24 Zerglings
   - `6h_vs_8z`: 6 Hydralisks vs 8 Zealots
   - `bane_vs_bane`: 20 Zerglings & 4 Banelings vs same

Sources: [install_sc2.sh:27-39]()

## Environment Structure

The SC2 environment in PyMARL follows this structure:

```mermaid
classDiagram
    class SC2Environment {
        +reset()
        +step(actions)
        +get_obs()
        +get_state()
        +get_avail_actions()
        +get_total_actions()
        +get_stats()
    }
    
    class SMACInterface {
        +setup_scenario(map_name)
        +reset()
        +step(actions)
        +get_unit_sizes()
        +get_unit_types()
    }
    
    class ObservationBuilder {
        +get_obs()
        +get_state()
        +get_avail_actions()
    }
    
    class RewardCalculator {
        +compute_reward()
        +win_counted
        +defeat_counted
    }
    
    SC2Environment --> SMACInterface: uses
    SMACInterface --> ObservationBuilder: creates
    SMACInterface --> RewardCalculator: creates
    ObservationBuilder -- RewardCalculator: share state
```

Sources: [src/config/envs/sc2.yaml]()

## Observation and State Spaces

The StarCraft II environment provides both local observations (per-agent view) and global state information.

### Agent Observations

Each agent receives an observation vector that may include:

- **Unit Information**: Health, shield, position, unit type
- **Ally Information**: Relative positions, health, and shield of visible allies
- **Enemy Information**: Relative positions, health, and shield of visible enemies
- **Spatial Information**: Pathing grid, terrain height (if enabled)
- **History**: Last action (if enabled)

The specific composition of the observation vector depends on the configuration parameters like `obs_all_health`, `obs_pathing_grid`, etc.

### Global State

The global state contains information about all units, regardless of individual agents' visibility. This includes:

- **All Unit Information**: Health, shields, positions for all units
- **Previous Actions**: Last actions taken by all agents (if `state_last_action` is enabled)
- **Timestep**: Current timestep number (if `state_timestep_number` is enabled)

The global state is used during centralized training but is not available during decentralized execution.

Sources: [src/config/envs/sc2.yaml:8-15](), [src/config/envs/sc2.yaml:26-27]()

## Reward System

The StarCraft II environment provides a flexible reward system that can be customized through configuration parameters.

### Default Reward Mechanism

By default, agents receive rewards for:
- Dealing damage to enemy units (proportional to damage dealt)
- Killing enemy units (`reward_death_value`)
- Winning the scenario (`reward_win`)

The default configuration scales positive rewards (`reward_scale` and `reward_scale_rate`) and reduces negative rewards (`reward_negative_scale`).

### Reward Variants

Several variants can be configured:
- **Sparse Rewards**: Only terminal rewards are given (`reward_sparse`)
- **Only Positive**: Negative rewards are eliminated (`reward_only_positive`)
- **Custom Scaling**: Adjust the impact of different reward components

The following diagram illustrates the reward calculation process:

```mermaid
flowchart TD
    A["Agent Actions"] --> B["Environment Step"]
    B --> C["Raw Reward Calculation"]
    C --> D{{"reward_sparse?"}}
    D -->|"Yes"| E["Only Terminal Rewards"]
    D -->|"No"| F["Full Step Rewards"]
    
    F --> G{{"reward_only_positive?"}}
    G -->|"Yes"| H["Filter Negative Rewards"]
    G -->|"No"| I["Keep All Rewards"]
    
    I --> J{{"reward_scale?"}}
    J -->|"Yes"| K["Apply Scaling"]
    J -->|"No"| L["Raw Rewards"]
    
    H --> J
    E --> M["Final Reward"]
    K --> M
    L --> M
```

Sources: [src/config/envs/sc2.yaml:16-23]()

## Usage Example

To use a specific StarCraft II environment configuration, you can specify it when running experiments:

```bash
# Run with default SC2 configuration (3m map)
python src/main.py --env-config=sc2

# Run with a specific map
python src/main.py --env-config=sc2 env_args.map_name=2s3z

# Run with modified reward settings
python src/main.py --env-config=sc2 env_args.reward_sparse=True env_args.reward_win=500
```

Source: [src/main.py:84]()

## Debugging and Visualization

The StarCraft II environment supports saving replay files for visualization and debugging. To enable this feature:

1. Set `replay_dir` to the directory where replays should be saved
2. Optionally set `replay_prefix` to add a prefix to replay filenames
3. The replays can be viewed using the StarCraft II client

Additionally, setting `debug` to `True` enables more verbose output about the environment state.

Sources: [src/config/envs/sc2.yaml:24-25](), [src/config/envs/sc2.yaml:32]()

---

