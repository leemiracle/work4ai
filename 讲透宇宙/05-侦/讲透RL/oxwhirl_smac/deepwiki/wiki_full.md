# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/smac.md](docs/smac.md)

</details>



SMAC (StarCraft Multi-Agent Challenge) is a research environment designed for cooperative multi-agent reinforcement learning (MARL) based on Blizzard's StarCraft II RTS game. Developed by WhiRL (Whiteson Research Lab) at the University of Oxford, SMAC provides a versatile testbed for evaluating MARL algorithms in scenarios requiring coordination and teamwork.

Unlike the full StarCraft II learning environment (SC2LE), SMAC focuses specifically on decentralized micromanagement challenges, where each unit is controlled by an independent reinforcement learning agent. These agents must learn to work together to defeat enemy units controlled by the built-in StarCraft II AI. For information about installation and setup, see [Installation and Setup](#2).

Sources: [README.md:11-13](), [docs/smac.md:38-40]()

## System Architecture

SMAC is organized into several key components that work together to provide a comprehensive environment for multi-agent reinforcement learning research.

```mermaid
classDiagram
    class "MultiAgentEnv" {
        <<abstract>>
        +step(actions)
        +reset()
        +get_obs()
        +get_state()
        +get_avail_actions()
        +close()
    }
    
    class "StarCraft2Env" {
        -_episode_count: int
        -_episode_steps: int
        -_battle_won: bool
        -_sc2: SC2Process
        +step(actions)
        +reset()
        +get_obs()
        +get_state()
        +get_avail_agent_actions(agent_id)
        +save_replay()
        #_init_ally_unit_types()
        #_update_units()
        #_reward_battle()
    }
    
    class "StarCraft2PZEnv" {
        -env: StarCraft2Env
        -agents: list
        +reset()
        +step(actions)
        +observation_space(agent)
        +action_space(agent)
    }
    
    class "RLlibStarCraft2Env" {
        -_env: StarCraft2Env
        +observation_space: Dict
        +action_space: Discrete
        +reset()
        +step(action_dict)
    }
    
    MultiAgentEnv <|-- StarCraft2Env
    StarCraft2Env <.. StarCraft2PZEnv: wraps
    StarCraft2Env <.. RLlibStarCraft2Env: wraps
```

The core component is the `StarCraft2Env` class that inherits from the abstract `MultiAgentEnv` interface. This environment communicates with the StarCraft II game engine using the SC2 API. SMAC provides framework-specific wrappers (`StarCraft2PZEnv` for PettingZoo and `RLlibStarCraft2Env` for RLlib) to facilitate integration with popular reinforcement learning frameworks.

Sources: [README.md:13-15](), [docs/smac.md:128-130]()

## Environment Interaction Flow

The following diagram illustrates how agents interact with the SMAC environment:

```mermaid
sequenceDiagram
    participant "Agent" as Agent
    participant "StarCraft2Env" as Env
    participant "StarCraft II Game" as SC2
    
    Agent->>Env: reset()
    Env->>SC2: Initialize game state
    SC2-->>Env: Initial state
    Env-->>Agent: get_obs(), get_state(), get_avail_actions()
    
    loop Until episode ends
        Agent->>Env: step(actions)
        Env->>SC2: Execute actions
        SC2-->>Env: New game state
        Env->>Env: Calculate rewards
        Env-->>Agent: observations, rewards, done
    end
    
    Agent->>Env: close()
    Env->>SC2: Terminate game
```

A typical interaction begins with resetting the environment, which initializes the game state in StarCraft II. Then, in each step, agents:
1. Receive observations about their local view
2. Select actions from their available action set
3. Submit actions to the environment
4. Receive rewards and new observations

This cycle continues until the episode terminates, either when all units of one army are defeated or when the time limit is reached.

Sources: [README.md:151-189](), [docs/smac.md:99-119]()

## State and Observation Space

SMAC provides both local observations for each agent and a global state for centralized training approaches:

```mermaid
flowchart TD
    subgraph "Agent Observation Space"
        direction TB
        LocalObs["Local Observation"]
        UnitFeatures["Unit Features:
        - distance
        - relative x, y
        - health, shield
        - unit_type"]
        TerrainFeatures["Terrain Features:
        - height
        - walkability"]
        LastActions["Last Actions of
        Visible Allies"]
        
        LocalObs --> UnitFeatures
        LocalObs --> TerrainFeatures
        LocalObs --> LastActions
    end
    
    subgraph "Global State"
        direction TB
        State["Global State"]
        AllUnits["All Units:
        - coordinates
        - unit features"]
        UnitAttributes["Unit Attributes:
        - energy (Medivacs)
        - cooldown (others)"]
        AllActions["Last Actions of
        All Agents"]
        
        State --> AllUnits
        State --> UnitAttributes
        State --> AllActions
    end
```

Each agent receives observations limited to its sight range (9 units), creating partial observability. This includes information about visible allies and enemies, terrain features, and recent actions of visible allies. The global state, available only during centralized training, contains information about all units on the map.

Sources: [docs/smac.md:99-108]()

## Action Space

The action space in SMAC is discrete and consists of:
- Movement commands in four directions (north, south, east, west)
- Attack commands targeting specific enemy units
- Stop command
- No-operation (mandatory for dead agents)
- Heal commands for Medivac units

Agents can only attack enemies within their shooting range (6 units), which is smaller than their sight range. This constraint enforces movement before engagement and creates interesting strategic challenges.

Sources: [docs/smac.md:112-118]()

## Reward System

SMAC supports two reward structures:

| Reward Type | Description |
|-------------|-------------|
| Sparse | +1 for winning, -1 for losing an episode |
| Shaped (default) | Rewards based on damage dealt/received, units killed/lost, and battle outcome |

The shaped reward system encourages agents to learn effective combat tactics, while the sparse reward option provides a more challenging learning environment.

Sources: [docs/smac.md:120-124]()

## Scenarios and Maps

SMAC includes various combat scenarios designed to test different aspects of multi-agent coordination:

```mermaid
flowchart TD
    subgraph "SMAC Scenarios"
        direction TB
        Symmetric["Symmetric Scenarios"]
        Asymmetric["Asymmetric Scenarios"]
        MicroTrick["Micro-Trick Scenarios"]
        
        Symmetric --> Homogeneous["Homogeneous (e.g., 3m, 8m)
        - Same unit type on both sides"]
        Symmetric --> Heterogeneous["Heterogeneous (e.g., 2s3z, MMM)
        - Mixed unit types"]
        
        Asymmetric --> OutnumberedAllies["Outnumbered Allied Army
        (e.g., 5m_vs_6m, MMM2)"]
        
        MicroTrick --> FocusFire["Focus Fire (e.g., 6h_vs_8z)"]
        MicroTrick --> Kiting["Kiting (e.g., 3s_vs_5z)"]
        MicroTrick --> Positioning["Positioning (e.g., corridor)"]
    end
```

Each scenario requires different coordination strategies to succeed. Maps range from simple symmetric confrontations to complex scenarios requiring specialized micro-techniques such as focus fire, kiting, and optimal positioning.

Sources: [docs/smac.md:42-96]()

## Framework Integrations

SMAC provides integrations with popular reinforcement learning frameworks:

```mermaid
flowchart TD
    subgraph "Core SMAC"
        SC2Env["StarCraft2Env"]
    end
    
    subgraph "Framework Integrations"
        direction TB
        PZ["PettingZoo Integration
        (StarCraft2PZEnv)"]
        RL["RLlib Integration
        (RLlibStarCraft2Env)"]
    end
    
    subgraph "Example Applications"
        direction TB
        Random["Random Agents Example"]
        PZDemo["PettingZoo Examples"]
        RLlibQMIX["RLlib QMIX Example"]
        RLlibPPO["RLlib PPO Example"]
    end
    
    SC2Env --> PZ
    SC2Env --> RL
    SC2Env --> Random
    PZ --> PZDemo
    RL --> RLlibQMIX
    RL --> RLlibPPO
```

### PettingZoo Integration
The `StarCraft2PZEnv` class provides compatibility with the PettingZoo API, allowing SMAC to be used with PettingZoo-compatible algorithms and visualized with PyGame rendering.

### RLlib Integration
The `RLlibStarCraft2Env` adapter enables SMAC to work with RLlib, supporting scalable algorithms like PPO and QMIX.

Sources: [README.md:191-197]()

## Basic Usage Example

Here's how to use SMAC's core functionality:

1. Import the environment and create an instance:
```python
from smac.env import StarCraft2Env
env = StarCraft2Env(map_name="8m")
```

2. Get environment information:
```python
env_info = env.get_env_info()
n_actions = env_info["n_actions"]
n_agents = env_info["n_agents"]
```

3. Reset the environment to start an episode:
```python
env.reset()
```

4. In each step:
   - Get observations and available actions
   - Select actions for each agent
   - Execute actions and receive rewards

5. Close the environment when done:
```python
env.close()
```

For more advanced usage patterns, including framework-specific examples, see [Examples and Usage](#6).

Sources: [README.md:151-189]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [setup.py](setup.py)

</details>



This page guides you through the complete installation process for the SMAC (StarCraft Multi-Agent Challenge) environment. We'll cover everything you need to get started, including installing SMAC, setting up StarCraft II, downloading the required maps, and verifying your installation works correctly.

For information about using the environment after installation, see [Core Environment](#3).

## Prerequisites

Before installing SMAC, ensure you have:

- Python 3.6 or higher
- pip package manager (preferably the latest version)
- Sufficient disk space (approximately 5GB for StarCraft II)
- Internet connection for downloading StarCraft II and SMAC maps

## Installation Workflow

```mermaid
flowchart TD
    A["Install SMAC Package"] --> B["Install StarCraft II Game"]
    B --> C["Download & Install SMAC Maps"]
    C --> D["Set Environment Variables (if needed)"]
    D --> E["Test Installation"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

Sources: [README.md:25-38](), [README.md:52-65](), [README.md:63-67](), [README.md:87-93]()

## Installing SMAC

There are three methods to install SMAC, depending on your needs:

### Method 1: Direct pip installation

For users who simply want to use SMAC:

```bash
pip install git+https://github.com/oxwhirl/smac.git
```

### Method 2: Clone and install

For users who want access to the source code:

```bash
git clone https://github.com/oxwhirl/smac.git
pip install -e smac/
```

### Method 3: Developer installation

For developers who want to extend or modify SMAC:

```bash
git clone https://github.com/oxwhirl/smac.git
cd smac
pip install -e ".[dev]"
pre-commit install
```

The developer installation includes additional tools for code formatting and linting.

Sources: [README.md:25-47](), [setup.py:21-28](), [.pre-commit-config.yaml:1-13]()

## Dependencies

SMAC relies on several dependencies that will be automatically installed:

| Dependency | Version | Purpose |
|------------|---------|---------|
| protobuf | <3.21 | Protocol Buffers for SC2 API communication |
| pysc2 | >=3.0.0 | DeepMind's Python environment for StarCraft II |
| s2clientprotocol | >=4.10.1.75800.0 | StarCraft II client protocol |
| absl-py | >=0.1.0 | Google's Python library for flags |
| numpy | >=1.10 | Numerical computing library |
| pygame | >=2.0.0 | Graphics library used for rendering |

Sources: [setup.py:53-60]()

## Component Relationships

```mermaid
graph TD
    subgraph "User Installation"
        SC2["StarCraft II Game"]
        SMAC["SMAC Package"]
        Maps["SMAC Maps"]
        Deps["Python Dependencies"]
        
        SMAC --> Deps
        SC2 <--> SMAC
        Maps --> SC2
    end
    
    subgraph "Python Dependencies"
        pysc2["pysc2 ≥ 3.0.0"]
        s2protocol["s2clientprotocol ≥ 4.10.1"]
        protobuf["protobuf < 3.21"]
        numpy["numpy ≥ 1.10"]
        pygame["pygame ≥ 2.0.0"]
        absl["absl-py ≥ 0.1.0"]
    end
    
    SMAC -.- pysc2
    pysc2 -.- s2protocol
    s2protocol -.- protobuf
```

Sources: [setup.py:53-60](), [README.md:13-15]()

## Installing StarCraft II

SMAC is based on the full game of StarCraft II (versions ≥ 3.16.1). The installation process varies by operating system.

### Linux Installation

1. Download StarCraft II from Blizzard's repository: [https://github.com/Blizzard/s2client-proto#downloads](https://github.com/Blizzard/s2client-proto#downloads)
2. Extract the game to your preferred location (default: `~/StarCraftII/`)
3. If you install to a non-default location, set the environment variable:
   ```bash
   export SC2PATH=/path/to/StarCraftII
   ```

### MacOS/Windows Installation

1. Install StarCraft II from [Battle.net](https://battle.net)
2. The free [Starter Edition](http://battle.net/sc2/en/legacy-of-the-void/) is sufficient
3. If using the default install location, PySC2 will find the game automatically
4. Otherwise, set the environment variable:
   - Windows: `set SC2PATH=C:\path\to\StarCraftII`
   - MacOS: `export SC2PATH=/Applications/StarCraft II`

> **Important Note**: Pay attention to the version of StarCraft II used for your experiments. Performance is not always comparable between versions. The results in the original SMAC paper used SC2.4.6.2.69232, not SC2.4.10.

Sources: [README.md:52-61](), [README.md:8-9]()

## Directory Structure After Installation

```mermaid
graph TD
    Root["SC2PATH (e.g. ~/StarCraftII)"]
    Maps["Maps/"]
    SMAC_Maps["SMAC_Maps/"]
    SC2_Bin["Versions/"]
    
    Root --> Maps
    Root --> SC2_Bin
    Maps --> SMAC_Maps
    
    SMAC_Maps --> Map1["3m.SC2Map"]
    SMAC_Maps --> Map2["8m.SC2Map"]
    SMAC_Maps --> Map3["2s3z.SC2Map"]
    SMAC_Maps --> MapN["...other maps"]
```

Sources: [README.md:63-67]()

## Installing SMAC Maps

SMAC includes pre-configured combat scenarios with custom maps. These must be installed into your StarCraft II directory.

### Method 1: Download and extract

1. Download the [SMAC Maps](https://github.com/oxwhirl/smac/releases/download/v0.1-beta1/SMAC_Maps.zip)
2. Extract the downloaded ZIP file
3. Move or copy the extracted `SMAC_Maps` directory to your `$SC2PATH/Maps` directory

### Method 2: Copy from SMAC repository

If you installed SMAC via git clone:

1. Locate the SMAC maps in the repository: `smac/env/starcraft2/maps/SMAC_Maps`
2. Copy this directory to your `$SC2PATH/Maps` directory

### Verifying Available Maps

To see a list of all available SMAC maps, along with information about each scenario:

```bash
python -m smac.bin.map_list
```

This command displays map names, the number of ally and enemy units, and the episode limit for each map.

Sources: [README.md:63-75]()

## Testing Your Installation

To verify that SMAC, StarCraft II, and the maps are correctly installed:

```bash
python -m smac.examples.random_agents
```

This command runs a simple example where random agents control units in the "8m" scenario. If everything is installed correctly, you should see StarCraft II launch, and output in the console showing episodes running and rewards being calculated.

Sources: [README.md:87-93](), [README.md:151-188]()

## Troubleshooting Common Issues

### Environment Variable Not Set

**Issue**: SMAC cannot find StarCraft II installation
**Solution**: Set the `SC2PATH` environment variable to point to your StarCraft II installation directory

### Maps Not Found

**Issue**: Error about missing maps when running examples
**Solution**: Verify that the SMAC maps are correctly installed in `$SC2PATH/Maps/SMAC_Maps/`

### Dependencies Conflicts

**Issue**: Errors related to protobuf or other dependencies
**Solution**: Try upgrading pip and reinstalling with specific versions:
```bash
pip install --upgrade pip
pip install protobuf==3.20.0 pysc2>=3.0.0
```

### Python Version Compatibility

**Issue**: Errors related to Python version compatibility
**Solution**: SMAC works best with Python 3.6-3.8. Consider creating a dedicated virtual environment:
```bash
python3 -m venv smac_env
source smac_env/bin/activate  # On Windows: smac_env\Scripts\activate
pip install --upgrade pip
# Then install SMAC
```

Sources: [setup.py:53-60](), [README.md:49]()

## Next Steps

After completing the installation, you can:

1. Run the SMAC examples to explore the environment
2. Learn about the [Core Environment](#3) features
3. Explore the [Maps and Scenarios](#4) included with SMAC
4. Try the [Framework Integrations](#5) with PettingZoo and RLlib

The [Examples and Usage](#6) page provides more detailed information on how to use SMAC with different reinforcement learning frameworks and algorithms.

---

# Page: Core Environment

# Core Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [smac/env/__init__.py](smac/env/__init__.py)
- [smac/env/multiagentenv.py](smac/env/multiagentenv.py)
- [smac/env/starcraft2/__init__.py](smac/env/starcraft2/__init__.py)
- [smac/env/starcraft2/starcraft2.py](smac/env/starcraft2/starcraft2.py)

</details>



The Core Environment in SMAC (StarCraft Multi-Agent Challenge) provides the foundation for creating and interacting with multi-agent reinforcement learning scenarios in StarCraft II. This page documents the architecture and implementation of the core environment components, explaining how they interface with the StarCraft II game and provide the necessary abstractions for reinforcement learning algorithms.

For information about specific maps and scenarios, see [Maps and Scenarios](#4). For framework integrations like PettingZoo and RLlib, see [Framework Integrations](#5).

## Architecture Overview

The core environment architecture consists of an abstract `MultiAgentEnv` interface and its concrete implementation `StarCraft2Env`, which establishes communication with the StarCraft II game and manages the environment state, observations, actions, and rewards.

```mermaid
classDiagram
    class MultiAgentEnv {
        <<abstract>>
        +step(actions)
        +get_obs()
        +get_state()
        +get_avail_actions()
        +reset()
        +render()
        +close()
        +save_replay()
        +get_env_info()
    }
    
    class StarCraft2Env {
        -map_name: str
        -n_agents: int
        -n_enemies: int
        -episode_limit: int
        -agents: dict
        -enemies: dict
        -_controller: SC2 Controller
        -_obs: SC2 Observation
        +reset()
        +step(actions)
        +get_obs()
        +get_state()
        +get_avail_actions()
        +reward_battle()
        +get_agent_action(a_id, action)
        +init_units()
        +update_units()
        +save_replay()
    }
    
    MultiAgentEnv <|-- StarCraft2Env
```

Sources: [smac/env/multiagentenv.py:6-68](), [smac/env/starcraft2/starcraft2.py:61-1007]()

## MultiAgentEnv Interface

The `MultiAgentEnv` abstract class defines the core interface that all multi-agent environments in SMAC must implement. It establishes the contract for environment interaction, regardless of the specific game or scenario.

```mermaid
classDiagram
    class MultiAgentEnv {
        <<abstract>>
        +step(actions): reward, terminated, info
        +get_obs(): list
        +get_obs_agent(agent_id): observation
        +get_obs_size(): int
        +get_state(): state
        +get_state_size(): int
        +get_avail_actions(): list
        +get_avail_agent_actions(agent_id): list
        +get_total_actions(): int
        +reset(): observations, state
        +render()
        +close()
        +seed()
        +save_replay()
        +get_env_info(): dict
    }
```

Sources: [smac/env/multiagentenv.py:6-68]()

The `MultiAgentEnv` interface provides methods for:

- **Environment Control**: `reset()`, `step()`, `close()`, and `seed()`
- **Observation and State Access**: `get_obs()`, `get_obs_agent()`, `get_state()`
- **Action Space Handling**: `get_avail_actions()`, `get_avail_agent_actions()`, `get_total_actions()`
- **Environment Information**: `get_env_info()`
- **Visualization**: `render()`, `save_replay()`

This interface ensures a consistent API for all multi-agent environments, allowing algorithms to be developed independently of the specific environment implementation.

## StarCraft2Env Implementation

The `StarCraft2Env` class provides a concrete implementation of the `MultiAgentEnv` interface for StarCraft II scenarios. It handles the communication with the StarCraft II game, manages the environment state, and implements the reinforcement learning environment logic.

### Initialization and Configuration

The `StarCraft2Env` constructor takes numerous parameters to configure the environment:

```mermaid
flowchart LR
    subgraph "StarCraft2Env Configuration"
        MapParams["Map Parameters:
        - map_name
        - step_mul
        - move_amount
        - difficulty"]
        
        ObsParams["Observation Parameters:
        - obs_all_health
        - obs_own_health
        - obs_last_action
        - obs_pathing_grid
        - obs_terrain_height
        - obs_timestep_number"]
        
        StateParams["State Parameters:
        - obs_instead_of_state
        - state_last_action
        - state_timestep_number"]
        
        RewardParams["Reward Parameters:
        - reward_sparse
        - reward_only_positive
        - reward_death_value
        - reward_win
        - reward_defeat
        - reward_scale"]
        
        OtherParams["Other Parameters:
        - replay_dir
        - window_size
        - heuristic_ai
        - debug"]
    end
```

Sources: [smac/env/starcraft2/starcraft2.py:66-195]()

The environment can be extensively configured through these parameters, allowing for customization of:
- Map selection and difficulty
- Observation and state representation
- Reward structure and scaling
- Debugging and replay functionality
- Visualization options

### Environment Lifecycle

The following diagram illustrates the lifecycle of the `StarCraft2Env`:

```mermaid
sequenceDiagram
    participant Client as "RL Agent/Algorithm"
    participant Env as "StarCraft2Env"
    participant SC2 as "StarCraft II Game"
    
    Client->>Env: __init__(map_name, ...)
    
    Client->>Env: reset()
    Env->>SC2: _launch() or _restart()
    Env->>SC2: init_units()
    SC2-->>Env: Initial game state
    Env-->>Client: observations, state
    
    loop Until episode ends
        Client->>Env: step(actions)
        Env->>Env: get_agent_action(a_id, action)
        Env->>SC2: Execute actions via controller
        SC2-->>Env: New game state
        Env->>Env: update_units()
        Env->>Env: reward_battle()
        Env-->>Client: reward, terminated, info
    end
    
    Client->>Env: close()
    Env->>SC2: Close StarCraft II process
```

Sources: [smac/env/starcraft2/starcraft2.py:396-434](), [smac/env/starcraft2/starcraft2.py:452-546]()

Key lifecycle methods:
- `__init__`: Sets up configuration parameters
- `_launch`: Starts the StarCraft II process and establishes connection
- `reset`: Initializes or restarts the environment for a new episode
- `step`: Executes agent actions and advances the environment
- `close`: Cleans up resources and closes the SC2 process

### Observations and Actions

The environment provides rich observations and a discrete action space for each agent:

#### Observation Space

```mermaid
flowchart TD
    subgraph "Agent Observation"
        ObsComp["get_obs_agent(agent_id)"]
        
        subgraph "Movement Features"
            MoveF["- Available movement actions
            - Pathing grid (optional)
            - Terrain height (optional)"]
        end
        
        subgraph "Unit Features"
            AllyF["Ally Features:
            - Health
            - Shield (if Protoss)
            - Position (relative)
            - Unit type bits"]
            
            EnemyF["Enemy Features:
            - Health
            - Shield (if Protoss)
            - Position (relative)
            - Unit type bits"]
            
            OwnF["Own Features:
            - Health
            - Shield (if Protoss)
            - Unit type bits"]
        end
        
        ObsComp --> MoveF
        ObsComp --> AllyF
        ObsComp --> EnemyF
        ObsComp --> OwnF
    end
```

Sources: [smac/env/starcraft2/starcraft2.py:946-1007]()

#### Action Space

```mermaid
flowchart LR
    subgraph "Agent Actions"
        NoOp["0: no-op (dead units)"]
        Stop["1: stop"]
        Move["2-5: move (N,S,E,W)"]
        Attack["6+: attack/heal target"]
    end
    
    subgraph "Action Processing"
        GetAction["get_agent_action(a_id, action)"]
        SC2Command["StarCraft II Command"]
    end
    
    NoOp --> GetAction
    Stop --> GetAction
    Move --> GetAction
    Attack --> GetAction
    
    GetAction --> SC2Command
```

Sources: [smac/env/starcraft2/starcraft2.py:548-655]()

The action space consists of:
- No-op (only valid for dead units)
- Stop
- Move in four cardinal directions
- Attack/heal specific enemy/ally units

### Reward System

The `StarCraft2Env` provides a flexible reward system that can be configured through various parameters:

```mermaid
flowchart TD
    subgraph "Reward Calculation"
        RewardBattle["reward_battle()"]
        
        SparseReward["Sparse Reward:
        +1 for win
        -1 for loss"]
        
        DenseReward["Dense Reward:
        + Enemy damage dealt
        + reward_death_value per enemy killed
        + reward_win for victory
        - Ally damage received (optional)
        - reward_death_value per ally death (optional)
        - reward_defeat for defeat"]
        
        Scaling["Reward Scaling:
        reward / (max_reward / scale_rate)"]
        
        RewardBattle --> SparseReward
        RewardBattle --> DenseReward
        DenseReward --> Scaling
    end
```

Sources: [smac/env/starcraft2/starcraft2.py:774-829]()

The reward function can be configured to:
- Provide sparse rewards (only victory/defeat signals)
- Provide dense rewards based on damage dealt/received and units killed
- Include negative rewards for agent damage/deaths
- Scale rewards to a specific range

## StarCraft II Integration

The `StarCraft2Env` uses the PySC2 API to communicate with the StarCraft II game. This integration is handled through several key components:

```mermaid
flowchart TD
    subgraph "StarCraft II Integration"
        RunConfig["_run_config"]
        SC2Process["_sc2_proc"]
        Controller["_controller"]
        Observer["_obs"]
        
        LaunchFunc["_launch()"]
        ResetFunc["reset()"]
        StepFunc["step(actions)"]
        
        LaunchFunc --> RunConfig
        RunConfig --> SC2Process
        SC2Process --> Controller
        Controller --> Observer
        
        ResetFunc --> Controller
        StepFunc --> Controller
    end
```

Sources: [smac/env/starcraft2/starcraft2.py:316-393]()

The integration involves:
1. Starting the StarCraft II process
2. Creating a game with the specified map and configuration
3. Joining the game as a participant
4. Interacting with the game through observation and action requests
5. Translating between SMAC actions and StarCraft II commands

## Summary

The Core Environment in SMAC provides a comprehensive framework for creating and interacting with multi-agent reinforcement learning scenarios in StarCraft II. The `MultiAgentEnv` interface defines the API contract, while the `StarCraft2Env` implementation handles the actual interaction with the StarCraft II game and implements the reinforcement learning environment logic.

| Component | Purpose |
|-----------|---------|
| `MultiAgentEnv` | Abstract interface defining the API contract for multi-agent environments |
| `StarCraft2Env` | Concrete implementation for StarCraft II scenarios |
| Environment Lifecycle | Initialization, reset, step, and close operations |
| Observation Space | Rich agent-centric observations including unit, ally, and enemy features |
| Action Space | Discrete actions for movement, attack, and special abilities |
| Reward System | Configurable reward function based on battle outcomes and unit health |
| StarCraft II Integration | Communication with the StarCraft II game through the PySC2 API |

Sources: [smac/env/__init__.py:1-8](), [smac/env/multiagentenv.py:6-68](), [smac/env/starcraft2/starcraft2.py:61-1007]()

---

# Page: StarCraft2Env

# StarCraft2Env

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/smac.md](docs/smac.md)
- [smac/env/starcraft2/starcraft2.py](smac/env/starcraft2/starcraft2.py)

</details>



## Purpose and Overview

The `StarCraft2Env` class is the core environment implementation of SMAC (StarCraft Multi-Agent Challenge). It provides the interface between reinforcement learning agents and the StarCraft II game, specifically for multi-agent micromanagement scenarios. This class handles all aspects of environment management including state observation, action execution, reward calculation, and communication with the StarCraft II engine.

For information about observation and action spaces specifically, see [Observation and Action Space](#3.2). For details on the reward function implementation, see [Reward Function](#3.3).

Sources: [smac/env/starcraft2/starcraft2.py:61-62]()

## Class Structure

`StarCraft2Env` inherits from the abstract `MultiAgentEnv` class and implements all the necessary methods for a multi-agent reinforcement learning environment.

```mermaid
classDiagram
    class MultiAgentEnv {
        <<abstract>>
        +step(actions)
        +reset()
        +get_obs()
        +get_state()
        +get_avail_actions()
        +close()
    }
    
    class StarCraft2Env {
        -env: SC2Process
        -agents: dict
        -enemies: dict
        -map_name: str
        -n_agents: int
        -n_enemies: int
        -episode_limit: int
        +reset()
        +step(actions)
        +get_obs()
        +get_state()
        +get_avail_actions()
        +close()
        +init_units()
        +update_units()
        +reward_battle()
        +save_replay()
    }
    
    MultiAgentEnv <|-- StarCraft2Env
```

Sources: [smac/env/starcraft2/starcraft2.py:5](), [smac/env/starcraft2/starcraft2.py:61-62]()

## Initialization and Configuration

The `StarCraft2Env` constructor accepts a wide range of parameters that configure the environment behavior, observation space, and reward function.

### Key Constructor Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `map_name` | "8m" | The name of the SC2 map to play |
| `step_mul` | 8 | How many game steps per agent step |
| `move_amount` | 2 | How far away units are ordered to move per step |
| `difficulty` | "7" | The difficulty of built-in computer AI bot |
| `obs_all_health` | True | Include health of all units in observations |
| `obs_own_health` | True | Include agent's own health in observations |
| `obs_pathing_grid` | False | Include pathing values in observations |
| `obs_terrain_height` | False | Include terrain height in observations |
| `reward_sparse` | False | Use sparse rewards (+1 win, -1 loss) |
| `reward_only_positive` | True | Make rewards always positive |
| `reward_death_value` | 10 | Reward received for killing an enemy unit |
| `reward_win` | 200 | Reward for winning an episode |
| `reward_scale` | True | Whether to scale the reward |

Sources: [smac/env/starcraft2/starcraft2.py:66-98](), [smac/env/starcraft2/starcraft2.py:100-195]()

### Map Configuration

When initialized, the environment loads map parameters from the map registry, setting up:
- Number of agents (`n_agents`)
- Number of enemies (`n_enemies`)
- Episode time limit (`episode_limit`)
- Unit types and races

```mermaid
flowchart TD
    subgraph "Map Configuration Flow"
        A["Constructor(map_name='8m')"] --> B["get_map_params(map_name)"]
        B --> C["Set n_agents, n_enemies, episode_limit"]
        C --> D["Configure unit types and races"]
        D --> E["Initialize map-specific attributes"]
    end
```

Sources: [smac/env/starcraft2/starcraft2.py:196-202](), [smac/env/starcraft2/starcraft2.py:1634-1662]()

## Environment Lifecycle

The `StarCraft2Env` follows a standard reinforcement learning environment lifecycle with specialized methods for handling the StarCraft II game.

### Initialization and Reset

1. On first reset, the environment launches the StarCraft II process
2. Initializes units on the map
3. Captures terrain information (pathing grid, terrain height)
4. Returns initial observations and state

```mermaid
sequenceDiagram
    participant Agent
    participant StarCraft2Env
    participant SC2 as "StarCraft II Game"
    
    Agent->>StarCraft2Env: reset()
    
    alt First Episode
        StarCraft2Env->>StarCraft2Env: _launch()
        StarCraft2Env->>SC2: start SC2 process
        StarCraft2Env->>SC2: create_game
        StarCraft2Env->>SC2: join_game
        SC2-->>StarCraft2Env: game_info
    else Subsequent Episodes
        StarCraft2Env->>StarCraft2Env: _restart()
        StarCraft2Env->>SC2: kill all units
    end
    
    StarCraft2Env->>SC2: observe()
    SC2-->>StarCraft2Env: observation
    StarCraft2Env->>StarCraft2Env: init_units()
    StarCraft2Env-->>Agent: observations, state
```

Sources: [smac/env/starcraft2/starcraft2.py:396-433](), [smac/env/starcraft2/starcraft2.py:316-394](), [smac/env/starcraft2/starcraft2.py:1510-1572]()

### Step Execution

The `step` method executes agent actions in the StarCraft II environment:

1. Translates agent action IDs to StarCraft II-compatible actions
2. Sends action commands to the game
3. Makes the environment step forward
4. Updates unit states and calculates rewards
5. Returns rewards, termination status, and additional info

Sources: [smac/env/starcraft2/starcraft2.py:452-546](), [smac/env/starcraft2/starcraft2.py:548-655]()

### Closing the Environment

The `close` method ensures proper cleanup of resources:

1. Closes the renderer if active
2. Terminates the StarCraft II process

An `atexit` handler ensures the environment is closed properly even if the program terminates unexpectedly.

Sources: [smac/env/starcraft2/starcraft2.py:1478-1485](), [smac/env/starcraft2/starcraft2.py:313-314]()

## Observation and State Space

### Agent Observations

Each agent receives local observations from its field of view, centered on the unit with a sight range of 9. The observation vector contains:

- Movement features (available directions, pathing grid, terrain height)
- Enemy unit features (distance, relative position, health, shield, unit type)
- Ally unit features (distance, relative position, health, shield, unit type)
- Own features (health, shield, unit type)
- Last actions of visible allies (if `obs_last_action=True`)
- Current timestep (if `obs_timestep_number=True`)

```mermaid
flowchart TD
    subgraph "Agent Observation Structure"
        Move["Movement Features\n- Available directions\n- Pathing grid (optional)\n- Terrain height (optional)"]
        
        Enemy["Enemy Features (per visible enemy)\n- Available to attack\n- Distance\n- Relative X,Y\n- Health (optional)\n- Shield (optional)\n- Unit type (optional)"]
        
        Ally["Ally Features (per visible ally)\n- Visibility\n- Distance\n- Relative X,Y\n- Health (optional)\n- Shield (optional)\n- Unit type (optional)\n- Last action (optional)"]
        
        Own["Own Features\n- Health (optional)\n- Shield (optional)\n- Unit type (optional)"]
        
        Time["Timestep\n- Current episode step / episode limit"]
        
        ObsVector["Final Observation Vector\n(Flattened and Concatenated)"]
        
        Move --> ObsVector
        Enemy --> ObsVector
        Ally --> ObsVector
        Own --> ObsVector
        Time -->|If obs_timestep_number=True| ObsVector
    end
```

Sources: [smac/env/starcraft2/starcraft2.py:946-1125](), [smac/env/starcraft2/starcraft2.py:1127-1133]()

### Global State

The global state, available only during centralized training, provides a comprehensive view of all units:

- Health, position, shield, and unit type of all allies and enemies
- Energy of Medivacs / cooldowns of other units
- Last actions (if `state_last_action=True`)
- Current timestep (if `state_timestep_number=True`)

Sources: [smac/env/starcraft2/starcraft2.py:1135-1164](), [smac/env/starcraft2/starcraft2.py:1172-1257]()

## Action Space

The discrete action space for each agent includes:

- No-op (only valid for dead agents)
- Stop
- Move (in four directions: north, south, east, west)
- Attack enemy units (one action per enemy unit)
- Heal allied units (only for Medivac units)

Action availability is dynamically determined for each agent based on:
- Unit health (dead units can only no-op)
- Terrain constraints for movement
- Visibility and range constraints for attacks

```mermaid
flowchart TD
    subgraph "Action Space Structure"
        A["Agent Action Space"]
        
        B1["No-op\n(dead units only)"]
        B2["Stop"]
        B3["Movement"]
        B4["Attack/Heal"]
        
        C1["Move North"]
        C2["Move South"]
        C3["Move East"]
        C4["Move West"]
        
        D1["Attack Enemy 0"]
        D2["Attack Enemy 1"]
        D3["..."]
        D4["Attack Enemy n-1"]
        
        A --> B1
        A --> B2
        A --> B3
        A --> B4
        
        B3 --> C1
        B3 --> C2
        B3 --> C3
        B3 --> C4
        
        B4 --> D1
        B4 --> D2
        B4 --> D3
        B4 --> D4
    end
```

Sources: [smac/env/starcraft2/starcraft2.py:46-51](), [smac/env/starcraft2/starcraft2.py:243-245](), [smac/env/starcraft2/starcraft2.py:1424-1469]()

## Reward System

The `StarCraft2Env` implements a configurable reward system through the `reward_battle()` method.

### Sparse Rewards
When `reward_sparse=True`, the environment provides:
- +1 for winning an episode
- -1 for losing an episode

### Shaped Rewards
The default shaped reward (`reward_sparse=False`) considers:

1. Damage dealt to enemies
2. Damage received by allies (negative reward)
3. Enemy units killed (positive reward based on `reward_death_value`)
4. Allied units killed (negative reward based on `reward_death_value`)
5. Game outcome (win/loss rewards based on `reward_win` and `reward_defeat`)

These rewards can be further configured with parameters like:
- `reward_only_positive`: Make rewards always positive
- `reward_negative_scale`: Scale factor for negative rewards
- `reward_scale`: Whether to scale the reward by maximum possible reward

Sources: [smac/env/starcraft2/starcraft2.py:774-829](), [smac/env/starcraft2/starcraft2.py:222-229]()

## Key Methods

### Unit Management

- `init_units()`: Initializes ally and enemy units at the start of an episode
- `update_units()`: Updates unit states after each step, tracking deaths and health changes
- `get_unit_by_id()`: Retrieves a unit by its ID

Sources: [smac/env/starcraft2/starcraft2.py:1510-1572](), [smac/env/starcraft2/starcraft2.py:1582-1632](), [smac/env/starcraft2/starcraft2.py:1688-1690]()

### Movement and Pathing

- `can_move()`: Determines if a unit can move in a given direction
- `get_surrounding_points()`: Gets surrounding points of a unit
- `get_surrounding_pathing()`: Gets pathing values around a unit
- `get_surrounding_height()`: Gets terrain height values around a unit

Sources: [smac/env/starcraft2/starcraft2.py:883-899](), [smac/env/starcraft2/starcraft2.py:901-922](), [smac/env/starcraft2/starcraft2.py:928-935](), [smac/env/starcraft2/starcraft2.py:937-944]()

### Observations and State

- `get_obs_agent()`: Gets observation for a specific agent
- `get_obs()`: Gets observations for all agents
- `get_state()`: Gets the global state
- `get_state_dict()`: Gets the global state as a dictionary with detailed information

Sources: [smac/env/starcraft2/starcraft2.py:946-1125](), [smac/env/starcraft2/starcraft2.py:1127-1133](), [smac/env/starcraft2/starcraft2.py:1135-1164](), [smac/env/starcraft2/starcraft2.py:1172-1257]()

### Action Handling

- `get_avail_agent_actions()`: Gets available actions for a specific agent
- `get_avail_actions()`: Gets available actions for all agents
- `get_agent_action()`: Constructs a StarCraft II action from an agent's action ID

Sources: [smac/env/starcraft2/starcraft2.py:1424-1469](), [smac/env/starcraft2/starcraft2.py:1470-1476](), [smac/env/starcraft2/starcraft2.py:548-655]()

### Utility Methods

- `get_total_actions()`: Returns total number of possible actions
- `distance()`: Calculates distance between two points
- `save_replay()`: Saves a replay of the current episode
- `get_stats()`: Returns statistics about battles won, draws, etc.

Sources: [smac/env/starcraft2/starcraft2.py:831-833](), [smac/env/starcraft2/starcraft2.py:835-838](), [smac/env/starcraft2/starcraft2.py:863-872](), [smac/env/starcraft2/starcraft2.py:1692-1702]()

## StarCraft II Integration

The `StarCraft2Env` interfaces with StarCraft II through the SC2LE (StarCraft II Learning Environment) API:

```mermaid
flowchart TD
    subgraph "StarCraft2Env to StarCraft II Communication"
        A["StarCraft2Env"] --> B["run_configs.get()\n(SC2 Run Configuration)"]
        B --> C["_sc2_proc.controller\n(Game Controller)"]
        
        C --> D1["create_game()"]
        C --> D2["join_game()"]
        C --> D3["step()"]
        C --> D4["observe()"]
        C --> D5["actions()"]
        C --> D6["debug()"]
        C --> D7["save_replay()"]
        
        D1 --> E["StarCraft II Game"]
        D2 --> E
        D3 --> E
        D4 --> E
        D5 --> E
        D6 --> E
        D7 --> E
    end
```

Key integration points:
- Uses `run_configs` to start the StarCraft II process
- Communicates with the game via protobuf messages
- Sends raw commands to control individual units
- Uses debug commands for quick episode resets
- Extracts game information including unit stats, terrain, etc.

Sources: [smac/env/starcraft2/starcraft2.py:316-394](), [smac/env/starcraft2/starcraft2.py:1500-1508]()

## Example Usage Pattern

The `StarCraft2Env` follows a standard reinforcement learning environment interface pattern:

```python
# Initialize environment
env = StarCraft2Env(map_name="8m", reward_sparse=False)

for episode in range(num_episodes):
    # Reset environment at start of episode
    obs, state = env.reset()
    
    terminated = False
    episode_reward = 0
    
    while not terminated:
        # Determine actions for each agent
        actions = []
        for agent_id in range(env.n_agents):
            avail_actions = env.get_avail_agent_actions(agent_id)
            # Select action (e.g., using a policy network)
            action = select_action(obs[agent_id], avail_actions)
            actions.append(action)
        
        # Take a step in the environment
        reward, terminated, info = env.step(actions)
        
        # Get new observations
        new_obs, new_state = env.get_obs(), env.get_state()
        
        # Update observations
        obs, state = new_obs, new_state
        episode_reward += reward
    
    print(f"Episode {episode} finished with reward {episode_reward}")

# Close environment when done
env.close()
```

Sources: [smac/env/starcraft2/starcraft2.py:396-433](), [smac/env/starcraft2/starcraft2.py:452-546]()

## Statistics and Debugging

The `StarCraft2Env` maintains statistics about battles and provides a method to get these stats:

```python
stats = env.get_stats()
# Returns dictionary with battles won, games played, win rate, timeouts, etc.
```

For debugging purposes, the environment can be initialized with `debug=True`, which will log detailed information about observations, actions, and rewards.

Sources: [smac/env/starcraft2/starcraft2.py:1692-1702](), [smac/env/starcraft2/starcraft2.py:237]()

---

# Page: Observation and Action Space

# Observation and Action Space

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/smac.md](docs/smac.md)
- [smac/env/starcraft2/starcraft2.py](smac/env/starcraft2/starcraft2.py)

</details>



This page documents the observation and action space in the SMAC (StarCraft Multi-Agent Challenge) environment. It details how agents perceive the environment and what actions they can take. For information about the reward function, see [Reward Function](#3.3).

## Overview

In SMAC, each agent controls a single StarCraft II unit. Agents receive local observations based on their field of view and can execute a discrete set of actions. The environment is partially observable, meaning agents can only see units and terrain within their sight range.

```mermaid
flowchart TD
    subgraph "Agent Interaction with Environment"
        Agent["Agent"]
        Observation["Observation"]
        Action["Action"]
        Environment["StarCraft2Env"]
        
        Environment -->|"get_obs_agent()"| Observation
        Observation --> Agent
        Agent -->|"select action"| Action
        Action -->|"get_agent_action()"| Environment
    end
```

Sources: [smac/env/starcraft2/starcraft2.py:946-1125](), [smac/env/starcraft2/starcraft2.py:548-655]()

## Action Space

Agents in SMAC can perform a discrete set of actions. The action space is defined by the `n_actions` variable which depends on the number of enemies in the scenario.

### Available Actions

The action space consists of:

| Action ID | Action Name | Description |
|-----------|-------------|-------------|
| 0 | no-op | Do nothing (only valid for dead agents) |
| 1 | stop | Stop current action |
| 2 | move north | Move in the north direction |
| 3 | move south | Move in the south direction |
| 4 | move east | Move in the east direction |
| 5 | move west | Move in the west direction |
| 6+ | attack[enemy_id] | Attack enemy with ID = (action - n_actions_no_attack) |

For Medivac units in the MMM scenario, the attack actions are replaced with heal actions targeting allied units.

Sources: [smac/env/starcraft2/starcraft2.py:243-245](), [smac/env/starcraft2/starcraft2.py:548-655]()

### Action Encoding and Implementation

The total number of actions an agent can take is calculated as:

```
n_actions = n_actions_no_attack + n_enemies
```

Where:
- `n_actions_no_attack` = 6 (no-op, stop, and 4 move directions)
- `n_enemies` = number of enemy units in the scenario

```mermaid
flowchart TD
    subgraph "Action Processing Pipeline"
        A1["Agent selects action"]
        A2["Check if action is available"]
        A3["Convert to StarCraft II action"]
        A4["Execute in environment"]
        
        A1 --> A2
        A2 --> A3
        A3 --> A4
        
        subgraph "Available Actions Check"
            B1["get_avail_agent_actions()"]
            B2["Check if agent is alive"]
            B3["Check move directions"]
            B4["Check attack targets in range"]
            
            B1 --> B2
            B2 --> B3
            B3 --> B4
        end
        
        subgraph "Action Conversion"
            C1["get_agent_action()"]
            C2["Handle no-op/stop"]
            C3["Handle movement"]
            C4["Handle attack/heal"]
            
            C1 --> C2
            C2 --> C3
            C3 --> C4
        end
        
        A2 -.-> B1
        A3 -.-> C1
    end
```

Sources: [smac/env/starcraft2/starcraft2.py:548-655](), [smac/env/starcraft2/starcraft2.py:1424-1468]()

### Action Restrictions

Several restrictions apply to the actions agents can take:

1. Dead agents can only take the `no-op` action
2. Agents can only attack enemies within their shooting range (set to 6)
3. Movement is only allowed to valid adjacent positions (checked via the pathing grid)
4. In the MMM scenario, Medivac units can only heal allied units

The availability of actions for each agent is determined by the `get_avail_agent_actions` method, which returns a binary mask indicating which actions are available.

Sources: [smac/env/starcraft2/starcraft2.py:1424-1468](), [smac/env/starcraft2/starcraft2.py:883-899]()

## Observation Space

Agents receive observations based on their local view of the environment. The observation vector contains information about nearby units and terrain features within the agent's sight range.

### Observation Components

The observation vector for each agent consists of four main components:

```mermaid
flowchart TD
    subgraph "Agent Observation Structure"
        ObsVector["Complete Observation Vector"]
        
        MoveFeat["Movement Features"]
        EnemyFeat["Enemy Features"]
        AllyFeat["Ally Features"]
        OwnFeat["Own Features"]
        
        ObsVector --> MoveFeat
        ObsVector --> EnemyFeat
        ObsVector --> AllyFeat
        ObsVector --> OwnFeat
        
        subgraph "Movement Features"
            MF1["Available move actions"]
            MF2["Pathing grid (optional)"]
            MF3["Terrain height (optional)"]
            
            MoveFeat --> MF1
            MoveFeat --> MF2
            MoveFeat --> MF3
        end
        
        subgraph "Enemy Features"
            EF1["Available to attack"]
            EF2["Distance"]
            EF3["Relative position (x,y)"]
            EF4["Health (optional)"]
            EF5["Shield (optional)"]
            EF6["Unit type (optional)"]
            
            EnemyFeat --> EF1
            EnemyFeat --> EF2
            EnemyFeat --> EF3
            EnemyFeat --> EF4
            EnemyFeat --> EF5
            EnemyFeat --> EF6
        end
        
        subgraph "Ally Features"
            AF1["Visibility"]
            AF2["Distance"]
            AF3["Relative position (x,y)"]
            AF4["Health (optional)"]
            AF5["Shield (optional)"]
            AF6["Unit type (optional)"]
            AF7["Last action (optional)"]
            
            AllyFeat --> AF1
            AllyFeat --> AF2
            AllyFeat --> AF3
            AllyFeat --> AF4
            AllyFeat --> AF5
            AllyFeat --> AF6
            AllyFeat --> AF7
        end
        
        subgraph "Own Features"
            OF1["Health (optional)"]
            OF2["Shield (optional)"]
            OF3["Unit type (optional)"]
            
            OwnFeat --> OF1
            OwnFeat --> OF2
            OwnFeat --> OF3
        end
    end
```

Sources: [smac/env/starcraft2/starcraft2.py:946-1125](), [smac/docs/smac.md:98-107]()

### Movement Features

Movement features inform the agent about where it can move and the terrain around it. These include:

1. **Available move actions**: A binary vector indicating which move actions can be taken
2. **Pathing grid** (optional): Values indicating walkability of surrounding points
3. **Terrain height** (optional): Height values of the surrounding terrain

Sources: [smac/env/starcraft2/starcraft2.py:992-1005](), [smac/env/starcraft2/starcraft2.py:1297-1307]()

### Enemy Features

For each enemy unit within the agent's sight range, the following features are included:

1. **Available to attack**: Whether the enemy is within attack range
2. **Distance**: Normalized distance to the enemy
3. **Relative position**: Normalized relative x and y coordinates
4. **Health** (optional): Normalized health points
5. **Shield** (optional): Normalized shield points (for Protoss units)
6. **Unit type** (optional): One-hot encoding of unit type

Sources: [smac/env/starcraft2/starcraft2.py:1007-1043](), [smac/env/starcraft2/starcraft2.py:1260-1269]()

### Ally Features

For each allied unit (excluding the agent itself) within the sight range:

1. **Visibility**: Whether the ally is visible
2. **Distance**: Normalized distance to the ally
3. **Relative position**: Normalized relative x and y coordinates
4. **Health** (optional): Normalized health points
5. **Shield** (optional): Normalized shield points (for Protoss units)
6. **Unit type** (optional): One-hot encoding of unit type
7. **Last action** (optional): The last action taken by the ally

Sources: [smac/env/starcraft2/starcraft2.py:1045-1083](), [smac/env/starcraft2/starcraft2.py:1271-1283]()

### Own Features

Information about the agent's own unit:

1. **Health** (optional): Normalized health points
2. **Shield** (optional): Normalized shield points (for Protoss units)
3. **Unit type** (optional): One-hot encoding of unit type

Sources: [smac/env/starcraft2/starcraft2.py:1085-1097](), [smac/env/starcraft2/starcraft2.py:1285-1295]()

### Global State

During centralized training, agents can access a global state that contains information about all units on the map. This is implemented in the `get_state` and `get_state_dict` methods and includes:

1. **Ally state**: Features of all allied units
   - Health, energy/cooldown, relative position, shield, unit type
2. **Enemy state**: Features of all enemy units
   - Health, relative position, shield, unit type
3. **Last action** (optional): Last actions of all agents
4. **Timestep** (optional): Current timestep normalized by episode limit

Note: The global state should not be used during decentralized execution.

Sources: [smac/env/starcraft2/starcraft2.py:1135-1164](), [smac/env/starcraft2/starcraft2.py:1172-1257]()

## Configurable Observation Parameters

The observation content can be customized through several parameters in the `StarCraft2Env` constructor:

| Parameter | Description |
|-----------|-------------|
| `obs_all_health` | Include health of all units in observations |
| `obs_own_health` | Include agent's own health in observations |
| `obs_last_action` | Include last actions of visible allies |
| `obs_pathing_grid` | Include pathing values around the agent |
| `obs_terrain_height` | Include terrain height values around the agent |
| `obs_instead_of_state` | Use concatenated observations as global state |
| `obs_timestep_number` | Include current timestep in observations |
| `state_last_action` | Include last actions in global state |
| `state_timestep_number` | Include current timestep in global state |

Sources: [smac/env/starcraft2/starcraft2.py:66-99](), [smac/env/starcraft2/starcraft2.py:207-215]()

## Observation and Action Space Sizes

The size of the observation space varies depending on the scenario and configuration options. The methods to determine these sizes are:

| Method | Description |
|--------|-------------|
| `get_obs_size()` | Total size of the observation vector |
| `get_state_size()` | Size of the global state vector |
| `get_total_actions()` | Number of possible actions |
| `get_avail_agent_actions()` | Available actions for a specific agent |

The observation vector is constructed by concatenating the movement features, enemy features, ally features, and own features using numpy's `concatenate` function.

Sources: [smac/env/starcraft2/starcraft2.py:1309-1320](), [smac/env/starcraft2/starcraft2.py:1322-1340](), [smac/env/starcraft2/starcraft2.py:831-833](), [smac/env/starcraft2/starcraft2.py:1470-1476]()

## Practical Usage Example

When implementing agents for SMAC, you typically follow this workflow:

1. Receive observations using `env.get_obs()`
2. Get available actions mask using `env.get_avail_actions()`
3. Select actions based on observations and availability
4. Send actions to the environment using `env.step(actions)`

```python
# Example workflow pseudocode
observations = env.get_obs()  # Get observations for all agents
avail_actions = env.get_avail_actions()  # Get available actions

# Select actions (e.g., using a policy network)
actions = []
for agent_id in range(n_agents):
    agent_obs = observations[agent_id]
    agent_avail_actions = avail_actions[agent_id]
    
    # Use policy to select action based on observation
    action = policy.select_action(agent_obs, agent_avail_actions)
    actions.append(action)

# Execute actions in environment
reward, terminated, info = env.step(actions)
```

## Conclusion

The observation and action space in SMAC is designed to enable decentralized multi-agent control. Each agent receives local observations and can take actions independently, which is crucial for testing multi-agent reinforcement learning algorithms. The flexibility in configuration allows for different levels of observability and action restrictions.

Understanding the structure of observations and actions is essential for implementing effective policies that can learn complex coordination behaviors in the StarCraft II micromanagement scenarios.

---

# Page: Reward Function

# Reward Function

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/smac.md](docs/smac.md)
- [smac/env/starcraft2/starcraft2.py](smac/env/starcraft2/starcraft2.py)

</details>



The reward function in SMAC (StarCraft Multi-Agent Challenge) defines how agents receive numerical feedback for their actions during training. This page explains the reward mechanism, how it's calculated, and how it can be configured for different learning scenarios. For information about the observation space that agents use to make decisions, see [Observation and Action Space](#3.2).

## Overview

The reward function in SMAC is designed to encourage agents to develop effective cooperative micromanagement strategies. Rewards are calculated based on battle outcomes, damage dealt to enemies, damage received, and units killed or lost. The environment supports both sparse and shaped reward signals depending on training requirements.

```mermaid
flowchart TD
    subgraph "Reward System Overview"
        RS["Reward Sources"] --> RE["Battle Results"]
        RS --> DC["Damage Calculation"]
        RS --> UK["Units Killed"]
        
        DC --> DDE["Damage Dealt to Enemies"]
        DC --> DR["Damage Received"]
        
        UK --> EK["Enemy Units Killed"]
        UK --> AK["Allied Units Killed"]
        
        DDE --> TotalReward
        DR --> TotalReward
        EK --> TotalReward
        AK --> TotalReward
        RE --> TotalReward
        
        TotalReward --> RS1["Reward Scaling"]
        RS1 --> FinalReward["Final Reward"]
    end
```

Sources: [smac/env/starcraft2/starcraft2.py:774-828](), [smac/env/starcraft2/starcraft2.py:492-544]()

## Reward Types

SMAC provides two primary types of reward functions:

### Sparse Rewards

When `reward_sparse` is set to `True`, agents receive:
- +1 when they win a battle
- -1 when they lose a battle
- 0 at all other timesteps

Sparse rewards directly align with the ultimate goal of winning battles but can make learning more challenging due to the delayed and infrequent feedback.

### Shaped Rewards (Default)

By default, SMAC uses a shaped reward function that provides more frequent feedback to accelerate learning. This reward consists of:

1. **Damage-based rewards**: Calculated based on hit points (HP) and shields damaged/lost
2. **Unit death rewards**: Fixed values for enemy units killed
3. **Battle outcome rewards**: Bonuses for winning/losing the entire episode

The shaped reward can be configured to be strictly positive or to include negative components for damage taken and units lost.

Sources: [smac/env/starcraft2/starcraft2.py:774-828](), [docs/smac.md:119-124]()

## Reward Calculation

The primary reward calculation happens in the `reward_battle` method of the `StarCraft2Env` class:

```mermaid
flowchart TB
    Start("Start reward_battle()")
    SCheck["Check if reward_sparse"]
    CalcReward["Calculate shaped reward"]
    Return0["Return 0"]
    ReturnReward["Return reward"]
    
    subgraph "Shaped Reward Calculation"
        Init["Initialize reward, delta values"]
        PrevHealth["Get previous health/shield values"]
        CurHealth["Get current health/shield values"]
        
        subgraph "For each ally unit"
            AllyCheck["Check if still alive"]
            AllyDeath["Track death + apply penalty"]
            AllyDamage["Calculate damage received"]
        end
        
        subgraph "For each enemy unit"
            EnemyCheck["Check if still alive"]
            EnemyDeath["Track death + apply reward"]
            EnemyDamage["Calculate damage dealt"]
        end
        
        FinalCalc["Combine rewards based on\nreward_only_positive setting"]
    end
    
    Start --> SCheck
    SCheck -->|"Yes"| Return0
    SCheck -->|"No"| CalcReward
    CalcReward --> Init
    Init --> PrevHealth
    PrevHealth --> CurHealth
    CurHealth --> AllyCheck
    AllyCheck -->|"Died"| AllyDeath
    AllyCheck -->|"Alive"| AllyDamage
    AllyDeath --> EnemyCheck
    AllyDamage --> EnemyCheck
    EnemyCheck -->|"Died"| EnemyDeath
    EnemyCheck -->|"Alive"| EnemyDamage
    EnemyDeath --> FinalCalc
    EnemyDamage --> FinalCalc
    FinalCalc --> ReturnReward
```

Sources: [smac/env/starcraft2/starcraft2.py:774-828]()

### Shaped Reward Details

The shaped reward calculation tracks the health and shield points of all units between consecutive timesteps:

1. For **enemy units**:
   - When an enemy unit dies: `reward += reward_death_value`
   - Damage dealt to enemies: `reward += previous_health - current_health`

2. For **allied units** (when `reward_only_positive` is `False`):
   - When an allied unit dies: `reward -= reward_death_value * reward_negative_scale`
   - Damage received: `reward -= (previous_health - current_health) * reward_negative_scale`

3. **Final episode rewards** (in the `step` method):
   - When the battle is won: `reward += reward_win`
   - When the battle is lost: `reward += reward_defeat`

4. **Reward scaling**:
   - If `reward_scale` is `True`: `reward /= max_reward / reward_scale_rate`

Sources: [smac/env/starcraft2/starcraft2.py:774-828](), [smac/env/starcraft2/starcraft2.py:492-544]()

## Reward Configuration Parameters

The SMAC environment allows configuring various aspects of the reward function through the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `reward_sparse` | Boolean | `False` | Whether to use sparse rewards (+1/-1 for win/loss) |
| `reward_only_positive` | Boolean | `True` | Whether rewards should be strictly positive |
| `reward_death_value` | Float | `10` | Reward for killing an enemy unit |
| `reward_win` | Float | `200` | Reward for winning an episode |
| `reward_defeat` | Float | `0` | Reward for losing an episode |
| `reward_negative_scale` | Float | `0.5` | Scaling factor for negative rewards |
| `reward_scale` | Boolean | `True` | Whether to scale the reward |
| `reward_scale_rate` | Float | `20` | Reward scaling rate |

These parameters are passed when initializing the `StarCraft2Env` environment:

Sources: [smac/env/starcraft2/starcraft2.py:66-99](), [smac/env/starcraft2/starcraft2.py:150-174]()

## Default Reward Behavior

By default, SMAC uses the shaped reward function with the following characteristics:

1. Rewards are strictly positive (`reward_only_positive=True`)
2. Killing an enemy unit provides a reward of 10 (`reward_death_value=10`)
3. Winning a battle provides a reward of 200 (`reward_win=200`)
4. The total reward is scaled to moderate its magnitude (`reward_scale=True`)

This default configuration encourages agents to:
- Deal damage to enemy units
- Focus fire to kill enemy units quickly
- Avoid overkill (wasting attacks on already-dying units)
- Work together to win battles

Sources: [smac/env/starcraft2/starcraft2.py:83-91]()

## Reward Tracking Implementation

The environment keeps track of unit health and shield values between timesteps to calculate rewards, using the following key data structures:

```mermaid
classDiagram
    class StarCraft2Env {
        +death_tracker_ally: array
        +death_tracker_enemy: array
        +previous_ally_units: dict
        +previous_enemy_units: dict
        +max_reward: float
        +reward_battle()
        +step(actions)
    }
    
    StarCraft2Env --> "unit_health_tracking"
    StarCraft2Env --> "reward_calculation"
    
    class unit_health_tracking {
        Stores previous unit states
        to calculate health differences
    }
    
    class reward_calculation {
        Uses health differences and
        death counters to compute rewards
    }
```

The environment maintains references to the previous state of all units to compute health and shield differences, and tracks which units have died to avoid counting deaths multiple times.

Sources: [smac/env/starcraft2/starcraft2.py:292-295](), [smac/env/starcraft2/starcraft2.py:589-595]()

## Example: Reward Calculation Process

Here's how the reward is calculated during an episode:

1. At the start of an episode, the environment initializes:
   - `death_tracker_ally` and `death_tracker_enemy` arrays with zeros
   - `previous_ally_units` and `previous_enemy_units` to `None`
   - `win_counted` and `defeat_counted` flags to `False`

2. After each action:
   - The environment stores the current state of units in `previous_ally_units` and `previous_enemy_units`
   - It calculates the differences in health and shields to determine damage dealt and received
   - It updates the death trackers for newly dead units
   - It adds/subtracts reward values based on the configuration

3. When the episode ends:
   - The environment adds the final win/defeat reward if applicable
   - It scales the reward if `reward_scale` is `True`

Sources: [smac/env/starcraft2/starcraft2.py:396-416](), [smac/env/starcraft2/starcraft2.py:492-544](), [smac/env/starcraft2/starcraft2.py:774-828]()

## Best Practices

When working with the SMAC reward function:

1. **For faster learning**: Use the default shaped reward function, as it provides more frequent feedback.

2. **For pure policy evaluation**: Use sparse rewards to measure true performance in terms of win rate.

3. **Avoid over-engineering**: The documentation strongly discourages tuning different reward functions for different scenarios to prevent overfitting and ensure fair comparisons between algorithms.

4. **Consider agent-specific contributions**: The same global reward is given to all agents, which means they need to learn to coordinate through this shared signal.

Sources: [docs/smac.md:119-124]()

---

# Page: Rendering

# Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smac/env/starcraft2/render.py](smac/env/starcraft2/render.py)
- [smac/env/starcraft2/starcraft2.py](smac/env/starcraft2/starcraft2.py)

</details>



This page documents the visualization capabilities of the SMAC (StarCraft Multi-Agent Challenge) environment. The rendering system provides visual feedback of the environment state, enabling researchers and developers to observe agent behaviors and environment dynamics during training and evaluation. For information about saving replay files for later viewing in StarCraft II, see [Saving and Watching Replays](#7).

## Rendering Architecture

The SMAC environment supports rendering through a dedicated renderer implemented using Pygame. The renderer is created on-demand when the `render()` method is called and provides both human-viewable and programmatic rendering modes.

```mermaid
flowchart TD
    subgraph "StarCraft2Env"
        render["render(mode)"]
        close
    end
    
    subgraph "StarCraft2Renderer"
        init["__init__(env, mode)"]
        renderMethod["render(mode)"]
        draw["draw_screen()"]
        baseMap["draw_base_map()"]
        units["draw_units()"]
        overlay["draw_overlay()"]
        close2["close()"]
    end
    
    render --> |"Creates if None"| init
    render --> renderMethod
    renderMethod --> draw
    draw --> baseMap
    draw --> units
    draw --> overlay
    close --> |"If exists"| close2
```

Sources: [smac/env/starcraft2/starcraft2.py:1490-1498](), [smac/env/starcraft2/render.py:42-106]()

The rendering system follows a lazy initialization pattern. The renderer is only created when needed and is properly cleaned up when the environment is closed.

```mermaid
sequenceDiagram
    participant env as "StarCraft2Env"
    participant renderer as "StarCraft2Renderer"
    participant pygame as "Pygame"
    
    Note over env: Environment created with self.renderer = None
    
    env->>env: render(mode="human" or "rgb_array")
    
    alt renderer is None
        env->>renderer: Create StarCraft2Renderer
        renderer->>pygame: Initialize display and surfaces
    end
    
    env->>renderer: render(mode)
    renderer->>renderer: Draw base map, units, and overlay
    renderer->>env: Return observation (if rgb_array)
    
    Note over env: When environment is closed
    env->>renderer: close()
    renderer->>pygame: Quit display and pygame
```

Sources: [smac/env/starcraft2/starcraft2.py:1490-1498](), [smac/env/starcraft2/starcraft2.py:1480-1482](), [smac/env/starcraft2/render.py:110-112]()

## StarCraft2Renderer Class

The `StarCraft2Renderer` class handles all rendering functions, including window creation, drawing game elements, and managing visualization outputs.

### Initialization

The renderer is initialized with an environment instance and a rendering mode:

```python
renderer = StarCraft2Renderer(env, mode)
```

Key initialization steps include:
- Setting up Pygame display
- Creating transformations between world and screen coordinates
- Initializing fonts for text rendering
- Preparing drawing surfaces

The renderer uses the environment's configured window size and scales it appropriately to fit the screen.

Sources: [smac/env/starcraft2/render.py:43-108]()

### Rendering Components

The rendering system is composed of several drawing components:

| Component | Function | Description |
|-----------|----------|-------------|
| `draw_base_map` | Renders terrain | Uses height map data to draw the game terrain with appropriate colors |
| `draw_units` | Renders game units | Draws all units with health bars, shields, and other attributes |
| `draw_overlay` | Renders information | Shows score, step count, FPS, and other metrics |
| `draw_screen` | Main drawing function | Orchestrates all drawing functions to create the complete view |

Sources: [smac/env/starcraft2/render.py:170-347]()

### Rendering Process

When the `render` method is called, the following process occurs:

1. The current observation is obtained from the environment
2. The game time and steps are tracked for performance metrics
3. If in "human" mode, Pygame events are processed
4. The surface is drawn with all game elements
5. The rendered frame is either displayed (in "human" mode) or returned as a numpy array (in "rgb_array" mode)

Sources: [smac/env/starcraft2/render.py:134-168]()

## Rendering Modes

SMAC supports two rendering modes:

| Mode | Description | Return Value |
|------|-------------|-------------|
| "human" | Displays the game in a window | None |
| "rgb_array" | Returns the rendered frame as a numpy array | Numpy array with shape (height, width, 3) |

Example usage:

```python
# Display the game in a window
env.render(mode="human")

# Get the rendered frame as a numpy array
frame = env.render(mode="rgb_array")
```

Sources: [smac/env/starcraft2/starcraft2.py:1490-1498](), [smac/env/starcraft2/render.py:134-168]()

## Renderer Visualization Elements

The renderer visualizes several important game elements:

### Terrain Visualization

The base map is drawn using height data, providing a visual representation of the terrain:

```mermaid
flowchart TD
    heightMap["Environment terrain_height"] --> scaleHeight["Scale heights to 0-255 range"]
    scaleHeight --> orientMap["Rotate/flip map based on scenario"]
    orientMap --> colorMap["Apply terrain color palette"]
    colorMap --> blitToSurface["Blit array to Pygame surface"]
```

Sources: [smac/env/starcraft2/render.py:170-188]()

### Unit Visualization

Units are drawn with several visual indicators:

- Circle with player color (different for allies and enemies)
- Damage indicator (darkened portion of the circle)
- Direction indicator (small arc showing facing direction)
- Shield, energy, and buff indicators (colored arcs around the unit)
- Unit name label

Sources: [smac/env/starcraft2/render.py:190-308]()

### Information Overlay

The renderer displays game information as an overlay:

- Current score
- Current step number
- FPS (frames per second)
- Game time
- APM (actions per minute)

Sources: [smac/env/starcraft2/render.py:310-341]()

## Window and Display Configuration

The window size and display settings can be configured when creating the environment:

```python
env = StarCraft2Env(
    window_size_x=1920,  # Width of the StarCraft II window
    window_size_y=1200   # Height of the StarCraft II window
)
```

The renderer applies an internal scaling factor (default 0.75) to these dimensions to calculate the actual display size.

Sources: [smac/env/starcraft2/starcraft2.py:94-95](), [smac/env/starcraft2/render.py:49](), [smac/env/starcraft2/render.py:70-76]()

## Usage Example

Here's how to use the rendering functionality in SMAC:

```python
from smac.env import StarCraft2Env

# Create environment
env = StarCraft2Env(map_name="8m", window_size_x=1600, window_size_y=900)

# Reset environment
env.reset()

# Run a few steps
for _ in range(10):
    actions = [0] * env.n_agents  # No-op actions
    env.step(actions)
    env.render(mode="human")  # Display in window

# Get frame as numpy array
frame = env.render(mode="rgb_array")
print(f"Frame shape: {frame.shape}")

# Close environment (also closes renderer)
env.close()
```

Sources: [smac/env/starcraft2/starcraft2.py:1490-1498](), [smac/env/starcraft2/starcraft2.py:1480-1482]()

## Implementation Details

### Coordinate Transformations

The renderer handles conversions between different coordinate systems:

- World coordinates (game world)
- Screen coordinates (display pixels)

These transformations enable correct positioning of game elements on the screen:

```mermaid
flowchart LR
    subgraph "Coordinate Systems"
        world["World Coordinates"] --> worldTL["World Top-Left Coordinates"]
        worldTL --> screen["Screen Coordinates"]
    end
    
    subgraph "Transformation Chain"
        worldToWorldTL["_world_to_world_tl"]
        worldTLToScreen["_world_tl_to_screen"]
        screenTransform["screen_transform"]
        
        worldToWorldTL --> screenTransform
        worldTLToScreen --> screenTransform
    end
    
    world --> worldToWorldTL
    worldTL --> worldTLToScreen
    screen --> screenTransform
```

Sources: [smac/env/starcraft2/render.py:86-92]()

### Drawing Optimizations

The renderer implements several optimizations:

- Unit names are cached and length-limited to fit within unit circles
- Performance metrics (FPS, rendering times) are tracked using deques with limited size
- Unit drawing is sorted by z-position, owner, and radius for proper layering

Sources: [smac/env/starcraft2/render.py:114-132](), [smac/env/starcraft2/render.py:54-59]()

## Cleaning Up

When finished with the environment, it's important to close it properly to ensure the renderer is shut down:

```python
env.close()
```

This will call the renderer's `close()` method if the renderer exists, which properly shuts down Pygame.

Sources: [smac/env/starcraft2/starcraft2.py:1480-1482](), [smac/env/starcraft2/render.py:110-112]()

---

# Page: Maps and Scenarios

# Maps and Scenarios

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/smac.md](docs/smac.md)
- [smac/bin/map_list.py](smac/bin/map_list.py)
- [smac/env/starcraft2/maps/SMAC_Maps/1c3s5z.SC2Map](smac/env/starcraft2/maps/SMAC_Maps/1c3s5z.SC2Map)
- [smac/env/starcraft2/maps/smac_maps.py](smac/env/starcraft2/maps/smac_maps.py)

</details>



This page provides an overview of the maps and scenarios available in the StarCraft Multi-Agent Challenge (SMAC) environment. It covers the architecture of the map system, explains the different types of scenarios, and details their parameters and configurations. For information about creating custom maps, see [Creating Custom Maps](#4.2).

## Map System Architecture

The SMAC map system consists of several components that work together to define and configure the different battle scenarios available in the environment.

```mermaid
flowchart TD
    subgraph "Map Registry System"
        MapParamRegistry["map_param_registry"]
        SMACMapClass["SMACMap Class"]
        SC2MapFiles["SC2Map Files (.SC2Map)"]
        
        MapParamRegistry -->|"configures"| SMACMapClass
        SMACMapClass -->|"loads"| SC2MapFiles
    end
    
    subgraph "Map Parameters"
        Params["Parameters:
        - n_agents
        - n_enemies
        - limit
        - races
        - unit_type_bits
        - map_type"]
        
        MapParamRegistry -->|"contains"| Params
    end
    
    subgraph "Environment Integration"
        StarCraft2Env["StarCraft2Env"]
        
        StarCraft2Env -->|"uses"| MapParamRegistry
        StarCraft2Env -->|"loads map by name"| SC2MapFiles
    end
    
    subgraph "Map Utilities"
        MapList["map_list.py"]
        
        MapList -->|"reads"| MapParamRegistry
    end
```

The map system is built around the `SMACMap` class, which extends PySC2's `lib.Map` class. Each map is registered with parameters that define the number of agents, enemies, time limit, and other configuration details.

Sources: [smac/env/starcraft2/maps/smac_maps.py:8-13](), [smac/env/starcraft2/maps/smac_maps.py:16-224]()

## Scenario Types

SMAC consists of various carefully designed StarCraft II micro scenarios that evaluate how well independent agents can learn coordination to solve complex tasks. These scenarios are categorized into three main types:

```mermaid
graph TD
    subgraph "SMAC Scenario Types"
        SymmetricScenarios["Symmetric Scenarios"]
        AsymmetricScenarios["Asymmetric Scenarios"]
        MicroTrickScenarios["Micro-trick Scenarios"]
        
        SymmetricScenarios -->|"includes"| Homogeneous["Homogeneous (e.g., 3m, 8m)"]
        SymmetricScenarios -->|"includes"| Heterogeneous["Heterogeneous (e.g., 2s3z, MMM)"]
        
        AsymmetricScenarios -->|"examples"| Easy["Easy (e.g., 5m_vs_6m)"]
        AsymmetricScenarios -->|"examples"| Hard["Hard (e.g., MMM2)"]
        
        MicroTrickScenarios -->|"includes"| AlternatingFire["Alternating Fire (e.g., 2m_vs_1z)"]
        MicroTrickScenarios -->|"includes"| Kiting["Kiting (e.g., 3s_vs_5z)"]
        MicroTrickScenarios -->|"includes"| Positioning["Positioning (e.g., corridor)"]
        MicroTrickScenarios -->|"includes"| FocusFire["Focus Fire (e.g., 6h_vs_8z)"]
    end
```

### Symmetric Scenarios

Symmetric scenarios feature balanced armies on both sides with equal or similar units:

- **Homogeneous**: Each army consists of only a single unit type (e.g., Marines vs Marines)
- **Heterogeneous**: Each army has multiple unit types (e.g., Stalkers and Zealots vs Stalkers and Zealots)

These scenarios test basic coordination strategies like focus fire.

### Asymmetric Scenarios

Asymmetric scenarios present a more challenging environment where the enemy army outnumbers or has a stronger composition than the allied army:

- The allied agents must employ more sophisticated strategies to overcome the numerical disadvantage
- Examples include "5m_vs_6m" (5 Marines vs 6 Marines) and "MMM2" (varied unit types with enemy advantage)

### Micro-trick Scenarios

Micro-trick scenarios require specific micromanagement techniques to defeat the enemy:

- **Alternating Fire**: Agents must take turns attacking to avoid cooldown periods (e.g., "2m_vs_1z")
- **Kiting**: Agents must maintain distance while attacking (e.g., "3s_vs_5z")
- **Positioning**: Agents must strategically position themselves (e.g., "corridor")
- **Focus Fire**: Agents must coordinate attacks on specific enemies (e.g., "6h_vs_8z")

Sources: [docs/smac.md:42-97]()

## Available Maps

SMAC provides a diverse range of maps with different unit compositions and challenges. The following table lists all available maps along with their key parameters:

| Map Name | Allied Units | Enemy Units | Time Limit | Type |
|:---------|:-------------|:------------|:-----------|:-----|
| 3m | 3 Marines | 3 Marines | 60 | Symmetric Homogeneous |
| 8m | 8 Marines | 8 Marines | 120 | Symmetric Homogeneous |
| 25m | 25 Marines | 25 Marines | 150 | Symmetric Homogeneous |
| 5m_vs_6m | 5 Marines | 6 Marines | 70 | Asymmetric Homogeneous |
| 8m_vs_9m | 8 Marines | 9 Marines | 120 | Asymmetric Homogeneous |
| 10m_vs_11m | 10 Marines | 11 Marines | 150 | Asymmetric Homogeneous |
| 27m_vs_30m | 27 Marines | 30 Marines | 180 | Asymmetric Homogeneous |
| MMM | 1 Medivac, 2 Marauders, 7 Marines | 1 Medivac, 2 Marauders, 7 Marines | 150 | Symmetric Heterogeneous |
| MMM2 | 1 Medivac, 2 Marauders, 7 Marines | 1 Medivac, 3 Marauders, 8 Marines | 180 | Asymmetric Heterogeneous |
| 2s3z | 2 Stalkers, 3 Zealots | 2 Stalkers, 3 Zealots | 120 | Symmetric Heterogeneous |
| 3s5z | 3 Stalkers, 5 Zealots | 3 Stalkers, 5 Zealots | 150 | Symmetric Heterogeneous |
| 3s5z_vs_3s6z | 3 Stalkers, 5 Zealots | 3 Stalkers, 6 Zealots | 170 | Asymmetric Heterogeneous |
| 1c3s5z | 1 Colossus, 3 Stalkers, 5 Zealots | 1 Colossus, 3 Stalkers, 5 Zealots | 180 | Symmetric Heterogeneous |
| 2m_vs_1z | 2 Marines | 1 Zealot | 150 | Micro-trick (Alternating Fire) |
| 2s_vs_1sc | 2 Stalkers | 1 Spine Crawler | 300 | Micro-trick (Alternating Fire) |
| 3s_vs_3z | 3 Stalkers | 3 Zealots | 150 | Micro-trick (Kiting) |
| 3s_vs_4z | 3 Stalkers | 4 Zealots | 200 | Micro-trick (Kiting) |
| 3s_vs_5z | 3 Stalkers | 5 Zealots | 250 | Micro-trick (Kiting) |
| 6h_vs_8z | 6 Hydralisks | 8 Zealots | 150 | Micro-trick (Focus Fire) |
| corridor | 6 Zealots | 24 Zerglings | 400 | Micro-trick (Positioning) |
| so_many_baneling | 7 Zealots | 32 Banelings | 100 | Micro-trick (Positioning) |
| bane_vs_bane | 24 Zerglings & Banelings | 24 Zerglings & Banelings | 200 | Micro-trick (Positioning) |
| 2c_vs_64zg | 2 Colossi | 64 Zerglings | 400 | Micro-trick (Positioning) |

Sources: [smac/env/starcraft2/maps/smac_maps.py:16-224](), [docs/smac.md:70-97]()

## Map Parameters

Each map in SMAC is configured with several parameters that define its characteristics and gameplay. These parameters are stored in the `map_param_registry` dictionary in the SMAC maps module.

```mermaid
classDiagram
    class MapParams {
        +int n_agents
        +int n_enemies
        +int limit
        +string a_race
        +string b_race
        +int unit_type_bits
        +string map_type
    }
    
    class MapRegistry {
        +dict map_params
        +get_smac_map_registry()
    }
    
    class SMACMap {
        +string directory
        +string download
        +int players
        +int step_mul
        +int game_steps_per_episode
    }
    
    MapRegistry --> MapParams: contains
    SMACMap --> MapParams: uses
```

The key parameters include:

- **n_agents**: Number of allied units controlled by learning agents
- **n_enemies**: Number of enemy units controlled by the built-in AI
- **limit**: Time limit for the episode in game steps
- **a_race**: Race of the allied units (T: Terran, P: Protoss, Z: Zerg)
- **b_race**: Race of the enemy units
- **unit_type_bits**: Number of bits used to represent unit type in the observation
- **map_type**: Type of map layout and units (e.g., "marines", "stalkers_and_zealots")

Example map configuration:

```python
"3m": {
    "n_agents": 3,
    "n_enemies": 3,
    "limit": 60,
    "a_race": "T",
    "b_race": "T",
    "unit_type_bits": 0,
    "map_type": "marines",
}
```

Sources: [smac/env/starcraft2/maps/smac_maps.py:16-224]()

## Map Loading and Usage

SMAC maps are loaded and used by the environment through a series of steps that connect the map configuration with the StarCraft II game engine.

```mermaid
sequenceDiagram
    participant Env as StarCraft2Env
    participant Registry as map_param_registry
    participant MapClass as SMACMap
    participant SC2 as StarCraft II Engine
    
    Env->>Env: initialize(map_name)
    Env->>Registry: get map parameters
    Registry-->>Env: return parameters
    Env->>MapClass: load map
    MapClass->>SC2: load .SC2Map file
    SC2-->>MapClass: map loaded
    MapClass-->>Env: map ready
    
    Note over Env,SC2: During each episode
    
    Env->>SC2: reset map
    SC2-->>Env: initial state
    
    loop Until episode ends
        Env->>SC2: execute actions
        SC2-->>Env: new state
        Env->>Env: calculate rewards
    end
    
    Env->>SC2: restart map using debug commands
```

The map loading process makes use of the PySC2 library to interface with StarCraft II. When the environment is initialized with a map name, it retrieves the corresponding parameters from the registry and loads the appropriate .SC2Map file.

In the `StarCraft2Env` class, the map name is used to establish the configuration for the environment, including the number of agents, enemies, and episode time limit.

Sources: [smac/env/starcraft2/maps/smac_maps.py:231-232](), [docs/smac.md:127-138]()

## Map Utilities

SMAC provides utility functions for listing and accessing map information. The `map_list.py` script can be used to display all available maps along with their key parameters:

```python
# Example output from map_list.py
Name            Agents  Enemies Limit  
3m              3       3       60     
8m              8       8       120    
25m             25      25      150    
5m_vs_6m        5       6       70     
...
```

To run this utility:
```
python -m smac.bin.map_list
```

This can be useful for quickly checking which maps are available and understanding their basic parameters.

Sources: [smac/bin/map_list.py:1-28]()

## Map Challenges and Strategies

Each map scenario in SMAC presents unique challenges that require specific strategies to overcome:

1. **Symmetric scenarios** (e.g., 3m, 8m): Focus on basic coordination like focusing fire while avoiding overkill.

2. **Asymmetric scenarios** (e.g., 5m_vs_6m): Require more sophisticated targeting strategies and positioning to overcome the numerical disadvantage.

3. **Micro-trick scenarios**:
   - **Alternating Fire** (e.g., 2m_vs_1z): Agents must coordinate attack timing to maximize damage while managing cooldowns.
   - **Kiting** (e.g., 3s_vs_5z): Stalkers must maintain distance from Zealots while attacking to avoid being overrun.
   - **Positioning** (e.g., corridor): Units must use terrain features strategically, such as walling off choke points.
   - **Focus Fire** (e.g., 6h_vs_8z): Units must coordinate to eliminate enemies efficiently.

These scenarios are designed to test different aspects of multi-agent coordination and learning.

Sources: [docs/smac.md:56-68]()

---

# Page: Available Maps

# Available Maps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smac/bin/map_list.py](smac/bin/map_list.py)
- [smac/env/starcraft2/maps/SMAC_Maps/10m_vs_11m.SC2Map](smac/env/starcraft2/maps/SMAC_Maps/10m_vs_11m.SC2Map)
- [smac/env/starcraft2/maps/SMAC_Maps/1c3s5z.SC2Map](smac/env/starcraft2/maps/SMAC_Maps/1c3s5z.SC2Map)
- [smac/env/starcraft2/maps/SMAC_Maps/25m.SC2Map](smac/env/starcraft2/maps/SMAC_Maps/25m.SC2Map)
- [smac/env/starcraft2/maps/smac_maps.py](smac/env/starcraft2/maps/smac_maps.py)

</details>



This page provides a comprehensive overview of all the preconfigured maps available in the SMAC (StarCraft Multi-Agent Challenge) environment. These maps serve as scenarios for training and testing multi-agent reinforcement learning algorithms. For information on creating custom maps, see [Creating Custom Maps](#4.2).

## Map System Overview

SMAC maps are StarCraft II scenarios designed specifically for multi-agent reinforcement learning research. Each map defines a specific battle scenario with allied units (controlled by the learning algorithm) against enemy units (controlled by the built-in StarCraft II AI).

```mermaid
flowchart TD
    subgraph "SMAC Map System"
        SMACMap["SMACMap Class"]
        MapRegistry["map_param_registry Dictionary"]
        SC2MapFiles["SC2Map Files (.SC2Map)"]
        
        MapRegistry -->|"provides parameters for"| SMACMap
        SMACMap -->|"references"| SC2MapFiles
    end
    
    subgraph "Map Parameters"
        NAgents["n_agents: Number of allied units"]
        NEnemies["n_enemies: Number of enemy units"]
        Limit["limit: Episode time limit"]
        ARace["a_race: Allied race (T/P/Z)"]
        BRace["b_race: Enemy race (T/P/Z)"]
        UnitTypeBits["unit_type_bits: Unit type encoding size"]
        MapType["map_type: Scenario type"]
        
        MapRegistry -->|"contains"| NAgents
        MapRegistry -->|"contains"| NEnemies
        MapRegistry -->|"contains"| Limit
        MapRegistry -->|"contains"| ARace
        MapRegistry -->|"contains"| BRace
        MapRegistry -->|"contains"| UnitTypeBits
        MapRegistry -->|"contains"| MapType
    end
    
    StarCraft2Env["StarCraft2Env"] -->|"loads map from"| MapRegistry
    Agent["RL Agent"] -->|"interacts with"| StarCraft2Env
```

Sources: [smac/env/starcraft2/maps/smac_maps.py:8-13](), [smac/env/starcraft2/maps/smac_maps.py:16-224]()

## Map Parameters

Each map in SMAC is defined by a set of parameters that specify the scenario details:

| Parameter | Description |
|-----------|-------------|
| `n_agents` | Number of allied units controlled by the learning algorithm |
| `n_enemies` | Number of enemy units controlled by the built-in AI |
| `limit` | Maximum number of time steps for an episode |
| `a_race` | Race of allied units (T: Terran, P: Protoss, Z: Zerg) |
| `b_race` | Race of enemy units (T: Terran, P: Protoss, Z: Zerg) |
| `unit_type_bits` | Number of bits used to encode unit type information in observations |
| `map_type` | Type of scenario (e.g., marines, stalkers_and_zealots) |

These parameters are stored in the `map_param_registry` dictionary in [smac/env/starcraft2/maps/smac_maps.py:16-224]().

Sources: [smac/env/starcraft2/maps/smac_maps.py:16-224]()

## Map Types and Unit Compositions

SMAC provides several map types, each featuring different unit compositions:

```mermaid
graph TD
    subgraph "Map Types"
        Marines["marines"]
        StalkerZealots["stalkers_and_zealots"]
        Stalkers["stalkers"]
        MMM["MMM (Marines, Marauders, Medivacs)"]
        CSZ["colossi_stalkers_zealots"]
        Zealots["zealots"]
        Hydralisks["hydralisks"]
        Colossus["colossus"]
        Bane["bane (Banelings)"]
    end
    
    subgraph "Homogeneous Maps"
        Marines -->|"Examples"| M3["3m: 3 Marines vs 3 Marines"]
        Marines -->|"Examples"| M8["8m: 8 Marines vs 8 Marines"]
        Marines -->|"Examples"| M25["25m: 25 Marines vs 25 Marines"]
        Stalkers -->|"Examples"| S3Z3["3s_vs_3z: 3 Stalkers vs 3 Zealots"]
        Stalkers -->|"Examples"| S3Z4["3s_vs_4z: 3 Stalkers vs 4 Zealots"]
        Zealots -->|"Examples"| Corridor["corridor: 6 Zealots vs 24 Zerglings"]
        Bane -->|"Examples"| BvB["bane_vs_bane: 24 Banelings vs 24 Banelings"]
    end
    
    subgraph "Heterogeneous Maps"
        StalkerZealots -->|"Examples"| S2Z3["2s3z: 2 Stalkers & 3 Zealots"]
        StalkerZealots -->|"Examples"| S3Z5["3s5z: 3 Stalkers & 5 Zealots"]
        MMM -->|"Examples"| MMM1["MMM: 1 Medivac, 2 Marauders, 7 Marines"]
        MMM -->|"Examples"| MMM2["MMM2: 1 Medivac, 2 Marauders, 7 Marines vs 1M,3Ma,8M"]
        CSZ -->|"Examples"| C1S3Z5["1c3s5z: 1 Colossus, 3 Stalkers, 5 Zealots"]
    end
    
    subgraph "Asymmetric Maps"
        Marines -->|"Asymmetric"| M5v6["5m_vs_6m: 5 Marines vs 6 Marines"]
        Marines -->|"Asymmetric"| M8v9["8m_vs_9m: 8 Marines vs 9 Marines"]
        StalkerZealots -->|"Asymmetric"| S3Z5vS3Z6["3s5z_vs_3s6z: 3S,5Z vs 3S,6Z"]
        Colossus -->|"Asymmetric"| C2Z64["2c_vs_64zg: 2 Colossi vs 64 Zerglings"]
    end
```

Sources: [smac/env/starcraft2/maps/smac_maps.py:16-224]()

## Complete Map Listing

Below is a comprehensive table of all available maps in SMAC:

| Map Name | Allies | Enemies | Time Limit | Allied Race | Enemy Race | Unit Types | Map Type |
|----------|--------|---------|------------|-------------|------------|------------|----------|
| 3m | 3 | 3 | 60 | Terran | Terran | 0 | marines |
| 8m | 8 | 8 | 120 | Terran | Terran | 0 | marines |
| 25m | 25 | 25 | 150 | Terran | Terran | 0 | marines |
| 5m_vs_6m | 5 | 6 | 70 | Terran | Terran | 0 | marines |
| 8m_vs_9m | 8 | 9 | 120 | Terran | Terran | 0 | marines |
| 10m_vs_11m | 10 | 11 | 150 | Terran | Terran | 0 | marines |
| 27m_vs_30m | 27 | 30 | 180 | Terran | Terran | 0 | marines |
| MMM | 10 | 10 | 150 | Terran | Terran | 3 | MMM |
| MMM2 | 10 | 12 | 180 | Terran | Terran | 3 | MMM |
| 2s3z | 5 | 5 | 120 | Protoss | Protoss | 2 | stalkers_and_zealots |
| 3s5z | 8 | 8 | 150 | Protoss | Protoss | 2 | stalkers_and_zealots |
| 3s5z_vs_3s6z | 8 | 9 | 170 | Protoss | Protoss | 2 | stalkers_and_zealots |
| 3s_vs_3z | 3 | 3 | 150 | Protoss | Protoss | 0 | stalkers |
| 3s_vs_4z | 3 | 4 | 200 | Protoss | Protoss | 0 | stalkers |
| 3s_vs_5z | 3 | 5 | 250 | Protoss | Protoss | 0 | stalkers |
| 1c3s5z | 9 | 9 | 180 | Protoss | Protoss | 3 | colossi_stalkers_zealots |
| 2m_vs_1z | 2 | 1 | 150 | Terran | Protoss | 0 | marines |
| corridor | 6 | 24 | 400 | Protoss | Zerg | 0 | zealots |
| 6h_vs_8z | 6 | 8 | 150 | Zerg | Protoss | 0 | hydralisks |
| 2s_vs_1sc | 2 | 1 | 300 | Protoss | Zerg | 0 | stalkers |
| so_many_baneling | 7 | 32 | 100 | Protoss | Zerg | 0 | zealots |
| bane_vs_bane | 24 | 24 | 200 | Zerg | Zerg | 2 | bane |
| 2c_vs_64zg | 2 | 64 | 400 | Protoss | Zerg | 0 | colossus |

Sources: [smac/env/starcraft2/maps/smac_maps.py:16-224](), [smac/bin/map_list.py:10-24]()

## Map Implementation Details

The SMAC map system is implemented through the following components:

```mermaid
classDiagram
    class "pysc2.maps.lib.Map" {
        +string directory
        +string download
        +int players
        +int step_mul
        +int game_steps_per_episode
    }
    
    class "SMACMap" {
        +string directory = "SMAC_Maps"
        +string download = "https://github.com/oxwhirl/smac#smac-maps"
        +int players = 2
        +int step_mul = 8
        +int game_steps_per_episode = 0
    }
    
    class "map_param_registry" {
        +dict of map configurations
        +get_smac_map_registry()
    }
    
    "pysc2.maps.lib.Map" <|-- "SMACMap"
    "map_param_registry" -- "SMACMap": used to configure
    
    note for "SMACMap" "Defines base properties for all SMAC maps"
    note for "map_param_registry" "Contains specific parameters for each scenario"
```

The `SMACMap` class inherits from PySC2's `Map` class and sets default properties for all SMAC maps. The actual map instances are created dynamically at the end of the `smac_maps.py` file by using the map names from the registry:

```python
for name in map_param_registry.keys():
    globals()[name] = type(name, (SMACMap,), dict(filename=name))
```

This creates a class for each map name that inherits from `SMACMap` and has a filename attribute matching the map name. These classes are made available as global variables.

Sources: [smac/env/starcraft2/maps/smac_maps.py:8-13](), [smac/env/starcraft2/maps/smac_maps.py:231-232]()

## Map Storage and Access

SMAC maps are stored as `.SC2Map` files in the `SMAC_Maps` directory. Each map file contains the StarCraft II scenario definition in a binary format. The maps are loaded using the PySC2 map interface.

To access the map registry programmatically, SMAC provides a helper function:

```python
from smac.env.starcraft2.maps import smac_maps
map_registry = smac_maps.get_smac_map_registry()
```

You can also list all available maps and their parameters using the utility script in `smac/bin/map_list.py`.

Sources: [smac/env/starcraft2/maps/smac_maps.py:227-228](), [smac/bin/map_list.py:10-24]()

## Map Selection in Environment

When creating a SMAC environment, you can specify which map to use via the `map_name` parameter:

```python
from smac.env import StarCraft2Env

# Create an environment with the "3m" map
env = StarCraft2Env(map_name="3m")

# Or use a more complex map
env = StarCraft2Env(map_name="MMM2")
```

The environment will use the parameters from the `map_param_registry` to configure the scenario appropriately.

Sources: [smac/env/starcraft2/maps/smac_maps.py:16-224]()

---

# Page: Creating Custom Maps

# Creating Custom Maps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [smac/env/starcraft2/maps/SMAC_Maps/1c3s5z.SC2Map](smac/env/starcraft2/maps/SMAC_Maps/1c3s5z.SC2Map)
- [smac/env/starcraft2/maps/smac_maps.py](smac/env/starcraft2/maps/smac_maps.py)

</details>



This document explains how to extend SMAC by creating and adding your own custom scenarios and maps. It covers the entire process from designing maps in the StarCraft II Editor to registering them in the SMAC codebase. For information about using existing maps, see [Available Maps](#4.1).

## 1. Overview of Map Creation Process

Creating custom maps for SMAC involves three main steps:

```mermaid
flowchart LR
    A["1. Design Map in SC2 Editor"] --> B["2. Register Map in SMAC"]
    B --> C["3. Handle Custom Unit Types"]
    C --> D["4. Test Custom Map"]
```

**Custom Map Creation Process**

Sources: [README.md:78-86]()

## 2. Map Components and Structure

SMAC maps are based on the `SMACMap` class which inherits from PySC2's `lib.Map` class. Each map has associated parameters stored in the `map_param_registry` dictionary.

```mermaid
classDiagram
    class "lib.Map" {
        +directory: str
        +download: str
        +players: int
        +game_steps_per_episode: int
    }
    
    class "SMACMap" {
        +directory = "SMAC_Maps"
        +download = "https://github.com/oxwhirl/smac#smac-maps"
        +players = 2
        +step_mul = 8
        +game_steps_per_episode = 0
    }
    
    class "map_param_registry" {
        +n_agents: int
        +n_enemies: int
        +limit: int
        +a_race: str
        +b_race: str
        +unit_type_bits: int
        +map_type: str
    }
    
    "lib.Map" <|-- "SMACMap"
    "SMACMap" -- "map_param_registry": registered via
```

**SMAC Map Structure**

Sources: [smac/env/starcraft2/maps/smac_maps.py:8-14](), [smac/env/starcraft2/maps/smac_maps.py:16-224]()

## 3. Designing Maps with StarCraft II Editor

### 3.1 Setting Up the StarCraft II Editor

1. Install StarCraft II and its Editor
2. Launch the Editor and select "File > New..." to create a new map
3. Set up a basic terrain and layout for your scenario

### 3.2 Creating Special RL Units

SMAC uses special RL units that never automatically attack enemies, which is crucial for reinforcement learning scenarios.

```mermaid
flowchart TD
    A["Standard SC2 Unit"] --> B["Create Copy with Modified Behavior"]
    B --> C["Disable Auto-Attack AI"]
    C --> D["Set Unit ID and Properties"]
    D --> E["Add Unit to Map"]
```

**RL Unit Creation Process**

Follow these steps to create RL units:

1. Start with an existing SC2 unit as a template
2. Make a copy with modified behaviors
3. Disable auto-attack functionality in the unit's AI settings
4. Set a distinct unit ID for identification in SMAC
5. Place the units on the map at desired starting positions

Sources: [README.md:81-83]()

### 3.3 Setting Up Triggers and Events

Triggers are crucial for controlling the map's behavior:

1. Create a trigger to initialize unit positions
2. Set up visibility between allied and enemy units
3. Configure win/loss conditions (e.g., all enemy units destroyed)
4. Test the map within the editor to ensure it functions correctly

### 3.4 Saving and Exporting the Map

Save your map file (.SC2Map) in the appropriate directory:

1. Export the map from the SC2 Editor
2. Place the .SC2Map file in your `$SC2PATH/Maps/SMAC_Maps/` directory
3. Ensure the filename matches the map ID you'll register in SMAC

Sources: [README.md:67-68]()

## 4. Registering Maps in SMAC

To make SMAC aware of your custom map, you need to add its information to the `map_param_registry` in the `smac_maps.py` file.

### 4.1 Map Parameters

The following table shows the parameters required for each map:

| Parameter | Description | Example Values |
|-----------|-------------|---------------|
| n_agents | Number of ally units | 3, 5, 8, 10 |
| n_enemies | Number of enemy units | 3, 5, 8, 10 |
| limit | Episode time limit | 60, 120, 150, 200 |
| a_race | Ally race | "T" (Terran), "P" (Protoss), "Z" (Zerg) |
| b_race | Enemy race | "T" (Terran), "P" (Protoss), "Z" (Zerg) |
| unit_type_bits | Bits for unit type encoding | 0 (homogeneous), 2, 3 (heterogeneous) |
| map_type | Description of unit composition | "marines", "stalkers_and_zealots", "MMM" |

### 4.2 Adding a New Map Entry

To register your custom map, add a new entry to the `map_param_registry` dictionary:

```python
map_param_registry = {
    # Existing maps...
    
    "my_custom_map": {
        "n_agents": 5,
        "n_enemies": 5,
        "limit": 150,
        "a_race": "P",
        "b_race": "T",
        "unit_type_bits": 2,
        "map_type": "custom_unit_composition",
    },
    # More maps...
}
```

The map name specified as the dictionary key (e.g., "my_custom_map") should match the filename of your .SC2Map file.

Sources: [smac/env/starcraft2/maps/smac_maps.py:16-224](), [smac/env/starcraft2/maps/smac_maps.py:227-232]()

### 4.3 Map Registration Process

At the bottom of `smac_maps.py`, a dynamic registration process creates a global variable for each map:

```mermaid
flowchart LR
    A["map_param_registry"] --> B["Loop through all map keys"]
    B --> C["Create global variable for each map"]
    C --> D["Type with name=key and base=SMACMap"]
```

**Map Registration Flow**

This process makes each map accessible through the SMAC API.

Sources: [smac/env/starcraft2/maps/smac_maps.py:231-232]()

## 5. Handling Custom Unit Types

For heterogeneous maps (maps with multiple unit types), additional configuration is required in the `starcraft2.py` file.

### 5.1 Unit Type Bits

The `unit_type_bits` parameter specifies how many bits are needed to encode the different unit types:
- 0: Homogeneous units (all units are the same type)
- 2: Two types of units (e.g., stalkers and zealots)
- 3: Three types of units (e.g., medivacs, marauders, and marines)

### 5.2 Updating Unit IDs

For heterogeneous maps, you need to update the `_init_ally_unit_types()` function in `starcraft2.py` to handle the custom unit IDs:

1. Identify the unit IDs of your custom RL units
2. Add appropriate conditionals to the `_init_ally_unit_types()` function
3. Set the correct type_id for each unit based on the unit ID

Sources: [README.md:85-86]()

## 6. Testing Custom Maps

### 6.1 Using the Random Agents Example

You can test your custom map with the random agents example provided in SMAC:

```bash
python -m smac.examples.random_agents --map_name my_custom_map
```

This allows you to verify that:
- The map loads correctly
- Units are properly initialized
- Action and observation spaces work as expected
- Game dynamics match your design

Sources: [README.md:87-93]()

### 6.2 Debugging Map Issues

Common issues that may arise:
- Map not found: Check the file location and name
- Unit IDs not recognized: Verify unit creation and ID assignment
- Unexpected behavior: Check map triggers and unit properties
- Episode length issues: Adjust the limit parameter in the registry

## 7. Best Practices

1. **Study Existing Maps**: Before creating your own map, examine the existing maps to understand the common patterns and design principles.

2. **Start Simple**: Begin with a simple scenario (e.g., homogeneous units) before attempting more complex heterogeneous compositions.

3. **Incremental Testing**: Test each component of your map as you develop it, rather than waiting until the end.

4. **Documentation**: Document any special features or requirements of your custom map to help others use it.

## 8. Example Workflow

```mermaid
sequenceDiagram
    participant Developer
    participant SC2Editor as "StarCraft II Editor"
    participant MapRegistry as "map_param_registry"
    participant SC2Env as "StarCraft2Env"
    
    Developer->>SC2Editor: Create new map
    Developer->>SC2Editor: Add special RL units
    Developer->>SC2Editor: Setup triggers and conditions
    SC2Editor-->>Developer: Export .SC2Map file
    Developer->>SC2Editor: Test map in editor
    Developer->>MapRegistry: Add map parameters
    Developer->>SC2Env: Update _init_ally_unit_types() if needed
    Developer->>SC2Env: Test with random_agents.py
    SC2Env-->>Developer: Feedback (success/errors)
```

**Custom Map Development Workflow**

Sources: [README.md:78-93]()

## 9. Conclusion

Creating custom maps allows you to design specific scenarios tailored to your research needs. By following the steps outlined in this document, you can extend SMAC with custom maps that focus on particular multi-agent challenges or scenarios of interest.

Remember that the complexity of your maps can grow with your experience, from simple homogeneous unit scenarios to complex mixed-unit tactical challenges.

---

# Page: Framework Integrations

# Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [smac/env/pettingzoo/StarCraft2PZEnv.py](smac/env/pettingzoo/StarCraft2PZEnv.py)
- [smac/examples/rllib/env.py](smac/examples/rllib/env.py)
- [smac/examples/rllib/model.py](smac/examples/rllib/model.py)

</details>



This page documents how SMAC (StarCraft Multi-Agent Challenge) integrates with popular reinforcement learning frameworks, enabling researchers and practitioners to leverage various algorithms and tools for multi-agent reinforcement learning. SMAC's core environment can be adapted for use with different frameworks through wrapper classes that translate between SMAC's interface and the target framework's expected format.

For information about the core SMAC environment itself, see [Core Environment](#3).

## Overview

SMAC provides integrations with two major reinforcement learning frameworks:

1. **PettingZoo** - A common API for multi-agent reinforcement learning environments
2. **RLlib** - Ray's scalable reinforcement learning library

These integrations allow users to leverage the algorithms and tools provided by these frameworks while using SMAC's StarCraft II multi-agent scenarios.

```mermaid
flowchart TD
    subgraph "SMAC Core"
        SC2Env["StarCraft2Env"]
        MultiEnv["MultiAgentEnv"]
        MultiEnv --> SC2Env
    end
    
    subgraph "Framework Integrations"
        PZEnv["StarCraft2PZEnv"]
        RLEnv["RLlibStarCraft2Env"]
        MaskedModel["MaskedActionsModel"]
        
        SC2Env --> PZEnv
        SC2Env --> RLEnv
        RLEnv --> MaskedModel
    end
    
    subgraph "External Frameworks"
        PZ["PettingZoo API"]
        RL["RLlib API"]
        
        PZEnv --> PZ
        RLEnv --> RL
    end
```

*Diagram: SMAC Framework Integration Architecture*

Sources: [README.md:190-197](), [smac/env/pettingzoo/StarCraft2PZEnv.py](), [smac/examples/rllib/env.py]()

## PettingZoo Integration

[PettingZoo](https://pettingzoo.farama.org/) is a Python library that provides a common API for multi-agent reinforcement learning environments. SMAC integrates with PettingZoo through the `StarCraft2PZEnv` wrapper class.

### Architecture

The PettingZoo integration transforms SMAC's environment interface to conform to PettingZoo's `ParallelEnv` API. This allows SMAC environments to be used with any algorithm or tool compatible with PettingZoo.

```mermaid
classDiagram
    class ParallelEnv {
        <<PettingZoo>>
        +reset()
        +step(actions)
        +observation_space(agent)
        +action_space(agent)
    }
    
    class StarCraft2Env {
        <<SMAC>>
        +reset()
        +step(actions)
        +get_obs()
        +get_state()
        +get_avail_agent_actions()
    }
    
    class smac_parallel_env {
        -env: StarCraft2Env
        -agents: list
        -action_spaces: dict
        -observation_spaces: dict
        +reset()
        +step(all_actions)
        +observation_space(agent)
        +action_space(agent)
        +state()
        -_observe_all()
        -_all_rewards()
        -_all_terms_truncs()
    }
    
    class _parallel_env {
        <<EzPickle>>
        +__init__(max_cycles, **smac_args)
    }
    
    ParallelEnv <|-- smac_parallel_env
    StarCraft2Env --o smac_parallel_env: Contains
    smac_parallel_env <|-- _parallel_env
```

*Diagram: PettingZoo Integration Class Structure*

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:36-208]()

### Key Components

1. **`parallel_env` function**: Creates a PettingZoo parallel environment from SMAC arguments.
2. **`raw_env` function**: Converts the parallel environment to an AEC (Agent Environment Cycle) environment.
3. **`smac_parallel_env` class**: Main wrapper that adapts SMAC to PettingZoo's parallel environment interface.
4. **`_parallel_env` class**: The final environment class that inherits from `smac_parallel_env` and `EzPickle`.

The wrapper handles:

- Agent naming and identification
- Observation and action space conversion
- Reward distribution
- Termination conditions
- State management

### Observation and Action Space

The PettingZoo integration transforms SMAC's observations into a dictionary format with:

- `observation`: The agent's observation vector
- `action_mask`: Binary vector indicating valid actions

```python
self.observation_spaces = {
    name: spaces.Dict(
        {
            "observation": spaces.Box(
                low=-1,
                high=1,
                shape=(observation_size,),
                dtype="float32",
            ),
            "action_mask": spaces.Box(
                low=0,
                high=1,
                shape=(self.action_spaces[name].n,),
                dtype=np.int8,
            ),
        }
    )
    for name in self.agents
}
```

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:46-64]()

### Usage

To use SMAC with PettingZoo:

```python
from smac.env.pettingzoo import parallel_env

# Create a PettingZoo environment from SMAC
env = parallel_env(map_name="8m")

# Reset and get initial observations
observations = env.reset()

# Step through environment
actions = {agent: env.action_space(agent).sample() for agent in env.agents}
observations, rewards, terminations, truncations, infos = env.step(actions)
```

Sources: [README.md:195-197]()

## RLlib Integration

[RLlib](https://docs.ray.io/en/latest/rllib/index.html) is a scalable reinforcement learning library that provides implementations of many reinforcement learning algorithms. SMAC integrates with RLlib through the `RLlibStarCraft2Env` wrapper class.

### Architecture

The RLlib integration adapts SMAC to be compatible with RLlib's multi-agent environment interface, allowing users to train agents using algorithms like PPO, IMPALA, and QMIX.

```mermaid
classDiagram
    class MultiAgentEnv {
        <<RLlib>>
        +reset()
        +step(action_dict)
    }
    
    class StarCraft2Env {
        <<SMAC>>
        +reset()
        +step(actions)
        +get_obs()
        +get_avail_agent_actions()
    }
    
    class RLlibStarCraft2Env {
        -_env: StarCraft2Env
        -_ready_agents: list
        +observation_space: Dict
        +action_space: Discrete
        +reset()
        +step(action_dict)
        +close()
        +seed()
    }
    
    class MaskedActionsModel {
        -_build_layers_v2(input_dict, num_outputs, options)
    }
    
    MultiAgentEnv <|-- RLlibStarCraft2Env
    StarCraft2Env --o RLlibStarCraft2Env: Contains
    RLlibStarCraft2Env --> MaskedActionsModel: Uses
```

*Diagram: RLlib Integration Class Structure*

Sources: [smac/examples/rllib/env.py:16-116](), [smac/examples/rllib/model.py:11-50]()

### Key Components

1. **`RLlibStarCraft2Env` class**: Wraps the SMAC environment to be compatible with RLlib's `MultiAgentEnv` interface.
2. **`MaskedActionsModel` class**: Custom model that handles action masking for StarCraft's variable-length action space.

The wrapper handles:

- Dictionary-based observation and action spaces
- Action masking
- Reward distribution
- Termination conditions

### Action Masking

A key feature of the RLlib integration is action masking, which prevents agents from taking invalid actions. This is implemented using the `MaskedActionsModel` class:

```mermaid
flowchart TD
    Input["Input Dict"] --> Extract["Extract Action Mask"]
    Extract --> Process["Process Neural Network"]
    Process --> Mask["Mask Invalid Actions"]
    Mask --> Output["Output Action Logits"]
    
    subgraph "MaskedActionsModel"
        Extract
        Process
        Mask
    end
```

*Diagram: Action Masking Flow*

Sources: [smac/examples/rllib/model.py:17-50]()

The model sets the logits for invalid actions to a large negative value, effectively giving them zero probability during action sampling:

```python
# Mask out invalid actions (use tf.float32.min for stability)
inf_mask = tf.maximum(tf.log(action_mask), tf.float32.min)
masked_logits = inf_mask + action_logits
```

Sources: [smac/examples/rllib/model.py:47-48]()

### Observation and Action Space

The RLlib integration formats SMAC's observations as dictionaries containing:

```python
self.observation_space = Dict(
    {
        "obs": Box(-1, 1, shape=(self._env.get_obs_size(),)),
        "action_mask": Box(
            0, 1, shape=(self._env.get_total_actions(),)
        ),
    }
)
self.action_space = Discrete(self._env.get_total_actions())
```

Sources: [smac/examples/rllib/env.py:34-42]()

### Usage

To use SMAC with RLlib:

```python
from ray import tune
from smac.examples.rllib import RLlibStarCraft2Env
from smac.examples.rllib.model import MaskedActionsModel

# Register the environment and model
tune.register_env(
    "sc2", lambda config: RLlibStarCraft2Env(**config)
)

# Configure training
config = {
    "env": "sc2",
    "env_config": {
        "map_name": "8m",
    },
    "model": {
        "custom_model": MaskedActionsModel,
    },
    "framework": "tf",
    "multiagent": {
        "policies": {"shared_policy"},
        "policy_mapping_fn": lambda agent_id: "shared_policy",
    },
}

# Run training
tune.run("PPO", config=config)
```

Sources: [README.md:190-194]()

## Comparison of Integrations

Here's a comparison of the two framework integrations:

| Feature | PettingZoo Integration | RLlib Integration |
|---------|------------------------|-------------------|
| Interface | Adapts to PettingZoo's ParallelEnv | Adapts to RLlib's MultiAgentEnv |
| Agent IDs | Named based on unit type (e.g., "marine_0") | Numeric indices (0, 1, 2, ...) |
| Observation | Dict with observation and action_mask | Dict with obs and action_mask |
| Action Space | Discrete | Discrete |
| Action Masking | Handled in environment | Handled in custom model |
| Algorithms | Any compatible with PettingZoo | RLlib algorithms (PPO, IMPALA, QMIX, etc.) |
| Scalability | Limited to single process | Scalable (distributed training) |
| Rendering | Supported via SC2 client | Supported via SC2 client |

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py](), [smac/examples/rllib/env.py]()

## Environment Interaction Flow

The following sequence diagram illustrates how agents interact with SMAC through these framework integrations:

```mermaid
sequenceDiagram
    participant Agent
    participant Framework as Framework (PettingZoo/RLlib)
    participant Wrapper as Integration Wrapper
    participant SMAC as StarCraft2Env
    
    Agent->>Framework: Initialize
    Framework->>Wrapper: Create environment
    Wrapper->>SMAC: Initialize
    
    Agent->>Framework: Reset environment
    Framework->>Wrapper: reset()
    Wrapper->>SMAC: reset()
    SMAC-->>Wrapper: Initial observations
    Wrapper-->>Framework: Formatted observations
    Framework-->>Agent: Initial observations
    
    loop Until episode ends
        Agent->>Framework: Select actions
        Framework->>Wrapper: step(actions)
        Wrapper->>SMAC: step(converted_actions)
        SMAC-->>Wrapper: observations, rewards, done
        Wrapper-->>Framework: Formatted observations, rewards, dones, infos
        Framework-->>Agent: Results
    end
    
    Agent->>Framework: Close environment
    Framework->>Wrapper: close()
    Wrapper->>SMAC: close()
```

*Diagram: Framework Integration Interaction Flow*

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:179-202](), [smac/examples/rllib/env.py:62-107]()

## Conclusion

SMAC's framework integrations provide flexibility in how researchers and practitioners can use the environment. The PettingZoo integration offers compatibility with a standardized multi-agent API, while the RLlib integration enables scalable training with state-of-the-art algorithms.

These integrations make SMAC more accessible to the wider reinforcement learning community and allow users to leverage existing tools and algorithms without having to write custom adapters.

For detailed information about using these integrations, see [PettingZoo Examples](#6.2) and [RLlib Examples](#6.3).

---

# Page: PettingZoo Integration

# PettingZoo Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smac/env/pettingzoo/StarCraft2PZEnv.py](smac/env/pettingzoo/StarCraft2PZEnv.py)
- [smac/env/pettingzoo/__init__.py](smac/env/pettingzoo/__init__.py)
- [smac/env/pettingzoo/test/all_test.py](smac/env/pettingzoo/test/all_test.py)
- [smac/env/pettingzoo/test/smac_pettingzoo_test.py](smac/env/pettingzoo/test/smac_pettingzoo_test.py)
- [smac/examples/pettingzoo/README.rst](smac/examples/pettingzoo/README.rst)
- [smac/examples/pettingzoo/__init__.py](smac/examples/pettingzoo/__init__.py)

</details>



## Purpose and Scope

This document provides a comprehensive explanation of SMAC's integration with PettingZoo, a Python library for multi-agent reinforcement learning environments. The integration allows SMAC environments to be used within the standardized PettingZoo API, enabling compatibility with algorithms and frameworks that support this interface. This document covers the architecture, implementation details, and usage of the PettingZoo integration for SMAC.

For information about integration with RLlib, see [RLlib Integration](#5.2).

## Overview

SMAC's PettingZoo integration enables users to interact with StarCraft II multi-agent environments using the standardized PettingZoo API. The integration supports both the Parallel API (where all agents act simultaneously) and the AEC (Agent Environment Cycle) API.

```mermaid
flowchart TD
    subgraph "SMAC Core"
        SC2Env["StarCraft2Env"]
    end
    
    subgraph "PettingZoo Integration"
        SC2PZ["StarCraft2PZEnv"]
        ParallelEnv["PettingZoo ParallelEnv"]
        AECEnv["PettingZoo AEC Env"]
        
        SC2PZ --> ParallelEnv
        ParallelEnv --> AECEnv
    end
    
    SC2Env --> SC2PZ
    
    subgraph "User Code"
        ParallelUsage["Parallel API Usage"]
        AECUsage["AEC API Usage"]
    end
    
    ParallelEnv --> ParallelUsage
    AECEnv --> AECUsage
```

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:36-209](). [smac/env/pettingzoo/StarCraft2PZEnv.py:14-33]().

## Architecture

The PettingZoo integration consists of the following main components:

```mermaid
classDiagram
    class StarCraft2Env {
        +step(actions)
        +reset()
        +get_obs()
        +get_state()
        +get_avail_actions()
    }
    
    class ParallelEnv {
        <<interface>>
        +step(actions)
        +reset()
        +observation_space(agent)
        +action_space(agent)
    }
    
    class smac_parallel_env {
        -env: StarCraft2Env
        -agents: list
        -action_spaces: dict
        -observation_spaces: dict
        +step(all_actions)
        +reset()
        +observation_space(agent)
        +action_space(agent)
        +state()
    }
    
    class _parallel_env {
        +metadata
    }
    
    StarCraft2Env <-- smac_parallel_env : wraps
    ParallelEnv <|-- smac_parallel_env : implements
    smac_parallel_env <|-- _parallel_env : extends
    
    class parallel_env {
        <<function>>
    }
    
    class raw_env {
        <<function>>
    }
    
    class make_env {
        <<function>>
    }
    
    _parallel_env <-- parallel_env : creates
    parallel_env <-- raw_env : converts to AEC
    raw_env <-- make_env : adds wrappers
```

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:36-209](). [smac/env/pettingzoo/StarCraft2PZEnv.py:214-220](). [smac/env/pettingzoo/StarCraft2PZEnv.py:14-33]().

### Core Components

1. **smac_parallel_env** - The main class that wraps the SMAC `StarCraft2Env` and implements the PettingZoo `ParallelEnv` interface. This enables simultaneous actions from all agents.

2. **_parallel_env** - A concrete implementation that adds EzPickle functionality for serialization and defines metadata.

3. **Factory Functions**:
   - `parallel_env()` - Creates a parallel environment
   - `raw_env()` - Converts the parallel environment to an AEC environment
   - `make_env()` - Adds wrappers to the environment for validation and enforcement

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:36-209](). [smac/env/pettingzoo/StarCraft2PZEnv.py:14-33]().

## Environment Initialization

The PettingZoo integration provides functions to create environments with different characteristics:

```mermaid
flowchart TD
    ParallelEnv["parallel_env()"]
    RawEnv["raw_env()"]
    MakeEnv["make_env()"]
    
    ParallelEnv --> SMACArgs["SMAC Arguments\n(map_name, etc.)"]
    ParallelEnv --> MaxCycles["max_cycles\n(default: map limit)"]
    
    ParallelEnv --> PZParallel["PettingZoo Parallel Environment"]
    PZParallel --> RawEnv --> PZAec["PettingZoo AEC Environment"]
    
    RawEnv --> MakeEnv --> WrappedEnv["Wrapped Environment\n- AssertOutOfBounds\n- OrderEnforcing"]
    
    SMACArgs --> StarCraft2Env["StarCraft2Env"]
    StarCraft2Env --> SMACParallel["smac_parallel_env"]
    SMACParallel --> PZParallel
```

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:14-33](). [smac/env/pettingzoo/StarCraft2PZEnv.py:214-220]().

### Creating Environments

The PettingZoo integration provides three main functions for creating environments:

1. **parallel_env()** - Creates a parallel environment where all agents act simultaneously:
   ```python
   from smac.env.pettingzoo import StarCraft2PZEnv
   env = StarCraft2PZEnv.parallel_env(map_name="8m")
   ```

2. **raw_env()** - Creates an AEC environment from the parallel environment:
   ```python
   from smac.env.pettingzoo import StarCraft2PZEnv
   env = StarCraft2PZEnv.raw_env(map_name="8m")
   ```

3. **env()** - Creates a wrapped AEC environment with additional validation:
   ```python
   from smac.env.pettingzoo import StarCraft2PZEnv
   env = StarCraft2PZEnv.env(map_name="8m")
   ```

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:14-33](). [smac/env/pettingzoo/StarCraft2PZEnv.py:211]().

## Agent Naming and Identification

The PettingZoo integration provides a mapping between SMAC agent IDs and human-readable agent names based on unit types.

```mermaid
flowchart TD
    subgraph "SMAC Environment"
        SMAC_IDs["Agent IDs (0, 1, 2, ...)"]
        UnitTypes["Unit Types (marine_id, zealot_id, etc.)"]
    end
    
    subgraph "PettingZoo Environment"
        PZ_Agents["Agent Names (marine_0, zealot_1, etc.)"]
        AgentsMap["agents_id Dictionary"]
    end
    
    SMAC_IDs --> AgentsMap
    UnitTypes --> PZ_Agents
    PZ_Agents --> AgentsMap
    
    AgentsMap --> Translation["Translation between\nSMAC ID and PZ name"]
```

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:75-116](). [smac/env/pettingzoo/StarCraft2PZEnv.py:141-142]().

### Agent Initialization Process

The agent initialization in the `_init_agents` method:

1. Iterates through all agents in the underlying SMAC environment
2. Identifies the unit type (marine, marauder, medivac, etc.)
3. Creates agent names in the format `{type}_{index}` (e.g., "marine_0", "zealot_1")
4. Creates a mapping between PettingZoo agent names and SMAC agent IDs
5. Sets up the action space for each agent

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:75-116]().

## Observation and Action Spaces

The PettingZoo integration defines structured observation and action spaces that conform to the Gymnasium specification.

### Observation Space

Each agent's observation is a dictionary with two components:

```
{
    "observation": Box(low=-1, high=1, shape=(obs_size,), dtype=float32),
    "action_mask": Box(low=0, high=1, shape=(action_space_size,), dtype=int8)
}
```

The `observation` contains the agent's raw observations from SMAC, while the `action_mask` indicates which actions are valid for the agent at the current timestep.

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:45-64](). [smac/env/pettingzoo/StarCraft2PZEnv.py:150-160]().

### Action Space

Each agent has a `Discrete` action space with size equal to the total number of possible actions in SMAC minus 1 (since the no-op action is handled separately for dead units).

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:81-84]().

### State Space

The environment also provides a state space that represents the global state of the environment:

```python
spaces.Box(low=-1, high=1, shape=(state_size,), dtype="float32")
```

This can be accessed using the `state()` method of the environment.

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:65-66](). [smac/env/pettingzoo/StarCraft2PZEnv.py:204-205]().

## Environment Interaction

The PettingZoo integration provides a standardized interface for interacting with SMAC environments following the PettingZoo API.

```mermaid
sequenceDiagram
    participant Agent
    participant PZEnv as PettingZoo Environment
    participant SMACEnv as SMAC Environment
    
    Agent->>PZEnv: reset()
    PZEnv->>SMACEnv: reset()
    SMACEnv-->>PZEnv: Initial state
    PZEnv-->>Agent: {agent: observation} dictionary
    
    loop Until episode ends
        Agent->>PZEnv: step({agent: action})
        PZEnv->>PZEnv: Convert agent actions to SMAC format
        PZEnv->>SMACEnv: step(action_list)
        SMACEnv-->>PZEnv: reward, terminated, info
        PZEnv->>PZEnv: Process termination conditions
        PZEnv->>PZEnv: Update agent list
        PZEnv-->>Agent: observations, rewards, terminations, truncations, infos
    end
    
    Agent->>PZEnv: close()
    PZEnv->>SMACEnv: close()
```

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:131-139](). [smac/env/pettingzoo/StarCraft2PZEnv.py:179-202](). [smac/env/pettingzoo/StarCraft2PZEnv.py:128-129]().

### Reset

The `reset()` method:
1. Resets the underlying SMAC environment
2. Initializes the list of active agents
3. Sets up termination and truncation flags
4. Returns initial observations for all agents

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:131-139]().

### Step

The `step()` method:
1. Converts PettingZoo agent actions to SMAC format (adding 1 to handle no-op)
2. Steps the underlying SMAC environment
3. Processes rewards, terminations, and truncations
4. Gets updated observations
5. Updates the list of active agents
6. Returns observations, rewards, terminations, truncations, and infos

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:179-202]().

### Termination and Truncation

The environment handles two types of episode endings:
- **Termination**: When an agent dies or the environment reaches a terminal state
- **Truncation**: When the episode reaches the maximum number of cycles

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:162-177](). [smac/env/pettingzoo/StarCraft2PZEnv.py:193-195]().

## Example Usage

Here's a simple example of how to use the PettingZoo integration:

```python
from smac.env.pettingzoo import StarCraft2PZEnv

# Create a parallel environment
env = StarCraft2PZEnv.parallel_env(map_name="8m")

# Reset the environment
observations = env.reset()

# Main loop
while env.agents:  # Continue until all agents are done
    # Random actions for all agents
    actions = {agent: env.action_space(agent).sample() for agent in env.agents}
    
    # Step the environment
    observations, rewards, terminations, truncations, infos = env.step(actions)
    
    # Optionally render
    env.render()

# Close the environment
env.close()
```

For more detailed examples, refer to [PettingZoo Examples](#6.2).

Sources: [smac/examples/pettingzoo/README.rst:12-26]().

## Testing

The PettingZoo integration includes test files that ensure the environment conforms to the PettingZoo API specifications:

- `all_test.py`: Tests the environment across all available SMAC maps
- `smac_pettingzoo_test.py`: Tests the API compatibility and serialization

These tests use PettingZoo's built-in test utilities to verify that the environment correctly implements the expected interface.

Sources: [smac/env/pettingzoo/test/all_test.py:1-28](). [smac/env/pettingzoo/test/smac_pettingzoo_test.py:1-24]().

## Summary

The PettingZoo integration for SMAC provides a standardized interface for multi-agent reinforcement learning with StarCraft II environments. It supports both parallel and AEC interaction patterns, offers readable agent names, and handles the conversion between SMAC and PettingZoo conventions. This integration enables the use of SMAC environments with algorithms and frameworks that are compatible with the PettingZoo API.

---

# Page: RLlib Integration

# RLlib Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smac/examples/rllib/README.rst](smac/examples/rllib/README.rst)
- [smac/examples/rllib/__init__.py](smac/examples/rllib/__init__.py)
- [smac/examples/rllib/env.py](smac/examples/rllib/env.py)
- [smac/examples/rllib/model.py](smac/examples/rllib/model.py)
- [smac/examples/rllib/run_ppo.py](smac/examples/rllib/run_ppo.py)
- [smac/examples/rllib/run_qmix.py](smac/examples/rllib/run_qmix.py)

</details>



This page documents the integration of SMAC (StarCraft Multi-Agent Challenge) with RLlib, a scalable reinforcement learning library that is part of the Ray project. The integration enables researchers and developers to use SMAC environments with RLlib's reinforcement learning algorithms and distributed training infrastructure.

For information about the core SMAC environment, see [Core Environment](#3), and for the PettingZoo integration, see [PettingZoo Integration](#5.1).

## Architecture Overview

The RLlib integration consists of two primary components:

1. **RLlibStarCraft2Env**: A wrapper that adapts the core StarCraft2Env to RLlib's multi-agent environment interface
2. **MaskedActionsModel**: A custom model that handles StarCraft's variable-length action space by masking invalid actions

### RLlib Integration Architecture

```mermaid
flowchart TD
    subgraph "SMAC Core"
        SC2Env["StarCraft2Env"]
    end
    
    subgraph "RLlib Integration"
        RLlibEnv["RLlibStarCraft2Env"]
        MaskedModel["MaskedActionsModel"]
        RLlibEnv --- MaskedModel
    end
    
    subgraph "RLlib Framework"
        RLlibAPI["RLlib MultiAgentEnv API"]
        PPO["PPO Algorithm"]
        QMIX["QMIX Algorithm"]
        RLlibAPI --- PPO
        RLlibAPI --- QMIX
    end
    
    SC2Env --> RLlibEnv
    RLlibEnv --> RLlibAPI
```

Sources: [smac/examples/rllib/env.py](), [smac/examples/rllib/model.py](), [smac/examples/rllib/run_ppo.py](), [smac/examples/rllib/run_qmix.py]()

## RLlibStarCraft2Env

The `RLlibStarCraft2Env` class wraps the core SMAC environment to make it compatible with RLlib's multi-agent interface. It handles the conversion of SMAC observations and actions to the format expected by RLlib.

### Class Definition and Initialization

```mermaid
classDiagram
    class RLlibStarCraft2Env {
        -_env: StarCraft2Env
        -_ready_agents: list
        +observation_space: Dict
        +action_space: Discrete
        +__init__(smac_args)
        +reset()
        +step(action_dict)
        +close()
        +seed(seed)
    }
    
    class rllib.MultiAgentEnv {
        <<interface>>
        +reset()
        +step(action_dict)
    }
    
    rllib.MultiAgentEnv <|-- RLlibStarCraft2Env
```

Sources: [smac/examples/rllib/env.py:16-116]()

The wrapper class inherits from `rllib.MultiAgentEnv` and provides the following:

- **Observation Space**: A dictionary containing:
  - `obs`: The agent's observation vector
  - `action_mask`: A binary mask indicating valid actions
- **Action Space**: A discrete space based on the total number of possible actions in SMAC

```python
# Observation space definition
self.observation_space = Dict(
    {
        "obs": Box(-1, 1, shape=(self._env.get_obs_size(),)),
        "action_mask": Box(0, 1, shape=(self._env.get_total_actions(),))
    }
)
```

Sources: [smac/examples/rllib/env.py:34-41]()

### Key Methods

#### reset()

The `reset()` method initializes a new episode and returns observations for all agents:

- Calls the underlying SMAC environment's `reset()` method
- Constructs observation dictionaries for each agent with their observations and action masks
- Returns a dictionary mapping agent IDs to their observations

Sources: [smac/examples/rllib/env.py:44-60]()

#### step(action_dict)

The `step()` method advances the environment by one step and returns observations, rewards, done flags, and info:

- Takes a dictionary mapping agent IDs to actions
- Validates that actions are provided for all agents
- Executes actions in the SMAC environment
- Returns new observations, rewards, done flags, and info for all agents

Sources: [smac/examples/rllib/env.py:62-107]()

## MaskedActionsModel

The `MaskedActionsModel` class is a custom RLlib model that handles StarCraft's variable-length action space by masking out invalid actions.

### Action Masking Process

```mermaid
flowchart TD
    Input["Input Dict (obs + action_mask)"] --> FCLayers["Fully Connected Layers"]
    FCLayers --> Logits["Action Logits"]
    ActionMask["Action Mask"] --> MaskLogic["Mask Logic (-∞ for invalid actions)"]
    Logits --> MaskLogic
    MaskLogic --> MaskedLogits["Masked Logits"]
    MaskedLogits --> Output["Output (Policy Distribution)"]
```

Sources: [smac/examples/rllib/model.py:11-50]()

The model:
1. Takes an input dictionary containing both the observation and action mask
2. Processes the observation through standard fully connected layers
3. Produces action logits (unnormalized probabilities)
4. Applies the action mask by setting invalid action logits to negative infinity
5. Returns the masked logits, which ensure only valid actions have non-zero probabilities

```python
# Core action masking logic
inf_mask = tf.maximum(tf.log(action_mask), tf.float32.min)
masked_logits = inf_mask + action_logits
```

Sources: [smac/examples/rllib/model.py:46-48]()

## Using the RLlib Integration

The SMAC-RLlib integration supports two main reinforcement learning algorithms: PPO and QMIX.

### PPO (Independent Policy Learning)

The PPO example demonstrates independent policy learning, where each agent has its own policy, but policies share weights.

```mermaid
flowchart TD
    subgraph "Environment Setup"
        RegisterEnv["register_env('smac', RLlibStarCraft2Env)"]
        RegisterModel["ModelCatalog.register_custom_model()"]
    end
    
    subgraph "Agent Configuration"
        IndepPolicies["Independent Policies (weight sharing)"]
        ObsFilter["observation_filter: NoFilter"]
        CustomModel["model: MaskedActionsModel"]
    end
    
    subgraph "Training"
        PPOAlgo["PPO Algorithm"]
        PPOTraining["Distributed Training"]
    end
    
    RegisterEnv --> PPOAlgo
    RegisterModel --> CustomModel
    IndepPolicies --> PPOAlgo
    ObsFilter --> PPOAlgo
    CustomModel --> PPOAlgo
    PPOAlgo --> PPOTraining
```

Sources: [smac/examples/rllib/run_ppo.py:15-56]()

Key configuration aspects:
- Each agent has an independent policy (but weights are shared)
- Uses the `MaskedActionsModel` to handle action masking
- Disables observation filtering, which would interfere with action masks
- Configurable number of workers for distributed training

### QMIX (Centralized Training with Decentralized Execution)

The QMIX example demonstrates centralized training with decentralized execution, where agents are grouped together and trained using the QMIX algorithm.

```mermaid
flowchart TD
    subgraph "Environment Setup"
        EnvCreator["env_creator function"]
        AgentGrouping["Agent Grouping (all agents in one group)"]
        RegisterEnv["register_env('sc2_grouped', env_creator)"]
    end
    
    subgraph "QMIX Configuration"
        ObsSpace["Tuple of observation spaces"]
        ActSpace["Tuple of action spaces"]
        GroupedEnv["Environment with agent groups"]
    end
    
    subgraph "Training"
        QMIXAlgo["QMIX Algorithm"]
        CentralizedTraining["Centralized Training"]
    end
    
    EnvCreator --> AgentGrouping
    AgentGrouping --> GroupedEnv
    ObsSpace --> GroupedEnv
    ActSpace --> GroupedEnv
    RegisterEnv --> QMIXAlgo
    GroupedEnv --> QMIXAlgo
    QMIXAlgo --> CentralizedTraining
```

Sources: [smac/examples/rllib/run_qmix.py:15-59]()

Key configuration aspects:
- Agents are grouped together for centralized training
- Uses the `with_agent_groups` method to configure agent grouping
- QMIX's hyperparameters are different from pymarl's QMIX implementation
- Enables centralized training with decentralized execution

## Running Examples

Both PPO and QMIX examples can be run with command-line arguments to customize the training:

```bash
# Run PPO example on 8m map with 4 workers and 200 iterations
python run_ppo.py --map-name=8m --num-workers=4 --num-iters=200

# Run QMIX example on 2s3z map with 2 workers and 100 iterations
python run_qmix.py --map-name=2s3z --num-workers=2 --num-iters=100
```

Sources: [smac/examples/rllib/README.rst:1-15]()

## Observation and Action Flow

```mermaid
sequenceDiagram
    participant Agent
    participant RLlibEnv as RLlibStarCraft2Env
    participant SMAC as StarCraft2Env
    participant MaskedModel as MaskedActionsModel
    participant RLlib as RLlib Trainer
    
    Agent->>RLlibEnv: reset()
    RLlibEnv->>SMAC: reset()
    SMAC-->>RLlibEnv: obs_list, state_list
    RLlibEnv->>SMAC: get_avail_agent_actions()
    SMAC-->>RLlibEnv: action_mask
    RLlibEnv-->>Agent: {obs, action_mask}
    
    Agent->>RLlib: get_action({obs, action_mask})
    RLlib->>MaskedModel: forward({obs, action_mask})
    MaskedModel->>MaskedModel: Apply action mask
    MaskedModel-->>RLlib: masked_logits
    RLlib-->>Agent: action
    
    Agent->>RLlibEnv: step(action_dict)
    RLlibEnv->>SMAC: step(actions)
    SMAC-->>RLlibEnv: reward, done, info
    RLlibEnv->>SMAC: get_obs()
    SMAC-->>RLlibEnv: obs_list
    RLlibEnv->>SMAC: get_avail_agent_actions()
    SMAC-->>RLlibEnv: action_mask
    RLlibEnv-->>Agent: {obs, action_mask}, rewards, dones, infos
```

Sources: [smac/examples/rllib/env.py:44-107](), [smac/examples/rllib/model.py:11-50]()

## Installation Requirements

To use the SMAC RLlib integration, you need to install:

1. SMAC (StarCraft Multi-Agent Challenge)
2. Ray and RLlib: `pip install -U ray[rllib]`
3. TensorFlow (as RLlib examples use TensorFlow models)

Sources: [smac/examples/rllib/README.rst:8-9]()

---

# Page: Examples and Usage

# Examples and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [smac/examples/random_agents.py](smac/examples/random_agents.py)

</details>



This document provides practical examples and tutorials for using the SMAC (StarCraft Multi-Agent Challenge) environment in different scenarios. It covers basic usage with random agents, PettingZoo integration, RLlib integration, and related usage patterns. For detailed information about the core environment, see [Core Environment](#3), and for installation instructions, see [Installation and Setup](#2).

## Basic Usage with Random Agents

The most basic way to use SMAC is with random agents, which is a good starting point to understand the environment interface.

### Environment Initialization and Basic Loop

The following workflow illustrates how to initialize a SMAC environment and run episodes with random agents:

```mermaid
flowchart TD
    subgraph "Environment Setup"
        A["Initialize StarCraft2Env"] --> B["Get environment information"]
        B --> C["Extract n_actions and n_agents"]
    end
    
    subgraph "Episode Loop"
        D["Reset environment"] --> E["Get observations and state"]
        E --> F["Select random actions"]
        F --> G["Execute step"]
        G --> H["Accumulate rewards"]
        H --> I{"Terminated?"}
        I -->|"No"| E
        I -->|"Yes"| J["End episode"]
        J --> K{"More episodes?"}
        K -->|"Yes"| D
        K -->|"No"| L["Close environment"]
    end
    
    C --> D
```

Sources: [smac/examples/random_agents.py:9-41](), [README.md:151-188]()

### Implementation Example

Here's a breakdown of the key steps for using SMAC with random agents:

1. **Initialize the environment** with a specified map
2. **Get environment information** to determine the number of actions and agents
3. **Run episodes** by resetting the environment and executing the action-observation loop

The basic API calls follow this pattern:

| Step | API Call | Description |
|------|----------|-------------|
| Initialize environment | `env = StarCraft2Env(map_name="8m")` | Creates environment with 8 Marines map |
| Get environment info | `env_info = env.get_env_info()` | Retrieves number of actions, agents, etc. |
| Reset environment | `env.reset()` | Starts a new episode |
| Get observations | `obs = env.get_obs()` | Gets agent-specific observations |
| Get global state | `state = env.get_state()` | Gets global state information |
| Get available actions | `avail_actions = env.get_avail_agent_actions(agent_id)` | Gets valid actions for an agent |
| Execute actions | `reward, terminated, _ = env.step(actions)` | Executes actions and returns results |
| Close environment | `env.close()` | Cleans up resources |

Sources: [smac/examples/random_agents.py:9-41](), [README.md:151-188]()

### Agent-Environment Interaction Sequence

The following diagram illustrates the interaction sequence between agents and the SMAC environment:

```mermaid
sequenceDiagram
    participant "Agent(s)" as Agent
    participant "StarCraft2Env" as Env
    participant "SC2 Game" as SC2
    
    Agent->>Env: Initialize(map_name="8m")
    Env->>SC2: Launch StarCraft II
    SC2-->>Env: Connection established
    
    Agent->>Env: reset()
    Env->>SC2: Reset game state
    SC2-->>Env: Initial state
    Env-->>Agent: Initial observations
    
    loop Until terminated
        Agent->>Env: get_obs()
        Env-->>Agent: Current observations
        
        Agent->>Env: get_avail_agent_actions(agent_id)
        Env-->>Agent: Available actions
        
        Agent->>Env: step(actions)
        Env->>SC2: Execute actions
        SC2-->>Env: New state
        Env->>Env: Calculate rewards
        Env-->>Agent: reward, terminated, info
    end
    
    Agent->>Env: close()
    Env->>SC2: Close game instance
```

Sources: [smac/examples/random_agents.py:9-41](), [README.md:151-188]()

## PettingZoo Integration Examples

SMAC provides integration with the PettingZoo multi-agent environment API, which allows SMAC to be used with libraries compatible with the PettingZoo interface.

### PettingZoo Wrapper Architecture

The following diagram illustrates how SMAC integrates with the PettingZoo API:

```mermaid
flowchart TD
    subgraph "SMAC Core"
        SC2Env["StarCraft2Env"]
    end
    
    subgraph "PettingZoo Integration"
        PZWrapper["StarCraft2PZEnv"]
        PZAPI["PettingZoo API"]
    end
    
    subgraph "User Code"
        PZAgents["PettingZoo-compatible Agents"]
    end
    
    SC2Env --> PZWrapper
    PZWrapper --> PZAPI
    PZAPI --> PZAgents
```

Sources: [README.md:195-197]()

### Using SMAC with PettingZoo

The PettingZoo integration allows you to:

1. Use the standardized PettingZoo API with SMAC environments
2. Leverage PettingZoo-compatible reinforcement learning libraries
3. Use PyGame-based environment rendering for visualization

To use SMAC with PettingZoo:

1. Import the `StarCraft2PZEnv` wrapper
2. Create an environment using the PettingZoo API
3. Interact with the environment using the PettingZoo interface

The workflow typically follows the AEC (Agent-Environment Cycle) pattern used by PettingZoo, where agents take turns interacting with the environment.

Sources: [README.md:195-197]()

## RLlib Integration Examples

SMAC provides integration with RLlib, a scalable reinforcement learning library that includes implementations of algorithms like PPO and IMPALA.

### RLlib Integration Architecture

The following diagram illustrates how SMAC integrates with RLlib:

```mermaid
flowchart TD
    subgraph "SMAC Core"
        SC2Env["StarCraft2Env"]
    end
    
    subgraph "RLlib Integration"
        RLWrapper["RLlibStarCraft2Env"]
        MaskedModel["MaskedActionsModel"]
    end
    
    subgraph "RLlib Algorithms"
        QMIX["QMIX Algorithm"]
        PPO["PPO Algorithm"]
        IMPALA["IMPALA Algorithm"]
    end
    
    SC2Env --> RLWrapper
    RLWrapper --> MaskedModel
    MaskedModel --> QMIX
    MaskedModel --> PPO
    MaskedModel --> IMPALA
```

Sources: [README.md:191-193]()

### Using SMAC with RLlib

The RLlib integration allows you to:

1. Use scalable RL algorithms with SMAC environments
2. Leverage distributed training capabilities
3. Use RLlib's built-in logging and visualization tools

The typical workflow for using SMAC with RLlib involves:

1. Creating an RLlib-compatible environment from SMAC
2. Configuring an RLlib algorithm like PPO or QMIX
3. Training the algorithm on the SMAC environment
4. Evaluating and testing the trained policy

RLlib integration is particularly useful for multi-agent algorithms like QMIX which are specifically designed for cooperative multi-agent scenarios like those in SMAC.

Sources: [README.md:191-193]()

## Saving and Watching Replays

SMAC allows you to save and watch replays of episodes, which is useful for debugging and visualizing agent behavior. For detailed information on this topic, see [Saving and Watching Replays](#7).

### Saving Replays Basic Workflow

```mermaid
flowchart TD
    A["Initialize StarCraft2Env"] --> B["Run episodes"]
    B --> C["Call env.save_replay()"]
    C --> D["Replay saved to SC2 Replays directory"]
    D --> E["Watch replay using SC2 client<br>or pysc2.bin.play"]
```

Sources: [README.md:95-117]()

## Putting It All Together

The following diagram shows the relationships between different usage patterns and integrations in SMAC:

```mermaid
flowchart TD
    subgraph "Core SMAC"
        SC2Env["StarCraft2Env"]
        RandomAgents["Random Agents Example"]
    end
    
    subgraph "Framework Integrations"
        PZ["PettingZoo Integration<br>StarCraft2PZEnv"]
        RL["RLlib Integration<br>RLlibStarCraft2Env"]
    end
    
    subgraph "External Frameworks"
        PyMARL["PyMARL<br>QMIX, COMA, etc."]
        OtherRL["Other RL Libraries"]
    end
    
    SC2Env --> RandomAgents
    SC2Env --> PZ
    SC2Env --> RL
    SC2Env --> PyMARL
    PZ --> OtherRL
    RL --> OtherRL
```

Sources: [README.md:17-19](), [README.md:146-149](), [README.md:191-197]()

## Summary of Key API Methods

The following table summarizes the key API methods available in SMAC:

| Method | Description | Usage |
|--------|-------------|-------|
| `StarCraft2Env(map_name)` | Initialize environment | Create a new SMAC environment with specified map |
| `env.reset()` | Reset environment | Start a new episode |
| `env.get_obs()` | Get observations | Retrieve agent-specific observations |
| `env.get_state()` | Get global state | Retrieve global state information |
| `env.get_avail_agent_actions(agent_id)` | Get available actions | Get valid actions for a specific agent |
| `env.step(actions)` | Execute actions | Take actions and get rewards, termination status |
| `env.close()` | Close environment | Clean up resources |
| `env.save_replay()` | Save replay | Save a replay of the current episode |
| `env.render()` | Render environment | Visualize the current environment state |

Sources: [smac/examples/random_agents.py:9-41](), [README.md:151-188]()

---

# Page: Basic Usage with Random Agents

# Basic Usage with Random Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [smac/examples/random_agents.py](smac/examples/random_agents.py)

</details>



This wiki page demonstrates how to use the SMAC environment with random agents. Random agents select actions randomly from the available action space and serve as a simple baseline for testing the environment. This guide covers setting up the SMAC environment, understanding its interface, and running random agents through multiple episodes.

For more advanced usage with reinforcement learning frameworks, see [PettingZoo Examples](#6.2) or [RLlib Examples](#6.3).

## Overview of Random Agents in SMAC

SMAC provides a simple example of random agents in the codebase that demonstrates the basic interaction pattern with the environment. The following diagram illustrates the workflow of running random agents in SMAC:

```mermaid
flowchart TD
    subgraph "Initialization Phase"
        A["Create StarCraft2Env instance"] --> B["Get environment info (n_actions, n_agents)"]
    end
    
    subgraph "Episode Loop"
        C["env.reset()"] --> D["terminated = False"]
        D --> E["episode_reward = 0"]
        E --> F["While not terminated"]
    end
    
    subgraph "Step Loop"
        F --> G["env.get_obs() & env.get_state()"]
        G --> H["For each agent_id in range(n_agents)"]
        H --> I["env.get_avail_agent_actions(agent_id)"]
        I --> J["np.nonzero(avail_actions)[0]"]
        J --> K["np.random.choice(avail_actions_ind)"]
        K --> L["Collect actions for all agents"]
        L --> M["env.step(actions)"]
        M --> N["episode_reward += reward"]
        N --> O{"terminated?"}
        O -->|"No"| G
        O -->|"Yes"| P["Print episode reward"]
    end
    
    B --> C
    P --> Q{"More episodes?"}
    Q -->|"Yes"| C
    Q -->|"No"| R["env.close()"]
```

Sources: [smac/examples/random_agents.py:9-40]()

## Basic Usage Example

The following sections break down the implementation of random agents with SMAC step by step.

### Setting Up the Environment

First, import the necessary modules and create a StarCraft2Env instance with a specific map:

```python
from smac.env import StarCraft2Env
import numpy as np

env = StarCraft2Env(map_name="8m")
```

The `map_name` parameter specifies which SMAC scenario to use. In this case, "8m" represents a scenario with 8 Marines versus 8 Marines.

Sources: [smac/examples/random_agents.py:1-10]()

### Getting Environment Information

After creating the environment, retrieve important information about it:

```python
env_info = env.get_env_info()

n_actions = env_info["n_actions"]  # Number of actions available
n_agents = env_info["n_agents"]    # Number of agents to control
```

The `env_info` dictionary contains essential information about the environment, including the number of actions available to each agent and the number of agents to control.

Sources: [smac/examples/random_agents.py:11-14]()

### Environment Interaction Cycle

The following sequence diagram illustrates the interaction between user code and the SMAC environment during the execution of random agents:

```mermaid
sequenceDiagram
    participant UC as "User Code"
    participant SC2E as "StarCraft2Env"
    participant SC2 as "StarCraft II Game"
    
    UC->>SC2E: env = StarCraft2Env(map_name="8m")
    SC2E->>SC2: Initialize SC2 process
    SC2-->>SC2E: SC2 ready
    
    UC->>SC2E: env_info = get_env_info()
    SC2E-->>UC: {n_actions, n_agents, ...}
    
    loop For each episode
        UC->>SC2E: env.reset()
        SC2E->>SC2: Reset game state
        SC2-->>SC2E: Initial state
        SC2E-->>UC: Initial observation
        
        loop Until terminated
            UC->>SC2E: obs = env.get_obs()
            SC2E-->>UC: Agents' observations
            
            UC->>SC2E: state = env.get_state()
            SC2E-->>UC: Global state
            
            loop For each agent
                UC->>SC2E: avail_actions = env.get_avail_agent_actions(agent_id)
                SC2E-->>UC: Available actions for agent
                
                Note over UC: Select random action
            end
            
            UC->>SC2E: reward, terminated, _ = env.step(actions)
            SC2E->>SC2: Execute actions
            SC2-->>SC2E: New state
            SC2E-->>UC: reward, terminated, info
        end
    end
    
    UC->>SC2E: env.close()
    SC2E->>SC2: Close SC2 process
```

Sources: [smac/examples/random_agents.py:16-40]()

### Running Episodes with Random Agents

The main loop for running multiple episodes with random agents:

```python
n_episodes = 10

for e in range(n_episodes):
    env.reset()
    terminated = False
    episode_reward = 0

    while not terminated:
        obs = env.get_obs()
        state = env.get_state()
        # env.render()  # Uncomment for rendering

        actions = []
        for agent_id in range(n_agents):
            avail_actions = env.get_avail_agent_actions(agent_id)
            avail_actions_ind = np.nonzero(avail_actions)[0]
            action = np.random.choice(avail_actions_ind)
            actions.append(action)

        reward, terminated, _ = env.step(actions)
        episode_reward += reward

    print("Total reward in episode {} = {}".format(e, episode_reward))

env.close()
```

This loop:
1. Runs 10 episodes
2. For each episode:
   - Resets the environment
   - Collects observations and state information
   - Selects random actions for each agent from their available actions
   - Steps the environment with those actions
   - Accumulates rewards
   - Checks for termination
3. Closes the environment when done

Sources: [smac/examples/random_agents.py:16-40](), [README.md:146-189]()

## Action Selection Process

The following diagram illustrates how actions are selected for each agent in the random agent implementation:

```mermaid
flowchart TD
    subgraph "Action Selection for Each Agent"
        A["Available Actions Mask"] --> B["get_avail_agent_actions(agent_id)"]
        B --> C["Binary Mask (e.g., [1,1,0,1,0,0,1])"]
        C --> D["np.nonzero(avail_actions)[0]"]
        D --> E["Valid Action Indices (e.g., [0,1,3,6])"]
        E --> F["np.random.choice(avail_actions_ind)"]
        F --> G["Selected Random Action"]
    end
```

Sources: [smac/examples/random_agents.py:28-33]()

The `avail_actions` returned by `get_avail_agent_actions(agent_id)` is a binary mask indicating which actions are available to the agent. The `np.nonzero(avail_actions)[0]` call converts this binary mask into a list of valid action indices. A random action is then selected from these valid actions using `np.random.choice()`.

## Code Structure and Entities

The SMAC environment follows a typical reinforcement learning interface with the following key components:

```mermaid
classDiagram
    class MultiAgentEnv {
        <<abstract>>
        +reset() Array
        +step(actions) Tuple[float,bool,dict]
        +get_obs() List[Array]
        +get_state() Array
        +get_avail_actions() List[Array]
        +close() None
    }
    
    class StarCraft2Env {
        -_episode_count int
        -_episode_steps int
        -_total_steps int
        -n_agents int
        -n_enemies int
        -map_name string
        +reset() Array
        +step(actions) Tuple[float,bool,dict]
        +get_obs() List[Array]
        +get_state() Array
        +get_avail_agent_actions(agent_id) Array
        +close() None
        +get_env_info() dict
    }
    
    MultiAgentEnv <|-- StarCraft2Env
```

Sources: [README.md:10-15]()

## Visualization

SMAC provides a rendering capability to visualize the agents' behavior. To enable rendering, uncomment the `env.render()` line in the code:

```python
# env.render()  # Uncomment for rendering
```

Note that rendering can slow down execution, so it's typically disabled during training and only used for debugging or demonstration purposes.

Sources: [smac/examples/random_agents.py:26]()

## Key Environment Methods

The following table summarizes the key methods of the StarCraft2Env class used in the random agents example:

| Method | Description | Return Type |
|--------|-------------|-------------|
| `reset()` | Resets the environment to the start of a new episode | Initial observations |
| `get_obs()` | Returns the current observations for all agents | List of observation arrays |
| `get_state()` | Returns the global state representation | State array |
| `get_avail_agent_actions(agent_id)` | Returns a binary mask of available actions for a specific agent | Binary array |
| `step(actions)` | Executes actions for all agents | Tuple of (reward, terminated, info) |
| `close()` | Closes the environment and releases resources | None |
| `get_env_info()` | Returns information about the environment | Dictionary |

Sources: [smac/examples/random_agents.py:19-38]()

## Next Steps

After understanding how to use SMAC with random agents, you may want to:

1. Try different maps by changing the `map_name` parameter
2. Implement more sophisticated agents using reinforcement learning algorithms
3. Explore the integration with popular RL frameworks:
   - For PettingZoo integration, see [PettingZoo Examples](#6.2)
   - For RLlib integration, see [RLlib Examples](#6.3)
4. Save and watch replays to better understand agent behavior, see [Saving and Watching Replays](#7)

Sources: [README.md:191-197]()

---

# Page: PettingZoo Examples

# PettingZoo Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smac/examples/pettingzoo/README.rst](smac/examples/pettingzoo/README.rst)
- [smac/examples/pettingzoo/__init__.py](smac/examples/pettingzoo/__init__.py)
- [smac/examples/pettingzoo/pettingzoo_demo.py](smac/examples/pettingzoo/pettingzoo_demo.py)

</details>



## Purpose and Scope

This page provides detailed examples and guidance on how to use SMAC environments with the PettingZoo multi-agent reinforcement learning API. These examples demonstrate how to initialize and interact with StarCraft II environments through PettingZoo's standardized interface, enabling seamless integration with PettingZoo-compatible algorithms and tools. For information about the PettingZoo integration architecture itself, see [PettingZoo Integration](#5.1). For examples using other frameworks, see [Basic Usage with Random Agents](#6.1) and [RLlib Examples](#6.3).

## PettingZoo API Overview

The SMAC PettingZoo integration provides two interface styles for working with StarCraft II environments:

1. **Agent Environment Cycle (AEC)** - Sequential interaction where agents take turns
2. **Parallel** - Simultaneous interaction where all agents act at once

```mermaid
flowchart LR
    subgraph "SMAC Core"
        SC2Env["StarCraft2Env"]
    end
    
    subgraph "PettingZoo Integration"
        PZ["StarCraft2PZEnv"]
        AEC["AEC Interface\nenv()"]
        Parallel["Parallel Interface\nparallel_env()"]
        
        PZ --> AEC
        PZ --> Parallel
    end
    
    SC2Env --> PZ
    
    subgraph "Agent Implementation"
        RandomAgent["Random Agent"]
        CustomAgent["Custom Agent"]
    end
    
    AEC --> RandomAgent
    Parallel --> CustomAgent
```

Sources: [smac/examples/pettingzoo/README.rst:11-23]()

## Environment Initialization

There are two ways to initialize a SMAC environment with the PettingZoo API:

### AEC Environment

The Agent Environment Cycle (AEC) model allows agents to act sequentially in a turn-based fashion:

```python
from smac.env.pettingzoo import StarCraft2PZEnv

# Create an AEC environment
env = StarCraft2PZEnv.env()
```

### Parallel Environment

The Parallel interface allows for simultaneous agent actions, which is more efficient and matches SMAC's native semantics:

```python
from smac.env.pettingzoo import StarCraft2PZEnv

# Create a parallel environment
env = StarCraft2PZEnv.parallel_env()
```

Sources: [smac/examples/pettingzoo/README.rst:11-23]()

## Example: Random Agent with AEC Interface

The following flowchart illustrates the interaction between a random agent and the PettingZoo AEC environment:

```mermaid
sequenceDiagram
    participant A as Agent
    participant E as StarCraft2PZEnv (AEC)
    participant S as SMAC Core
    
    A->>E: env.reset()
    E->>S: Reset environment
    S-->>E: Initial state
    
    loop For each agent in env.agent_iter()
        E->>A: env.last() → obs, reward, terms, truncs
        
        alt If terminated or truncated
            A->>E: action = None
        else If action mask available
            A->>A: Choose random valid action
            A->>E: env.step(action)
        else
            A->>A: Sample random action
            A->>E: env.step(action)
        end
        
        E->>S: Execute action
        S-->>E: New state, reward
    end
    
    A->>E: env.close()
```

Sources: [smac/examples/pettingzoo/pettingzoo_demo.py:10-44]()

### Complete Code Walkthrough

The [smac/examples/pettingzoo/pettingzoo_demo.py]() example demonstrates how to use the PettingZoo AEC interface with random agents:

1. **Initialization**: First, the environment is created using the AEC interface.
   ```python
   env = StarCraft2PZEnv.env()
   ```

2. **Episode Loop**: The code runs for a specified number of episodes.
   ```python
   episodes = 10
   ```

3. **Agent Iteration**: For each episode, the environment is reset and each agent takes turns.
   ```python
   env.reset()
   for agent in env.agent_iter():
       # Agent interaction code here
   ```

4. **Observation and Action Selection**: Each agent receives observations and selects actions.
   ```python
   # Get latest observation, reward and done status
   obs, reward, terms, truncs, _ = env.last()
   
   # Choose action based on observation
   if terms or truncs:
       action = None
   elif isinstance(obs, dict) and "action_mask" in obs:
       action = random.choice(np.flatnonzero(obs["action_mask"]))
   else:
       action = env.action_spaces[agent].sample()
   
   # Execute the action
   env.step(action)
   ```

5. **Visualization**: The environment is rendered at each step.
   ```python
   env.render()
   ```

6. **Cleanup**: Finally, the environment is closed.
   ```python
   env.close()
   ```

Sources: [smac/examples/pettingzoo/pettingzoo_demo.py:10-44]()

## Environment Components and Data Flow

Below is a detailed representation of the data flow when using the PettingZoo interface with SMAC:

```mermaid
graph TD
    subgraph "PettingZoo Interface"
        Reset["env.reset()"]
        AgentIter["env.agent_iter()"]
        Last["env.last()"]
        Step["env.step(action)"]
        Render["env.render()"]
        Close["env.close()"]
    end
    
    subgraph "Data Structures"
        ObsDict["Observation Dictionary\n- Agent observations\n- Action masks"]
        Reward["Reward\n(float value)"]
        Terminal["Terminal Flags\n- terms: Terminated\n- truncs: Truncated"]
        ActionSpace["Action Spaces\n(per agent)"]
    end
    
    subgraph "StarCraft2PZEnv"
        PZEnv["StarCraft2PZEnv\n- Converts between PettingZoo\nand SMAC formats"]
    end
    
    subgraph "SMAC Core"
        SC2Env["StarCraft2Env\n- Interacts with SC2\n- Processes game state"]
    end
    
    Reset --> PZEnv
    PZEnv --> SC2Env
    AgentIter --> PZEnv
    Last --> ObsDict
    Last --> Reward
    Last --> Terminal
    ObsDict --> Step
    ActionSpace --> Step
    Step --> PZEnv
    PZEnv --> SC2Env
    Render --> SC2Env
    Close --> SC2Env
```

Sources: [smac/examples/pettingzoo/pettingzoo_demo.py:10-44]()

## Action Masking with PettingZoo

One of the key features of the PettingZoo integration is the support for action masking, which helps agents avoid selecting invalid actions:

```mermaid
flowchart TD
    subgraph "StarCraft2Env"
        GetAvail["get_avail_actions()"]
        ActionMask["Action Masks\n(binary arrays)"]
    end
    
    subgraph "StarCraft2PZEnv"
        PZObs["Observation Processing"]
    end
    
    subgraph "Agent Decision"
        OBS["Observation Dict\n{action_mask, ...}"]
        ValidActions["Extract Valid Actions\nnp.flatnonzero(mask)"]
        ChooseAction["Choose Random Action\nfrom Valid Set"]
    end
    
    GetAvail --> ActionMask
    ActionMask --> PZObs
    PZObs --> OBS
    OBS --> ValidActions
    ValidActions --> ChooseAction
```

Sources: [smac/examples/pettingzoo/pettingzoo_demo.py:30-33]()

## Typical PettingZoo Usage Pattern

Below is a table summarizing the typical pattern for interacting with SMAC through the PettingZoo interface:

| Step | AEC Interface | Parallel Interface |
|------|--------------|-------------------|
| 1. Initialize | `env = StarCraft2PZEnv.env()` | `env = StarCraft2PZEnv.parallel_env()` |
| 2. Reset | `env.reset()` | `observations = env.reset()` |
| 3. Get observations | `obs, reward, terms, truncs, _ = env.last()` | Access from `observations` dict |
| 4. Select actions | Process one agent at a time | Create dictionary of all agent actions |
| 5. Execute actions | `env.step(action)` | `observations, rewards, terms, truncs, _ = env.step(actions_dict)` |
| 6. Iterate agents | `for agent in env.agent_iter()` | Not needed, all agents act simultaneously |
| 7. Close | `env.close()` | `env.close()` |

Sources: [smac/examples/pettingzoo/README.rst:11-23](), [smac/examples/pettingzoo/pettingzoo_demo.py:10-44]()

## Observation Structure

The PettingZoo integration provides observations with the following components:

- **Action Mask**: Binary array indicating which actions are valid
- **Agent Observations**: Features such as:
  - Unit information (distance, health, shields)
  - Terrain features
  - Last actions
  - Team information

The exact observation structure depends on the specific SMAC scenario and configuration.

Sources: [smac/examples/pettingzoo/pettingzoo_demo.py:30-33]()

## Conclusion

The PettingZoo integration provides a standardized interface for working with SMAC environments, supporting both sequential (AEC) and simultaneous (Parallel) agent interaction paradigms. This integration enables researchers to easily combine SMAC with the broader ecosystem of multi-agent reinforcement learning algorithms and tools that support the PettingZoo API.

For more advanced usage beyond the random agent example, you can build more sophisticated agents that leverage the PettingZoo interface while incorporating learning algorithms. See [RLlib Examples](#6.3) for examples of combining SMAC with learning frameworks.

---

# Page: RLlib Examples

# RLlib Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smac/examples/rllib/README.rst](smac/examples/rllib/README.rst)
- [smac/examples/rllib/__init__.py](smac/examples/rllib/__init__.py)
- [smac/examples/rllib/env.py](smac/examples/rllib/env.py)
- [smac/examples/rllib/model.py](smac/examples/rllib/model.py)
- [smac/examples/rllib/run_ppo.py](smac/examples/rllib/run_ppo.py)
- [smac/examples/rllib/run_qmix.py](smac/examples/rllib/run_qmix.py)

</details>



This page documents the RLlib integration examples for the SMAC (StarCraft Multi-Agent Challenge) environment. It covers how to use SMAC with RLlib's reinforcement learning algorithms, specifically focusing on PPO (Proximal Policy Optimization) and QMIX implementations. For details about the RLlib integration architecture itself, see [RLlib Integration](#5.2).

## Overview of RLlib Integration Examples

The SMAC repository provides example implementations demonstrating how to use SMAC environments with RLlib. These examples showcase two different approaches to multi-agent reinforcement learning:

1. **Independent PPO policies** - Each agent is controlled by an independent PPO policy (with shared weights)
2. **QMIX policy** - Agents are controlled by a centralized QMIX policy (centralized training with decentralized execution)

The following diagram illustrates how the RLlib examples fit into the overall system architecture:

```mermaid
flowchart TD
    subgraph "SMAC Core"
        SC2Env["StarCraft2Env"]
    end
    
    subgraph "RLlib Integration"
        RLlibSC2Env["RLlibStarCraft2Env"]
        MaskedModel["MaskedActionsModel"]
        SC2Env --> RLlibSC2Env
        RLlibSC2Env --> MaskedModel
    end
    
    subgraph "Example Applications"
        PPOExample["run_ppo.py\n(Independent Policies)"]
        QMIXExample["run_qmix.py\n(Centralized Training)"]
        RLlibSC2Env --> PPOExample
        RLlibSC2Env --> QMIXExample
        MaskedModel --> PPOExample
    end
```

Sources: [smac/examples/rllib/env.py](), [smac/examples/rllib/model.py](), [smac/examples/rllib/run_ppo.py](), [smac/examples/rllib/run_qmix.py]()

## Key Components

The RLlib examples rely on two key components:

### RLlibStarCraft2Env

The `RLlibStarCraft2Env` class wraps the core SMAC environment to make it compatible with RLlib's multi-agent interface:

```mermaid
classDiagram
    class RLlibStarCraft2Env {
        -_env: StarCraft2Env
        -_ready_agents: list
        +observation_space: Dict
        +action_space: Discrete
        +reset()
        +step(action_dict)
        +close()
        +seed(seed)
    }
    
    class StarCraft2Env {
        +reset()
        +step(actions)
        +get_obs()
        +get_avail_agent_actions()
    }
    
    RLlibStarCraft2Env --> StarCraft2Env : wraps
```

Sources: [smac/examples/rllib/env.py:16-116]()

Key features of the `RLlibStarCraft2Env`:

1. Wraps the SMAC `StarCraft2Env` to make it compatible with RLlib's `MultiAgentEnv` interface
2. Defines observation and action spaces for RLlib:
   - Observation space is a Dict containing the actual observations and an action mask
   - Action space is a Discrete space based on the total number of possible actions
3. Handles the conversion between SMAC and RLlib's data formats in the `reset()` and `step()` methods

### MaskedActionsModel

The `MaskedActionsModel` class is a custom RLlib model that handles action masking:

```mermaid
classDiagram
    class MaskedActionsModel {
        +_build_layers_v2(input_dict, num_outputs, options)
    }
    
    class Model {
        <<RLlib>>
    }
    
    Model <|-- MaskedActionsModel
```

Sources: [smac/examples/rllib/model.py:11-50]()

Key features of the `MaskedActionsModel`:

1. Extends RLlib's `Model` class to handle masked actions
2. Processes the action mask from the observation dictionary
3. Creates a neural network for action selection
4. Masks invalid actions by setting their logits to a very low value (effectively negative infinity)

## RLlib Example Applications

### PPO Example (Independent Policies)

The PPO example demonstrates how to use SMAC with RLlib's PPO algorithm. In this setup, each agent is controlled by an independent PPO policy, but all policies share weights.

```mermaid
sequenceDiagram
    participant Agent1 as "Agent 1"
    participant Agent2 as "Agent 2"
    participant PPOPolicy as "Shared PPO Policy"
    participant MaskedModel as "MaskedActionsModel"
    participant Env as "RLlibStarCraft2Env"
    
    Env->>Agent1: observations[1], action_mask[1]
    Env->>Agent2: observations[2], action_mask[2]
    
    Agent1->>PPOPolicy: observations[1], action_mask[1]
    PPOPolicy->>MaskedModel: process observations
    MaskedModel->>PPOPolicy: masked action logits
    PPOPolicy->>Agent1: action[1]
    
    Agent2->>PPOPolicy: observations[2], action_mask[2]
    PPOPolicy->>MaskedModel: process observations
    MaskedModel->>PPOPolicy: masked action logits
    PPOPolicy->>Agent2: action[2]
    
    Agent1->>Env: action[1]
    Agent2->>Env: action[2]
```

Sources: [smac/examples/rllib/run_ppo.py:1-56](), [smac/examples/rllib/model.py:11-50]()

Key configuration options in the PPO example:

| Parameter | Description |
|-----------|-------------|
| `num_workers` | Number of parallel workers for data collection |
| `observation_filter` | Set to "NoFilter" to preserve action masks |
| `vf_share_layers` | Whether value function shares neural network layers with policy |
| `map_name` | The SMAC map to use (e.g., "8m") |

### QMIX Example (Centralized Training)

The QMIX example shows how to use SMAC with RLlib's QMIX algorithm. QMIX is specifically designed for multi-agent RL with centralized training and decentralized execution.

```mermaid
flowchart TD
    subgraph "Environment Setup"
        EnvCreator["env_creator(smac_args)"]
        RLlibEnv["RLlibStarCraft2Env"]
        Grouping["Agent Grouping\n(all agents in one group)"]
        
        EnvCreator --> RLlibEnv
        RLlibEnv --> Grouping
    end
    
    subgraph "QMIX Training"
        QMIX["QMIX Algorithm"]
        CentralQ["Centralized Q-Network"]
        Mixing["Mixing Network"]
        
        QMIX --> CentralQ
        CentralQ --> Mixing
    end
    
    Grouping --> QMIX
```

Sources: [smac/examples/rllib/run_qmix.py:1-59]()

Key features of the QMIX example:

1. Creates a custom environment factory that groups all agents together
2. Uses RLlib's QMIX implementation for centralized training
3. All agents are treated as homogeneous and controlled by a single QMIX policy
4. The environment is wrapped with `with_agent_groups()` to create the proper observation and action spaces for QMIX

## Running the Examples

To run these examples, you need to have RLlib installed along with TensorFlow. The examples can be run with the following commands:

For PPO:
```
python -m smac.examples.rllib.run_ppo --map-name=8m --num-workers=2 --num-iters=100
```

For QMIX:
```
python -m smac.examples.rllib.run_qmix --map-name=8m --num-workers=2 --num-iters=100
```

The examples provide several command-line arguments:

| Argument | Description | Default |
|----------|-------------|---------|
| `--num-iters` | Number of training iterations | 100 |
| `--num-workers` | Number of parallel workers | 2 |
| `--map-name` | SMAC map to use | "8m" |

Sources: [smac/examples/rllib/README.rst:1-15](), [smac/examples/rllib/run_ppo.py:23-28](), [smac/examples/rllib/run_qmix.py:22-26]()

## Summary of Components and Their Interactions

The following diagram summarizes the key components in the RLlib examples and how they interact:

```mermaid
flowchart TD
    subgraph "Core Classes"
        RLlibEnv["RLlibStarCraft2Env"]
        MaskedModel["MaskedActionsModel"]
    end
    
    subgraph "Examples"
        PPORunner["run_ppo.py"]
        QMIXRunner["run_qmix.py"]
    end
    
    subgraph "Algorithms"
        PPO["PPO (Independent Policies)"]
        QMIX["QMIX (Centralized Training)"]
    end
    
    RLlibEnv --> PPORunner
    RLlibEnv --> QMIXRunner
    MaskedModel --> PPORunner
    
    PPORunner --> PPO
    QMIXRunner --> QMIX
```

Sources: [smac/examples/rllib/__init__.py:1-4](), [smac/examples/rllib/env.py:16-116](), [smac/examples/rllib/model.py:11-50](), [smac/examples/rllib/run_ppo.py:1-56](), [smac/examples/rllib/run_qmix.py:1-59]()

The RLlib examples demonstrate two different approaches to multi-agent reinforcement learning with SMAC, providing a foundation for users to build more complex solutions. The examples use the `RLlibStarCraft2Env` wrapper and, in the case of PPO, the `MaskedActionsModel` to properly handle the SMAC action space.

---

# Page: Saving and Watching Replays

# Saving and Watching Replays

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [smac/env/starcraft2/starcraft2.py](smac/env/starcraft2/starcraft2.py)

</details>



This page explains how to save and watch replays of SMAC episodes. Replays allow you to review agent behaviors, analyze strategies, and visually assess performance. For information about rendering the environment during training, see [Rendering](#3.4).

## Overview of SMAC Replay System

SMAC leverages StarCraft II's built-in replay functionality to record and save gameplay episodes. The replay system captures all unit actions and game states, allowing comprehensive post-analysis of agent behaviors and battle outcomes.

```mermaid
flowchart TD
    subgraph "SMAC Replay System"
        env["StarCraft2Env"]
        sc2proc["SC2Process"]
        controller["SC2 Controller"]
        replay_func["save_replay() method"]
        replay_file["SC2Replay file"]
        
        env --> controller
        controller --> sc2proc
        env --> replay_func
        replay_func --> controller
        controller --> replay_file
    end
    
    subgraph "Playback Options"
        sc2client["StarCraft II Client"]
        pysc2play["pysc2.bin.play"]
        
        replay_file --> sc2client
        replay_file --> pysc2play
    end
```

Sources: [smac/env/starcraft2/starcraft2.py:863-872]()

## Saving Replays

There are two primary ways to save replays in SMAC:

### 1. Direct API Call

The simplest approach is to call the `save_replay()` method of the `StarCraft2Env` class directly:

```python
env = StarCraft2Env(map_name="8m", replay_dir="my_replays", replay_prefix="example_")
# Run your episode(s)
env.save_replay()
```

This will save a replay file containing all episodes since the StarCraft II client was launched.

Key parameters when initializing the environment:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `replay_dir` | Directory to save replay files | `""` (StarCraft II's Replays directory) |
| `replay_prefix` | Prefix for replay filenames | `""` (Uses map name) |

The `save_replay()` method calls the internal StarCraft II API to save the replay and logs the path where the replay was saved.

```mermaid
sequenceDiagram
    participant Agent
    participant StarCraft2Env
    participant SC2Controller
    participant FileSystem
    
    Agent->>StarCraft2Env: Initialize(replay_dir, replay_prefix)
    Agent->>StarCraft2Env: reset()
    loop Episode
        Agent->>StarCraft2Env: step(actions)
    end
    Agent->>StarCraft2Env: save_replay()
    StarCraft2Env->>SC2Controller: save_replay()
    SC2Controller->>StarCraft2Env: replay_data
    StarCraft2Env->>FileSystem: Write replay to file
    StarCraft2Env->>Agent: Log "Replay saved at: [path]"
```

Sources: [smac/env/starcraft2/starcraft2.py:863-872]()

### 2. Using PyMARL

If you're using the PyMARL framework, you can save replays by following these steps:

1. **Save model checkpoints** during training by setting:
   ```
   save_model = True
   save_model_interval = [frequency]
   ```

2. **Load trained models** and generate replays:
   ```
   save_replay = True
   checkpoint_path = [path_to_checkpoint]
   ```

When `save_replay=True`, PyMARL will automatically save replay files for `test_nepisode` episodes when in test mode.

Sources: [README.md:96-103]()

## Watching Replays

Once you've saved a replay file, there are multiple ways to watch it:

### 1. Using StarCraft II Client

The most straightforward method is to open the replay directly in the StarCraft II client:

- **On Windows/MacOS**: Simply double-click the `.SC2Replay` file
- **On Linux**: Use Wine to run the StarCraft II client and open the replay

### 2. Using PySC2

PySC2 provides a command-line tool for watching replays:

```bash
python -m pysc2.bin.play --norender --replay <path-to-replay>
```

This works for any replay as long as the map can be found by the game.

Sources: [README.md:107-119]()

## Technical Implementation

The `save_replay()` method in `StarCraft2Env` is implemented as follows:

```mermaid
classDiagram
    class StarCraft2Env {
        -_run_config
        -_controller
        -replay_dir
        -replay_prefix
        -map_name
        +save_replay()
    }
    
    class RunConfig {
        +save_replay(replay_data, replay_dir, prefix)
    }
    
    class Controller {
        +save_replay()
    }
    
    StarCraft2Env --> RunConfig: uses
    StarCraft2Env --> Controller: calls
    Controller --> RunConfig: provides replay data
```

The implementation works by:

1. Getting the replay data from the SC2 controller
2. Using the run_config to save the replay with the appropriate prefix and in the specified directory
3. Logging a message with the path where the replay was saved

The replay file includes all actions and states since the StarCraft II client was launched, which might include multiple episodes.

Sources: [smac/env/starcraft2/starcraft2.py:863-872]()

## Best Practices and Tips

- **Linux Users**: Use Wine to run the StarCraft II client for watching replays
- **Naming Convention**: Use meaningful prefixes for replay files to organize them by scenario, algorithm, or performance
- **Disk Space**: Be mindful that replay files can become large, especially for longer episodes
- **Replay Analysis**: Use replays to:
  - Debug agent behavior
  - Visualize learned policies
  - Compare performance across different algorithms
  - Demonstrate results
- **Save Representative Replays**: Consider saving replays at different stages of training to visualize learning progress

## Common Issues

- **Missing Maps**: Ensure that the map used in the replay is available in your StarCraft II installation
- **Version Compatibility**: StarCraft II replays are typically only compatible with the same version of the game they were recorded with
- **Failed Replay Saving**: Ensure you have proper write permissions to the replay directory

## Platform-Specific Notes

### Linux

On Linux, saving replays works the same as other platforms, but watching them requires Wine:

1. Install Wine
2. Run the StarCraft II client through Wine
3. Open the replay file

### MacOS/Windows

Replays can be directly opened by double-clicking the `.SC2Replay` file, which will launch the StarCraft II client and load the replay.

Sources: [README.md:105-106]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smac/__init__.py](smac/__init__.py)
- [smac/bin/__init__.py](smac/bin/__init__.py)
- [smac/env/__init__.py](smac/env/__init__.py)
- [smac/env/starcraft2/starcraft2.py](smac/env/starcraft2/starcraft2.py)

</details>



## Purpose and Scope

This API reference provides comprehensive documentation for the SMAC (StarCraft Multi-Agent Challenge) programming interface. It covers the core environment classes, their methods, and integration with reinforcement learning frameworks. This page focuses on the technical details of the API for developers who want to use or extend SMAC.

For information about installation and setup, see [Installation and Setup](#2). For detailed explanation of the core environment, see [Core Environment](#3).

## Core API Components

```mermaid
classDiagram
    class MultiAgentEnv {
        <<abstract>>
        +step(actions)
        +reset()
        +get_obs()
        +get_state()
        +get_avail_actions()
        +close()
    }
    
    class StarCraft2Env {
        -env: SC2Process
        -agents: dict
        -enemies: dict
        +reset()
        +step(actions)
        +get_obs()
        +get_state()
        +get_avail_actions()
        +close()
        +init_units()
        +update_units()
        +reward_battle()
        +save_replay()
    }
    
    MultiAgentEnv <|-- StarCraft2Env
```

Sources: [smac/env/__init__.py:1-9](), [smac/env/starcraft2/starcraft2.py:61-1566]()

### MultiAgentEnv

`MultiAgentEnv` is an abstract base class that defines the interface for multi-agent environments in SMAC. It provides the core methods that any multi-agent environment should implement.

#### Key Methods

| Method | Description |
|--------|-------------|
| `step(actions)` | Execute actions and return reward, done state, and info |
| `reset()` | Reset the environment to initial state and return observations and state |
| `get_obs()` | Return current observations for all agents |
| `get_state()` | Return global state information |
| `get_avail_actions()` | Return the actions available to each agent |
| `close()` | Close the environment and release resources |

Sources: [smac/env/__init__.py:5]()

### StarCraft2Env

`StarCraft2Env` is the main SMAC environment class that implements the `MultiAgentEnv` interface for StarCraft II micromanagement scenarios. It handles the interaction with the StarCraft II game, processes observations and rewards, and manages the environment state.

#### Constructor Parameters

The `StarCraft2Env` constructor accepts many parameters for configuring the environment:

```python
def __init__(
    self,
    map_name="8m",
    step_mul=8,
    move_amount=2,
    difficulty="7",
    game_version=None,
    seed=None,
    continuing_episode=False,
    obs_all_health=True,
    obs_own_health=True,
    obs_last_action=False,
    obs_pathing_grid=False,
    obs_terrain_height=False,
    obs_instead_of_state=False,
    obs_timestep_number=False,
    state_last_action=True,
    state_timestep_number=False,
    reward_sparse=False,
    reward_only_positive=True,
    reward_death_value=10,
    reward_win=200,
    reward_defeat=0,
    reward_negative_scale=0.5,
    reward_scale=True,
    reward_scale_rate=20,
    replay_dir="",
    replay_prefix="",
    window_size_x=1920,
    window_size_y=1200,
    heuristic_ai=False,
    heuristic_rest=False,
    debug=False,
)
```

The key parameters include:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `map_name` | str | "8m" | Name of the StarCraft II map to play |
| `step_mul` | int | 8 | Number of game steps per agent step |
| `move_amount` | float | 2 | Distance units move per step |
| `difficulty` | str | "7" | AI bot difficulty level (1-9, A) |
| `obs_all_health` | bool | True | Include health of all units in observations |
| `reward_sparse` | bool | False | Use sparse rewards (1/-1 for win/loss) |
| `reward_death_value` | float | 10 | Reward for killing an enemy unit |
| `reward_win` | float | 200 | Reward for winning an episode |

Sources: [smac/env/starcraft2/starcraft2.py:66-195]()

#### Core Methods

##### Environment Management

| Method | Description |
|--------|-------------|
| `reset()` | Initialize or restart the environment and return initial observations and state |
| `_launch()` | Launch the StarCraft II game process |
| `_restart()` | Restart the episode by killing all units |
| `full_restart()` | Fully restart by closing and relaunching the SC2 process |
| `close()` | Close the environment and free resources |

Sources: [smac/env/starcraft2/starcraft2.py:316-450]()

##### Environment Interaction

| Method | Description |
|--------|-------------|
| `step(actions)` | Execute actions and return reward, terminated status, and info |
| `get_agent_action(a_id, action)` | Construct a StarCraft II action for an agent |
| `get_agent_action_heuristic(a_id, action)` | Construct a heuristic action for an agent |
| `update_units()` | Update unit information after executing actions |
| `reward_battle()` | Calculate reward based on battle outcomes |

Sources: [smac/env/starcraft2/starcraft2.py:452-829]()

##### Observation and State

| Method | Description |
|--------|-------------|
| `get_obs()` | Return observations for all agents |
| `get_obs_agent(agent_id)` | Return observation for a specific agent |
| `get_state()` | Return the global state information |
| `get_state_dict()` | Return the global state as a dictionary |
| `get_avail_agent_actions(agent_id)` | Return available actions for an agent |
| `get_avail_actions()` | Return available actions for all agents |

Sources: [smac/env/starcraft2/starcraft2.py:946-1133](), [smac/env/starcraft2/starcraft2.py:1172-1566]()

##### Utility Methods

| Method | Description |
|--------|-------------|
| `save_replay()` | Save a replay of the current episode |
| `distance(x1, y1, x2, y2)` | Calculate distance between two points |
| `unit_shoot_range(agent_id)` | Return shooting range for an agent |
| `unit_sight_range(agent_id)` | Return sight range for an agent |
| `can_move(unit, direction)` | Check if a unit can move in a direction |

Sources: [smac/env/starcraft2/starcraft2.py:836-898](), [smac/env/starcraft2/starcraft2.py:864-873]()

## Environment Interaction Flow

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Env as "StarCraft2Env"
    participant SC2 as "StarCraft II Game"
    
    Agent->>Env: env = StarCraft2Env(map_name="8m")
    Agent->>Env: obs, state = env.reset()
    Env->>SC2: _launch() & initialize game
    SC2-->>Env: initial game state
    Env-->>Agent: observations & state
    
    loop Until episode ends
        Agent->>Env: actions = [select_action(obs[i]) for i in range(n_agents)]
        Agent->>Env: reward, terminated, info = env.step(actions)
        Env->>SC2: Execute SC2 actions
        SC2-->>Env: New game state
        Env->>Env: update_units() & reward_battle()
        Env-->>Agent: reward, terminated, info
        Agent->>Env: obs = env.get_obs()
    end
    
    Agent->>Env: env.close()
    Env->>SC2: Close game instance
```

Sources: [smac/env/starcraft2/starcraft2.py:396-433](), [smac/env/starcraft2/starcraft2.py:452-546]()

## API Usage Example

Below is a simplified example of how to use the SMAC API:

```python
from smac.env import StarCraft2Env

# Initialize environment
env = StarCraft2Env(map_name="8m", reward_sparse=False)

# Reset environment
obs, state = env.reset()

# Run an episode
terminated = False
episode_reward = 0

while not terminated:
    # Random actions (for demonstration)
    actions = []
    for agent_id in range(env.n_agents):
        avail_actions = env.get_avail_agent_actions(agent_id)
        valid_actions = [idx for idx, val in enumerate(avail_actions) if val == 1]
        # Choose random action from valid actions
        action = np.random.choice(valid_actions)
        actions.append(action)
    
    # Take step in environment
    reward, terminated, info = env.step(actions)
    episode_reward += reward
    
    # Get new observations
    obs = env.get_obs()

# Close environment
env.close()
```

Sources: [smac/env/starcraft2/starcraft2.py:396-433](), [smac/env/starcraft2/starcraft2.py:452-546]()

## Observation and Action Space

```mermaid
flowchart TD
    subgraph "Agent Observation"
        Obs["get_obs()"]
        ObsAgent["get_obs_agent(agent_id)"]
        MoveFeat["Movement Features"]
        EnemyFeat["Enemy Features"]
        AllyFeat["Ally Features"]
        OwnFeat["Own Features"]
        
        Obs --> ObsAgent
        ObsAgent --> MoveFeat
        ObsAgent --> EnemyFeat
        ObsAgent --> AllyFeat
        ObsAgent --> OwnFeat
    end
    
    subgraph "Agent Actions"
        Actions["Agent Actions"]
        NoOp["No-op"]
        Stop["Stop"]
        Move["Move (N/S/E/W)"]
        Attack["Attack/Heal"]
        
        Actions --> NoOp
        Actions --> Stop
        Actions --> Move
        Actions --> Attack
    end
    
    subgraph "Available Actions"
        AvailActions["get_avail_actions()"]
        AvailAgentActions["get_avail_agent_actions(agent_id)"]
        ActionMask["Action Mask (Binary)"]
        
        AvailActions --> AvailAgentActions
        AvailAgentActions --> ActionMask
    end
    
    Obs -.-> Agent
    AvailActions -.-> Agent
    Agent["Agent Policy"] --> Actions
```

Sources: [smac/env/starcraft2/starcraft2.py:946-1126](), [smac/env/starcraft2/starcraft2.py:46-51](), [smac/env/starcraft2/starcraft2.py:548-654]()

### Observation Structure

The observation for each agent is a concatenated vector of features:

1. **Movement Features**: Available movement actions, pathing grid, terrain height
2. **Enemy Features**: Information about visible enemies (health, distance, position)
3. **Ally Features**: Information about other visible allies (health, distance, position)
4. **Own Features**: Agent's own status (health, shield, unit type)

The exact size and content of the observation vector depends on the environment configuration.

Sources: [smac/env/starcraft2/starcraft2.py:946-1126]()

### Action Space

Actions in SMAC are discrete, with the following options:

| Action ID | Description |
|-----------|-------------|
| 0 | No-op (only valid for dead agents) |
| 1 | Stop |
| 2 | Move North |
| 3 | Move South |
| 4 | Move East |
| 5 | Move West |
| 6+ | Attack/Heal enemy/ally unit (target ID = action - n_actions_no_attack) |

Sources: [smac/env/starcraft2/starcraft2.py:46-51](), [smac/env/starcraft2/starcraft2.py:548-654]()

## Global State Structure

The global state in SMAC is a vector containing:

1. **Allied Units**: Health, cooldown, position, shields, unit type
2. **Enemy Units**: Health, position, shields, unit type
3. **Last Actions** (optional): Previously executed actions for each agent
4. **Timestep** (optional): Current timestep normalized by episode limit

This state information is accessed via `get_state()` or `get_state_dict()` methods.

Sources: [smac/env/starcraft2/starcraft2.py:1136-1164](), [smac/env/starcraft2/starcraft2.py:1172-1249]()

## Reward Structure

The default reward function in SMAC (`reward_battle()`) calculates rewards based on:

1. **Damage Dealt**: Positive reward for damage dealt to enemies
2. **Kills**: Reward (`reward_death_value`) for killing enemy units
3. **Win/Loss**: Reward (`reward_win`/`reward_defeat`) for winning/losing
4. **Damage Received** (optional): Negative reward for damage taken by allies

The reward can be configured to be sparse (only win/loss rewards) or dense (including damage and kills).

Sources: [smac/env/starcraft2/starcraft2.py:774-829]()

## Framework Integration Interfaces

SMAC provides integration with popular reinforcement learning frameworks. For detailed information about these integrations, see:

- [PettingZoo Integration](#8.2) for the PettingZoo interface
- [RLlib Integration](#8.3) for the RLlib interface

These integrations provide wrappers around the core `StarCraft2Env` to adapt it to the respective framework's interface.

---

# Page: Core API

# Core API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smac/env/__init__.py](smac/env/__init__.py)
- [smac/env/starcraft2/starcraft2.py](smac/env/starcraft2/starcraft2.py)

</details>



The Core API forms the foundation of the SMAC (StarCraft Multi-Agent Challenge) environment. This document provides a comprehensive reference for the abstract `MultiAgentEnv` class and its primary implementation, the `StarCraft2Env` class. These classes provide the essential interfaces and functionality for multi-agent reinforcement learning in StarCraft II scenarios.

For information about framework-specific integrations like PettingZoo or RLlib, see [Framework Integrations](#5), [PettingZoo Integration](#5.1), and [RLlib Integration](#5.2).

## Class Hierarchy

The SMAC environment is built around two main classes:

1. `MultiAgentEnv` - An abstract base class defining the interface for multi-agent environments
2. `StarCraft2Env` - The concrete implementation for StarCraft II micromanagement scenarios

```mermaid
classDiagram
    class MultiAgentEnv {
        <<abstract>>
        +step(actions)
        +reset()
        +get_obs()
        +get_state()
        +get_avail_actions()
        +close()
        +get_env_info()
    }
    
    class StarCraft2Env {
        -map_name: str
        -n_agents: int
        -n_enemies: int
        -episode_limit: int
        -agents: dict
        -enemies: dict
        +__init__(map_name, step_mul, etc)
        +reset()
        +step(actions)
        +get_obs()
        +get_state()
        +get_avail_actions()
        +close()
        +reward_battle()
        +get_unit_by_id(a_id)
        +save_replay()
        ...
    }
    
    MultiAgentEnv <|-- StarCraft2Env
```

Sources: [smac/env/__init__.py:1-9](), [smac/env/starcraft2/starcraft2.py:5-61](), [smac/env/starcraft2/starcraft2.py:61-1708]()

## Environment Interaction Flow

The Core API follows a standard reinforcement learning environment workflow:

```mermaid
sequenceDiagram
    participant Agent
    participant StarCraft2Env
    participant "StarCraft II"
    
    Agent->>StarCraft2Env: reset()
    StarCraft2Env->>StarCraft2Env: _launch() or _restart()
    StarCraft2Env->>StarCraft2Env: init_units()
    StarCraft2Env-->>Agent: observations, state
    
    loop Until episode terminates
        Agent->>StarCraft2Env: step(actions)
        StarCraft2Env->>StarCraft2Env: get_agent_action() for each agent
        StarCraft2Env->>"StarCraft II": Execute SC2 actions
        StarCraft2Env->>StarCraft2Env: update_units()
        StarCraft2Env->>StarCraft2Env: reward_battle()
        StarCraft2Env-->>Agent: reward, terminated, info
        Agent->>StarCraft2Env: get_obs(), get_state(), get_avail_actions()
        StarCraft2Env-->>Agent: observations, state, available actions
    end
    
    Agent->>StarCraft2Env: close()
    StarCraft2Env->>"StarCraft II": Close SC2 process
```

Sources: [smac/env/starcraft2/starcraft2.py:396-433](), [smac/env/starcraft2/starcraft2.py:452-546](), [smac/env/starcraft2/starcraft2.py:1478-1485]()

## MultiAgentEnv

`MultiAgentEnv` is an abstract base class that defines the interface for multi-agent environments in SMAC. While we don't have direct access to its implementation, we can infer its structure from how it's used.

### Core Methods

The `MultiAgentEnv` class defines the following core methods that all multi-agent environments should implement:

| Method | Description |
|--------|-------------|
| `reset()` | Resets the environment to an initial state and returns initial observations and state |
| `step(actions)` | Executes one step in the environment with the provided actions and returns rewards, terminated status, and info |
| `get_obs()` | Returns observations for all agents |
| `get_state()` | Returns the global state of the environment |
| `get_avail_actions()` | Returns available actions for all agents |
| `close()` | Cleans up resources used by the environment |
| `get_env_info()` | Returns information about the environment such as action and observation space dimensions |

Sources: [smac/env/starcraft2/starcraft2.py:5-5]()

## StarCraft2Env

`StarCraft2Env` is the concrete implementation of the `MultiAgentEnv` interface for StarCraft II micromanagement scenarios. It provides specific functionality for interacting with the StarCraft II game engine and managing multi-agent scenarios.

```mermaid
graph TD
    subgraph "StarCraft2Env Components"
        Init["__init__()
        - Map configuration
        - Observation settings
        - Reward settings"]
        
        Control["Environment Control
        - reset()
        - step(actions)
        - close()"]
        
        Observe["Observation & State
        - get_obs()
        - get_obs_agent()
        - get_state()
        - get_state_dict()"]
        
        Actions["Action Handling
        - get_avail_actions()
        - get_avail_agent_actions()
        - get_agent_action()"]
        
        Reward["Reward System
        - reward_battle()"]
        
        Units["Unit Management
        - init_units()
        - update_units()
        - get_unit_by_id()"]
        
        Util["Utilities
        - save_replay()
        - render()
        - distance()"]
    end
    
    Init --> Control
    Init --> Observe
    Init --> Actions
    Init --> Reward
    Init --> Units
    Init --> Util
```

Sources: [smac/env/starcraft2/starcraft2.py:61-313]()

### Initialization and Configuration

The `StarCraft2Env` class provides extensive configuration options through its constructor:

```python
def __init__(
    self,
    map_name="8m",
    step_mul=8,
    move_amount=2,
    difficulty="7",
    game_version=None,
    seed=None,
    continuing_episode=False,
    obs_all_health=True,
    obs_own_health=True,
    obs_last_action=False,
    obs_pathing_grid=False,
    obs_terrain_height=False,
    obs_instead_of_state=False,
    obs_timestep_number=False,
    state_last_action=True,
    state_timestep_number=False,
    reward_sparse=False,
    reward_only_positive=True,
    reward_death_value=10,
    reward_win=200,
    reward_defeat=0,
    reward_negative_scale=0.5,
    reward_scale=True,
    reward_scale_rate=20,
    replay_dir="",
    replay_prefix="",
    window_size_x=1920,
    window_size_y=1200,
    heuristic_ai=False,
    heuristic_rest=False,
    debug=False,
)
```

These parameters can be organized into several categories:

1. **Map Configuration**
   - `map_name`: Name of the StarCraft II map to use (e.g., "8m" for 8 marines vs 8 marines)
   - `step_mul`: How many game steps per agent step
   - `move_amount`: How far units move per step
   - `difficulty`: AI opponent difficulty level

2. **Observation Settings**
   - `obs_all_health`: Include health of all units in observations
   - `obs_own_health`: Include agent's own health in observations
   - `obs_last_action`: Include last actions in observations
   - `obs_pathing_grid`: Include pathing grid in observations
   - `obs_terrain_height`: Include terrain height in observations
   - `obs_instead_of_state`: Use combined observations as global state
   - `obs_timestep_number`: Include timestep number in observations

3. **State Settings**
   - `state_last_action`: Include last actions in global state
   - `state_timestep_number`: Include timestep number in global state

4. **Reward Settings**
   - `reward_sparse`: Use sparse rewards (win/loss only)
   - `reward_only_positive`: Only provide positive rewards
   - `reward_death_value`: Reward value for killing an enemy
   - `reward_win`: Reward for winning an episode
   - `reward_defeat`: Reward for losing an episode
   - `reward_negative_scale`: Scaling factor for negative rewards
   - `reward_scale`: Whether to scale rewards
   - `reward_scale_rate`: Rate at which to scale rewards

5. **Other Settings**
   - `continuing_episode`: Whether episodes continue after time limit
   - `replay_dir`: Directory to save replays
   - `replay_prefix`: Prefix for replay files
   - `heuristic_ai`: Use built-in heuristic AI
   - `debug`: Enable debug logging

Sources: [smac/env/starcraft2/starcraft2.py:66-195]()

### Environment Control Methods

#### Reset

The `reset()` method initializes or resets the environment for a new episode:

```python
def reset(self):
    """Reset the environment. Required after each full episode.
    Returns initial observations and states.
    """
    # Reset episode counters
    # Initialize/restart StarCraft II
    # Initialize units
    # Return initial observations and state
    return self.get_obs(), self.get_state()
```

Sources: [smac/env/starcraft2/starcraft2.py:396-433]()

#### Step

The `step(actions)` method executes one step in the environment with the given actions:

```python
def step(self, actions):
    """A single environment step. Returns reward, terminated, info."""
    # Convert actions to SC2 actions
    # Send actions to SC2
    # Update unit states
    # Calculate rewards
    # Check termination conditions
    return reward, terminated, info
```

Sources: [smac/env/starcraft2/starcraft2.py:452-546]()

#### Close

The `close()` method cleans up resources used by the environment:

```python
def close(self):
    """Close StarCraft II."""
    if self.renderer is not None:
        self.renderer.close()
        self.renderer = None
    if self._sc2_proc:
        self._sc2_proc.close()
```

Sources: [smac/env/starcraft2/starcraft2.py:1478-1485]()

### Observation and State Methods

#### Observations

The environment provides observations for each agent through the following methods:

```python
def get_obs(self):
    """Returns all agent observations in a list."""
    agents_obs = [self.get_obs_agent(i) for i in range(self.n_agents)]
    return agents_obs

def get_obs_agent(self, agent_id):
    """Returns observation for agent_id."""
    # Unit features (health, shield, type)
    # Movement features (available actions, pathing grid, terrain height)
    # Enemy features (available to attack, health, relative position, etc.)
    # Ally features (visible, distance, relative position, etc.)
    return agent_obs
```

The observation for each agent includes:
- Movement features (where it can move, terrain information)
- Enemy features (health, position, unit type, etc.)
- Ally features (health, position, unit type, etc.)
- Own features (health, shield, unit type)

Sources: [smac/env/starcraft2/starcraft2.py:946-1125](), [smac/env/starcraft2/starcraft2.py:1127-1133]()

#### State

The global state is accessible through the `get_state()` method:

```python
def get_state(self):
    """Returns the global state."""
    if self.obs_instead_of_state:
        # Use combined observations as state
        return obs_concat
    else:
        # Use specific state representation
        state_dict = self.get_state_dict()
        return state
```

The state includes:
- Information about all allied units (health, position, etc.)
- Information about all enemy units (health, position, etc.)
- Last actions (if configured)
- Current timestep (if configured)

Sources: [smac/env/starcraft2/starcraft2.py:1135-1164](), [smac/env/starcraft2/starcraft2.py:1172-1257]()

### Action Methods

#### Available Actions

The environment provides information about available actions through:

```python
def get_avail_actions(self):
    """Returns the available actions of all agents in a list."""
    avail_actions = []
    for agent_id in range(self.n_agents):
        avail_agent = self.get_avail_agent_actions(agent_id)
        avail_actions.append(avail_agent)
    return avail_actions

def get_avail_agent_actions(self, agent_id):
    """Returns the available actions for agent_id."""
    # Dead agents can only perform no-op
    # Living agents can move in 4 directions, stop, and attack visible enemies in range
    return avail_actions
```

The available actions for each agent include:
- No-op (only available when dead)
- Stop
- Move in 4 directions (North, South, East, West)
- Attack enemies within range

Sources: [smac/env/starcraft2/starcraft2.py:1424-1468](), [smac/env/starcraft2/starcraft2.py:1470-1476]()

#### Action Execution

When an agent selects an action, it's converted to a StarCraft II command:

```python
def get_agent_action(self, a_id, action):
    """Construct the action for agent a_id."""
    # Convert action ID to StarCraft II command
    # No-op, stop, move, or attack
    return sc_action
```

Sources: [smac/env/starcraft2/starcraft2.py:548-655]()

### Reward System

The reward system is implemented in the `reward_battle()` method:

```python
def reward_battle(self):
    """Reward function when self.reward_spare==False.
    Returns accumulative hit/shield point damage dealt to the enemy
    + reward_death_value per enemy unit killed, and, in case
    self.reward_only_positive == False, - (damage dealt to ally units
    + reward_death_value per ally unit killed) * self.reward_negative_scale
    """
    # Calculate damage dealt and received
    # Account for unit deaths
    # Apply reward scaling and sign adjustments
    return reward
```

The default reward function provides:
- Points for damaging and killing enemy units
- Negative points for receiving damage and ally deaths (if configured)
- Bonus reward for winning, penalty for losing

Sources: [smac/env/starcraft2/starcraft2.py:774-829]()

### Utility Methods

#### Save Replay

```python
def save_replay(self):
    """Save a replay."""
    replay_path = self._run_config.save_replay(
        self._controller.save_replay(),
        replay_dir=replay_dir,
        prefix=prefix,
    )
```

Sources: [smac/env/starcraft2/starcraft2.py:863-872]()

#### Render

```python
def render(self, mode="human"):
    if self.renderer is None:
        from smac.env.starcraft2.render import StarCraft2Renderer
        self.renderer = StarCraft2Renderer(self, mode)
    return self.renderer.render(mode)
```

Sources: [smac/env/starcraft2/starcraft2.py:1490-1498]()

## Action and Observation Structure

```mermaid
graph TD
    subgraph "Action Space"
        ActionSpace["Available Actions"]
        NoOp["0: No-op
        (dead agents only)"]
        Stop["1: Stop"]
        Move["2-5: Move
        2: North
        3: South
        4: East
        5: West"]
        Attack["6+: Attack/Heal
        6+enemy_id: Attack enemy
        6+ally_id: Heal ally (medivac only)"]
        
        ActionSpace --> NoOp
        ActionSpace --> Stop
        ActionSpace --> Move
        ActionSpace --> Attack
    end
    
    subgraph "Observation Space"
        ObsSpace["Agent Observation"]
        MoveFeats["Movement Features
        - Available movement actions
        - Pathing grid (optional)
        - Terrain height (optional)"]
        EnemyFeats["Enemy Features
        - Available to attack
        - Distance
        - Relative position
        - Health (optional)
        - Shield (optional)
        - Unit type (optional)"]
        AllyFeats["Ally Features
        - Visibility
        - Distance
        - Relative position
        - Health (optional)
        - Shield (optional)
        - Unit type (optional)
        - Last action (optional)"]
        OwnFeats["Own Features
        - Health (optional)
        - Shield (optional)
        - Unit type (optional)"]
        
        ObsSpace --> MoveFeats
        ObsSpace --> EnemyFeats
        ObsSpace --> AllyFeats
        ObsSpace --> OwnFeats
    end
    
    subgraph "State Space"
        StateSpace["Global State"]
        AlliesState["Ally State
        - Health
        - Energy/Cooldown
        - Position
        - Shield (Protoss)
        - Unit type"]
        EnemiesState["Enemy State
        - Health
        - Position
        - Shield (Protoss)
        - Unit type"]
        LastActions["Last Actions
        (optional)"]
        TimeStep["Current Timestep
        (optional)"]
        
        StateSpace --> AlliesState
        StateSpace --> EnemiesState
        StateSpace --> LastActions
        StateSpace --> TimeStep
    end
```

Sources: [smac/env/starcraft2/starcraft2.py:46-51](), [smac/env/starcraft2/starcraft2.py:946-1125](), [smac/env/starcraft2/starcraft2.py:1172-1257]()

## Environment Information

The environment provides a method to get summary information about its configuration:

```python
def get_env_info(self):
    env_info = super().get_env_info()
    env_info["agent_features"] = self.ally_state_attr_names
    env_info["enemy_features"] = self.enemy_state_attr_names
    return env_info
```

This returns a dictionary with information such as:
- Number of agents
- Action space size
- Observation space size
- State space size
- Episode limit
- Agent feature names
- Enemy feature names

Sources: [smac/env/starcraft2/starcraft2.py:1703-1707]()

## Statistics Tracking

The environment keeps track of statistics about episodes:

```python
def get_stats(self):
    stats = {
        "battles_won": self.battles_won,
        "battles_game": self.battles_game,
        "battles_draw": self.timeouts,
        "win_rate": self.battles_won / self.battles_game,
        "timeouts": self.timeouts,
        "restarts": self.force_restarts,
    }
    return stats
```

Sources: [smac/env/starcraft2/starcraft2.py:1693-1701]()

This Core API provides the foundation for implementing multi-agent reinforcement learning algorithms in SMAC and can be extended or adapted for various use cases.

---

# Page: PettingZoo API

# PettingZoo API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smac/env/pettingzoo/StarCraft2PZEnv.py](smac/env/pettingzoo/StarCraft2PZEnv.py)
- [smac/env/pettingzoo/__init__.py](smac/env/pettingzoo/__init__.py)
- [smac/env/pettingzoo/test/__init__.py](smac/env/pettingzoo/test/__init__.py)

</details>



## Purpose and Scope

This document provides a comprehensive reference for the PettingZoo integration API in SMAC. It details how the StarCraft Multi-Agent Challenge (SMAC) environment is adapted to work with the PettingZoo framework for multi-agent reinforcement learning. For information about the core SMAC API, see [Core API](#8.1), and for RLlib integration, see [RLlib API](#8.3).

## Overview

The PettingZoo API allows SMAC to be used with the standardized PettingZoo interfaces for multi-agent reinforcement learning. This integration enables the use of SMAC environments with algorithms and tools designed for the PettingZoo framework.

### Integration Architecture

```mermaid
flowchart TD
    subgraph "PettingZoo API Layer"
        PZParallel["PettingZoo ParallelEnv"] --> smac_parallel_env
        smac_parallel_env --> _parallel_env
        func_parallel_env["parallel_env()"]
        func_raw_env["raw_env()"]
        func_make_env["make_env()"]
    end
    
    subgraph "Core SMAC"
        StarCraft2Env
    end
    
    _parallel_env --> StarCraft2Env
    func_parallel_env --> _parallel_env
    func_raw_env --> func_parallel_env
    func_make_env --> func_raw_env
```

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:14-36](), [smac/env/pettingzoo/StarCraft2PZEnv.py:214-220]()

## Key Components

### Environment Creation Functions

The PettingZoo API offers several functions to create SMAC environments:

| Function | Description |
|----------|-------------|
| `parallel_env(max_cycles=None, **smac_args)` | Creates a parallel environment where all agents act simultaneously |
| `raw_env(max_cycles=None, **smac_args)` | Creates a raw AEC (Agent Environment Cycle) environment |
| `make_env(raw_env)` | Creates a wrapped environment with standard PettingZoo wrappers |
| `env` | Pre-created environment function ready for use |

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:14-33](), [smac/env/pettingzoo/StarCraft2PZEnv.py:211]()

### Environment Classes

The primary classes implementing the PettingZoo interface are:

| Class | Description |
|-------|-------------|
| `smac_parallel_env` | Base implementation of the PettingZoo ParallelEnv interface for SMAC |
| `_parallel_env` | Final environment class combining `smac_parallel_env` with EzPickle |

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:36-208](), [smac/env/pettingzoo/StarCraft2PZEnv.py:214-220]()

## Class Structure

```mermaid
classDiagram
    class ParallelEnv {
        <<PettingZoo Interface>>
        +reset() dict
        +step(actions) tuple
        +observation_space(agent) Space
        +action_space(agent) Space
    }
    
    class smac_parallel_env {
        -env: StarCraft2Env
        -agents: list
        -action_spaces: dict
        -observation_spaces: dict
        -max_cycles: int
        +reset() dict
        +step(all_actions) tuple
        +observation_space(agent) Space
        +action_space(agent) Space
        +state() array
        -_init_agents() tuple
        -_observe_all() dict
        -_all_rewards(reward) dict
        -_all_terms_truncs(terminated, truncated) tuple
    }
    
    class _parallel_env {
        +metadata: dict
        +__init__(max_cycles, **smac_args)
    }
    
    ParallelEnv <|-- smac_parallel_env
    smac_parallel_env <|-- _parallel_env
```

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:36-208](), [smac/env/pettingzoo/StarCraft2PZEnv.py:214-220]()

## Agent Naming System

The PettingZoo API translates SMAC agent IDs to named agents. Agent names follow the format `{unit_type}_{index}`, for example `marine_0`, `zealot_1`, etc.

```mermaid
flowchart LR
    subgraph "SMAC Agents"
        SmacID0["Agent ID: 0"]
        SmacID1["Agent ID: 1"]
        SmacID2["Agent ID: 2"]
    end
    
    subgraph "PettingZoo Agents"
        PZMarine0["marine_0"]
        PZMarine1["marine_1"]
        PZMedivac0["medivac_0"]
    end
    
    SmacID0 --> PZMarine0
    SmacID1 --> PZMarine1
    SmacID2 --> PZMedivac0
```

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:75-116]()

## Observation and Action Spaces

### Observation Space Structure

The observation space for each agent is a dictionary containing:

| Key | Type | Description |
|-----|------|-------------|
| `observation` | Box(low=-1, high=1, shape=(obs_size,)) | Agent's observation vector |
| `action_mask` | Box(low=0, high=1, shape=(n_actions,), dtype=np.int8) | Binary mask of available actions |

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:45-64]()

### Action Space

Each agent has a discrete action space representing the available actions in SMAC. The action space size is `env.get_total_actions() - 1` (no-op for dead units is excluded).

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:82-84]()

## Interaction Flow

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant PZEnv as "PettingZoo Environment"
    participant SMAC as "StarCraft2Env"
    
    Client->>PZEnv: parallel_env(map_name="8m")
    PZEnv->>SMAC: StarCraft2Env(map_name="8m")
    PZEnv->>PZEnv: _init_agents()
    PZEnv-->>Client: environment instance
    
    Client->>PZEnv: reset()
    PZEnv->>SMAC: reset()
    PZEnv->>PZEnv: _observe_all()
    PZEnv-->>Client: observations dict
    
    loop Until episode ends
        Client->>PZEnv: step({agent: action})
        PZEnv->>PZEnv: Convert agent actions
        PZEnv->>SMAC: step(action_list)
        SMAC-->>PZEnv: reward, terminated, info
        PZEnv->>PZEnv: _all_rewards(), _all_terms_truncs(), _observe_all()
        PZEnv-->>Client: observations, rewards, terminations, truncations, infos
    end
    
    Client->>PZEnv: close()
    PZEnv->>SMAC: close()
```

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:131-202]()

## Key Methods

### Initialization

The environment is initialized with:

```python
_parallel_env(max_cycles, **smac_args)
```

Where:
- `max_cycles`: Maximum number of steps before the environment is truncated
- `smac_args`: Arguments passed to the underlying StarCraft2Env

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:217-220]()

### Environment Reset

```python
reset(seed=None, options=None)
```

Resets the environment and returns the initial observations for all agents.

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:131-139]()

### Environment Step

```python
step(all_actions)
```

Executes actions for all agents. Actions should be provided as a dictionary mapping agent names to action indices.

Returns:
- `observations`: Dictionary mapping agents to observations
- `rewards`: Dictionary mapping agents to rewards
- `terminations`: Dictionary mapping agents to termination status
- `truncations`: Dictionary mapping agents to truncation status
- `infos`: Dictionary mapping agents to additional information

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:179-202]()

### Accessing Global State

```python
state()
```

Returns the global state of the environment, which contains information about all units.

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:204-205]()

## Internal Implementation Details

### Agent Initialization

The `_init_agents` method maps SMAC agent IDs to PettingZoo agent names based on unit types:

1. Iterates through all agents in the SMAC environment
2. Identifies the unit type (marine, marauder, medivac, etc.)
3. Creates a name in the format `{unit_type}_{index}`
4. Maps the PettingZoo agent name to the SMAC agent ID
5. Creates action spaces for each agent

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:75-116]()

### Observation Collection

The `_observe_all` method:

1. Collects observations for all agents
2. Retrieves action masks for each agent
3. Formats observations in the PettingZoo structure
4. Returns a dictionary mapping agent names to observations

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:150-160]()

### Termination and Truncation Handling

The `_all_terms_truncs` method determines termination and truncation status for all agents:

1. Checks if the episode has terminated (win/loss condition)
2. Checks if individual agents have terminated (health == 0)
3. Checks if the episode has reached the maximum number of steps (truncation)
4. Returns dictionaries mapping agent names to termination and truncation status

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py:162-177]()

## Example Usage

Here's a basic example of using the PettingZoo API:

```python
import smac.env.pettingzoo
import numpy as np

# Create environment
env = smac.env.pettingzoo.parallel_env(map_name="8m")

# Reset environment
observations = env.reset()

# Main loop
while env.agents:
    # Sample actions for each agent using action masks
    actions = {}
    for agent in env.agents:
        action_mask = observations[agent]["action_mask"]
        valid_actions = [i for i, mask in enumerate(action_mask) if mask]
        if valid_actions:
            actions[agent] = np.random.choice(valid_actions)
        else:
            actions[agent] = 0  # Default to no-op if no valid actions
    
    # Take a step in the environment
    observations, rewards, terminations, truncations, infos = env.step(actions)
    
    # Check if episode is done
    if all(terminations.values()) or all(truncations.values()):
        break

# Close environment
env.close()
```

## Summary

The PettingZoo API provides a standardized interface for using SMAC environments with the PettingZoo multi-agent reinforcement learning framework. It handles the conversion between SMAC's agent representation and PettingZoo's named agents, provides structured observation and action spaces, and implements the standard PettingZoo environment interface.

Sources: [smac/env/pettingzoo/StarCraft2PZEnv.py]()

---

# Page: RLlib API

# RLlib API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smac/examples/rllib/env.py](smac/examples/rllib/env.py)
- [smac/examples/rllib/model.py](smac/examples/rllib/model.py)

</details>



This document provides technical documentation for the RLlib integration with the StarCraft Multi-Agent Challenge (SMAC) environment. It covers the implementation details of the wrapper classes and models that enable SMAC to work seamlessly with the Ray RLlib reinforcement learning framework. For information about using RLlib with SMAC in practice, see [RLlib Examples](#6.3).

## Overview

The RLlib integration serves as a bridge between SMAC's StarCraft II environment and the Ray RLlib multi-agent reinforcement learning framework. It consists of two primary components:

1. `RLlibStarCraft2Env` - A wrapper that adapts SMAC's environment to the RLlib multi-agent interface
2. `MaskedActionsModel` - A custom model that handles the variable-length action space in StarCraft II

```mermaid
graph TD
    subgraph "SMAC Core"
        StarCraft2Env["StarCraft2Env"]
    end
    
    subgraph "RLlib Integration"
        RLlibStarCraft2Env["RLlibStarCraft2Env"]
        MaskedActionsModel["MaskedActionsModel"]
        
        RLlibStarCraft2Env --> MaskedActionsModel
    end
    
    subgraph "RLlib Framework"
        MultiAgentEnv["rllib.MultiAgentEnv"]
        Model["ray.rllib.models.Model"]
        Algorithms["RLlib Algorithms (QMIX, PPO, etc.)"]
    end
    
    StarCraft2Env --> RLlibStarCraft2Env
    MultiAgentEnv <|-- RLlibStarCraft2Env
    Model <|-- MaskedActionsModel
    RLlibStarCraft2Env --> Algorithms
```

Sources: [smac/examples/rllib/env.py](), [smac/examples/rllib/model.py]()

## RLlibStarCraft2Env Class

The `RLlibStarCraft2Env` class wraps the SMAC `StarCraft2Env` to make it compatible with the RLlib multi-agent interface. It inherits from `rllib.MultiAgentEnv` and adapts the SMAC environment to work with RLlib's expectations for multi-agent environments.

### Class Definition

```mermaid
classDiagram
    class MultiAgentEnv {
        <<Interface>>
    }
    
    class RLlibStarCraft2Env {
        -_env: StarCraft2Env
        -_ready_agents: list
        +observation_space: Dict
        +action_space: Discrete
        +__init__(**smac_args)
        +reset()
        +step(action_dict)
        +close()
        +seed(seed)
    }
    
    MultiAgentEnv <|-- RLlibStarCraft2Env
```

Sources: [smac/examples/rllib/env.py:16-116]()

### Constructor and Attributes

The `RLlibStarCraft2Env` constructor takes StarCraft2Env arguments and initializes:

- `_env`: The underlying SMAC environment instance
- `_ready_agents`: List of agents ready for the next step
- `observation_space`: A dictionary space containing:
  - `obs`: Box space for the agent observations
  - `action_mask`: Box space for available actions
- `action_space`: Discrete space for agent actions

```python
def __init__(self, **smac_args):
    self._env = StarCraft2Env(**smac_args)
    self._ready_agents = []
    self.observation_space = Dict(
        {
            "obs": Box(-1, 1, shape=(self._env.get_obs_size(),)),
            "action_mask": Box(
                0, 1, shape=(self._env.get_total_actions(),)
            ),
        }
    )
    self.action_space = Discrete(self._env.get_total_actions())
```

Sources: [smac/examples/rllib/env.py:19-42]()

### Core Methods

#### reset()

Resets the environment and returns observations for all agents. Each observation is a dictionary containing both the actual observation vector and the action mask.

```python
def reset(self):
    obs_list, state_list = self._env.reset()
    return_obs = {}
    for i, obs in enumerate(obs_list):
        return_obs[i] = {
            "action_mask": np.array(self._env.get_avail_agent_actions(i)),
            "obs": obs,
        }
    self._ready_agents = list(range(len(obs_list)))
    return return_obs
```

Sources: [smac/examples/rllib/env.py:44-60]()

#### step(action_dict)

Takes a dictionary of actions keyed by agent IDs, applies them to the environment, and returns:
- `return_obs`: New observations for each agent
- `rews`: Rewards for each agent
- `dones`: Dictionary indicating if episodes are done for each agent
- `infos`: Additional information

Note that rewards are normalized by the number of agents.

```python
def step(self, action_dict):
    # Validate actions
    actions = []
    for i in self._ready_agents:
        if i not in action_dict:
            raise ValueError("You must supply an action for agent: {}".format(i))
        actions.append(action_dict[i])
    
    # Execute actions and get results
    rew, done, info = self._env.step(actions)
    obs_list = self._env.get_obs()
    
    # Format outputs for RLlib
    return_obs = {}
    for i, obs in enumerate(obs_list):
        return_obs[i] = {
            "action_mask": self._env.get_avail_agent_actions(i),
            "obs": obs,
        }
    rews = {i: rew / len(obs_list) for i in range(len(obs_list))}
    dones = {i: done for i in range(len(obs_list))}
    dones["__all__"] = done
    infos = {i: info for i in range(len(obs_list))}
    
    self._ready_agents = list(range(len(obs_list)))
    return return_obs, rews, dones, infos
```

Sources: [smac/examples/rllib/env.py:62-107]()

#### Additional Methods

- `close()`: Closes the underlying SMAC environment
- `seed(seed)`: Sets the random seed for reproducibility

Sources: [smac/examples/rllib/env.py:109-115]()

## MaskedActionsModel Class

The `MaskedActionsModel` class is a custom RLlib model that handles SMAC's variable-length action space by masking invalid actions. It inherits from RLlib's `Model` class and overrides `_build_layers_v2` to create a neural network that incorporates action masking.

### Class Definition

```mermaid
classDiagram
    class Model {
        <<Interface>>
    }
    
    class MaskedActionsModel {
        +_build_layers_v2(input_dict, num_outputs, options)
    }
    
    Model <|-- MaskedActionsModel
```

Sources: [smac/examples/rllib/model.py:11-50]()

### Implementation

The primary function in this class is `_build_layers_v2`, which:

1. Extracts the action mask from the observation
2. Builds a standard fully connected neural network based on the provided configuration
3. Masks invalid actions by setting their logits to a large negative value (effectively `-∞`)

```python
def _build_layers_v2(self, input_dict, num_outputs, options):
    action_mask = input_dict["obs"]["action_mask"]
    
    # Build standard fully connected network
    last_layer = input_dict["obs"]["obs"]
    hiddens = options.get("fcnet_hiddens")
    for i, size in enumerate(hiddens):
        last_layer = tf.layers.dense(
            last_layer, size, 
            kernel_initializer=normc_initializer(1.0),
            activation=tf.nn.tanh, 
            name="fc{}".format(i)
        )
    
    # Output layer for action logits
    action_logits = tf.layers.dense(
        last_layer, num_outputs,
        kernel_initializer=normc_initializer(0.01),
        activation=None, 
        name="fc_out"
    )
    
    # Mask invalid actions with -∞
    inf_mask = tf.maximum(tf.log(action_mask), tf.float32.min)
    masked_logits = inf_mask + action_logits
    
    return masked_logits, last_layer
```

Sources: [smac/examples/rllib/model.py:17-50]()

## Observation and Action Processing Flow

The following diagram illustrates how observations and actions flow through the RLlib integration:

```mermaid
sequenceDiagram
    participant Agent as "RLlib Agent"
    participant Env as "RLlibStarCraft2Env"
    participant SMAC as "StarCraft2Env"
    participant Model as "MaskedActionsModel"
    
    note over Agent, Model: Environment Reset
    Agent->>Env: reset()
    Env->>SMAC: reset()
    SMAC-->>Env: obs_list, state_list
    
    loop For each agent i
        Env->>SMAC: get_avail_agent_actions(i)
        SMAC-->>Env: action_mask
        Env->>Env: create dict with obs and action_mask
    end
    
    Env-->>Agent: {agent_id: {obs, action_mask}}
    
    note over Agent, Model: Action Selection
    Agent->>Model: forward({obs, action_mask})
    Model->>Model: mask invalid actions
    Model-->>Agent: masked_logits
    Agent->>Agent: sample action from masked logits
    
    note over Agent, Model: Environment Step
    Agent->>Env: step({agent_id: action})
    Env->>SMAC: step(actions)
    SMAC-->>Env: reward, done, info
    Env->>SMAC: get_obs()
    SMAC-->>Env: obs_list
    
    loop For each agent i
        Env->>SMAC: get_avail_agent_actions(i)
        SMAC-->>Env: action_mask
        Env->>Env: create dict with obs and action_mask
    end
    
    Env-->>Agent: obs, rewards, dones, infos
```

Sources: [smac/examples/rllib/env.py:44-107](), [smac/examples/rllib/model.py:17-50]()

## Integration with RLlib Algorithms

The RLlib integration enables the use of SMAC with various RLlib algorithms. The following table shows the key components involved in this integration:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `RLlibStarCraft2Env` | Adapts SMAC to RLlib multi-agent interface | Wraps `StarCraft2Env` and implements the `MultiAgentEnv` interface |
| `MaskedActionsModel` | Handles variable-length action space | Uses action masks to prevent selecting invalid actions |
| Observation Dictionary | Provides necessary information to the model | Contains both the observation vector and action mask |
| Agent ID Mapping | Identifies individual agents | Maps SMAC agent indices to RLlib agent IDs |
| Reward Distribution | Allocates team reward to individuals | Divides the total reward evenly among all agents |

Sources: [smac/examples/rllib/env.py](), [smac/examples/rllib/model.py]()

## RLlib Integration Architecture

```mermaid
graph TD
    subgraph "StarCraft II Game"
        SC2["StarCraft II Process"]
    end

    subgraph "SMAC Core"
        SC2Env["StarCraft2Env"]
        MultiAgentEnv["MultiAgentEnv"]
        MultiAgentEnv --> SC2Env
        SC2 --- SC2Env
    end
    
    subgraph "RLlib Integration"
        RLlibEnv["RLlibStarCraft2Env"]
        MaskedModel["MaskedActionsModel"]
        
        SC2Env --> RLlibEnv
        RLlibEnv --> MaskedModel
    end
    
    subgraph "RLlib Framework"
        RLMultiAgentEnv["rllib.MultiAgentEnv"]
        RLModel["ray.rllib.models.Model"]
        Trainers["RLlib Trainers"]
        Policies["RLlib Policies"]
        
        RLMultiAgentEnv <|-- RLlibEnv
        RLModel <|-- MaskedModel
        Trainers --> Policies
        Policies --> MaskedModel
        Trainers --> RLlibEnv
    end
```

Sources: [smac/examples/rllib/env.py](), [smac/examples/rllib/model.py]()

## Conclusion

The RLlib API in SMAC provides a seamless integration with Ray RLlib's multi-agent reinforcement learning framework. Through the `RLlibStarCraft2Env` wrapper and the `MaskedActionsModel`, SMAC environments can be used with RLlib's advanced RL algorithms like QMIX and PPO. The integration handles the complexities of StarCraft II's variable-length action space by incorporating action masking, ensuring that agents only select valid actions during training and execution.