<!-- source: DeepWiki mcp.deepwiki.com · repo marlbenchmark/on-policy · page 4 Environments · fetched 2026-11-13 -->

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [onpolicy/algorithms/utils/popart.py](onpolicy/algorithms/utils/popart.py)
- [onpolicy/envs/starcraft2/StarCraft2_Env.py](onpolicy/envs/starcraft2/StarCraft2_Env.py)
- [onpolicy/runner/separated/mpe_runner.py](onpolicy/runner/separated/mpe_runner.py)
- [onpolicy/runner/shared/mpe_runner.py](onpolicy/runner/shared/mpe_runner.py)
- [requirements.txt](requirements.txt)

</details>



This document provides an overview of the multi-agent environments supported by the MAPPO (Multi-Agent Proximal Policy Optimization) framework and how they integrate with the broader system architecture. The environments serve as the testing grounds where agents learn cooperative policies through reinforcement learning.

For information about the algorithms used to train agents in these environments, see [Algorithms](#3). For details on training and evaluation procedures, see [Training & Evaluation](#5).

## Environment Integration

The MAPPO framework integrates with multiple multi-agent environments through a standardized interface. Each environment provides observations, accepts actions, and returns rewards that drive the reinforcement learning process.

```mermaid
flowchart TD
    subgraph "Environment Integration System"
        Runner["Runner Classes"] --> |"reset()"|Env["Environment Interface"]
        Runner --> |"step(actions)"|Env
        Runner --> |"get_obs()"|Env
        Runner --> |"get_state()"|Env
        
        Env --> SMAC["StarCraft II (SMAC)"]
        Env --> MPE["Multi-Particle Env (MPE)"]
        Env --> Hanabi["Hanabi"]
        Env --> GRF["Google Research Football"]
        
        SMAC --> |"Provides"|ObsSM["Unit Observations\nAlly/Enemy Features\nSpatial Information"]
        SMAC --> |"Accepts"|ActSM["Movement Actions\nAttack Actions"]
        SMAC --> |"Returns"|RewSM["Battle Rewards\nVictory/Defeat"]
        
        MPE --> |"Provides"|ObsMP["Agent Positions\nVelocities\nOther Agent Info"]
        MPE --> |"Accepts"|ActMP["Physical Actions\nCommunication"]
        MPE --> |"Returns"|RewMP["Task-specific Rewards\nIndividual Rewards"]
        
        Hanabi --> |"Provides"|ObsHB["Card Knowledge\nHints\nGame State"]
        Hanabi --> |"Accepts"|ActHB["Play Cards\nDiscard\nHint Actions"]
        Hanabi --> |"Returns"|RewHB["Team Score"]
        
        GRF --> |"Provides"|ObsGF["Player Positions\nBall Position\nGame State"]
        GRF --> |"Accepts"|ActGF["Movement\nPass\nShoot"]
        GRF --> |"Returns"|RewGF["Goals\nGame Outcome"]
    end
```

Sources: [README.md:14-20](), [onpolicy/runner/shared/mpe_runner.py:12-95](), [onpolicy/envs/starcraft2/StarCraft2_Env.py:63-108]()

## Supported Environments

The framework currently supports the following multi-agent environments:

### 1. StarCraft II (SMAC)

The StarCraft Multi-Agent Challenge (SMAC) is a benchmark for cooperative multi-agent reinforcement learning research based on Blizzard's StarCraft II RTS game. It focuses on micromanagement challenges where each agent controls an individual game unit.

```mermaid
flowchart TD
    subgraph "StarCraft II Environment"
        SC2["StarCraft2Env Class"] --> Units["Unit Management"]
        SC2 --> Map["Map Features"]
        SC2 --> Rewards["Reward System"]
        SC2 --> Observations["Observation Space"]
        
        Units --> Allies["Allied Units"]
        Units --> Enemies["Enemy Units"]
        
        Map --> Pathing["Pathing Grid"]
        Map --> Terrain["Terrain Height"]
        
        Rewards --> Battle["Battle Rewards"]
        Rewards --> Victory["Victory/Defeat"]
        Rewards --> Death["Unit Death Value"]
        
        Observations --> Move["Movement Features"]
        Observations --> Agent["Agent Features"]
        Observations --> EnemyObs["Enemy Features"]
        Observations --> AllyObs["Ally Features"]
        
        SC2 --> Actions["Action Space"]
        Actions --> NoOp["No-Op"]
        Actions --> Stop["Stop"]
        Actions --> Move4["Move (4 directions)"]
        Actions --> Attack["Attack Enemies"]
    end
```

Sources: [onpolicy/envs/starcraft2/StarCraft2_Env.py:63-1142]()

Key features:
- **Maps**: Various scenarios with different unit compositions and challenges
- **Partially Observable**: Agents have limited sight range and can only observe units within it
- **Observation Space**: Includes movement features, enemy/ally information, and agent's own features
- **Action Space**: Movement in four directions, stop, attack specific enemies
- **Reward Structure**: Based on damage dealt, units killed, and mission outcome

The StarCraft environment provides a complex test bed for multi-agent coordination, as agents must work together to defeat enemy units while managing their own survival.

### 2. Multi-Particle Environment (MPE)

The Multi-Particle Environment consists of simple 2D particle-world scenarios where agents interact with each other and their environment.

```mermaid
flowchart TD
    subgraph "Multi-Particle Environment"
        MPE["MPE Environment"] --> Scenarios["Scenarios"]
        MPE --> Physics["Physics Engine"]
        MPE --> Agents["Agent Types"]
        
        Scenarios --> Spread["simple_spread"]
        Scenarios --> Comm["simple_speaker_listener (Comm)"]
        Scenarios --> Ref["simple_reference"]
        
        Physics --> Position["Position"]
        Physics --> Velocity["Velocity"]
        Physics --> Collision["Collision"]
        
        Agents --> Speaker["Speaker Agent"]
        Agents --> Listener["Listener Agent"]
        Agents --> Physical["Physical Agent"]
        
        MPE --> Rewards["Reward Types"]
        Rewards --> Global["Global Reward"]
        Rewards --> Individual["Individual Rewards"]
        
        MPE --> ActionSpace["Action Space"]
        ActionSpace --> Physical["Physical Actions"]
        ActionSpace --> Communication["Communication Actions"]
    end
```

Sources: [README.md:88-100](), [onpolicy/runner/shared/mpe_runner.py:11-248](), [onpolicy/runner/separated/mpe_runner.py:16-312]()

Key features:
- **Scenarios**: 
  - `simple_spread`: Agents must cover landmarks while avoiding collisions
  - `simple_speaker_listener`: Communication scenario where speaker must guide listener
  - `simple_reference`: Cooperative reference game
- **Multi-modal Actions**: Some scenarios include physical and communication actions
- **Individual Rewards**: Agents may receive individual feedback for their actions
- **Simple Physics**: 2D physics with position, velocity, and basic collision

MPE provides simpler environments than SMAC but allows for testing different aspects of multi-agent learning, particularly communication and coordination.

### 3. Hanabi

Hanabi is a cooperative card game where players have imperfect information about their own cards but can see others' cards. The goal is to build a firework display by playing cards in the correct sequence.

```mermaid
flowchart TD
    subgraph "Hanabi Environment"
        Hanabi["Hanabi Environment"] --> GameState["Game State"]
        Hanabi --> Actions["Action Types"]
        Hanabi --> Observations["Observation Space"]
        
        GameState --> Deck["Card Deck"]
        GameState --> Hands["Player Hands"]
        GameState --> Board["Play Area"]
        GameState --> Hints["Hint Tokens"]
        GameState --> Lives["Life Tokens"]
        
        Actions --> Play["Play Card"]
        Actions --> Discard["Discard Card"]
        Actions --> GiveHint["Give Hint"]
        
        Observations --> OtherCards["Other Players' Cards"]
        Observations --> HintInfo["Received Hints"]
        Observations --> BoardState["Board State"]
        Observations --> TokenCounts["Token Counts"]
        
        Hanabi --> Reward["Team Score"]
    end
```

Sources: [README.md:76-86]()

Key features:
- **Cooperative**: Players work together to achieve the highest possible score
- **Imperfect Information**: Players cannot see their own cards
- **Communication Constraint**: Limited ability to communicate through hint tokens
- **Common Reward**: All agents receive the same team score

Hanabi challenges agents to develop efficient communication protocols and inference capabilities to achieve coordination with limited information.

### 4. Google Research Football (GRF)

Google Research Football is a reinforcement learning environment where agents control football (soccer) players in a physics-based 3D world.

```mermaid
flowchart TD
    subgraph "Google Research Football"
        GRF["GRF Environment"] --> GameState["Game State"]
        GRF --> ActionSpace["Action Space"]
        GRF --> ObservationSpace["Observation Space"]
        
        GameState --> PlayerPositions["Player Positions"]
        GameState --> BallPosition["Ball Position"]
        GameState --> GameMode["Game Mode"]
        GameState --> Score["Score"]
        
        ActionSpace --> Movement["Movement Actions"]
        ActionSpace --> BallControl["Ball Control"]
        ActionSpace --> Pass["Pass"]
        ActionSpace --> Shoot["Shoot"]
        
        ObservationSpace --> GameStateObs["Game State"]
        ObservationSpace --> SpatialFeatures["Spatial Features"]
        ObservationSpace --> PlayerFeatures["Player Features"]
        
        GRF --> Reward["Game Reward"]
        Reward --> Goals["Goals Scored"]
        Reward --> GameOutcome["Win/Loss/Draw"]
    end
```

Sources: [README.md:101-103]()

Key features:
- **Team Sport Simulation**: Agents must cooperate as a team to win against opponents
- **Complex Physics**: Realistic physics-based football simulation
- **Hierarchical Tasks**: Multiple sub-tasks involved in playing football
- **Dense/Sparse Rewards**: Can be configured with different reward structures

GRF provides a challenging environment for multi-agent coordination in a dynamic, adversarial setting.

### 5. StarCraft II (SMAC) v2

SMAC v2.0 is an extension of the original SMAC benchmark with additional features and improvements.

```mermaid
flowchart TD
    subgraph "SMAC v2 Environment"
        SMACv2["SMAC v2 Environment"] --> Distributions["Environment Distributions"]
        SMACv2 --> Features["Enhanced Features"]
        SMACv2 --> Capabilities["Unit Capabilities"]
        
        Distributions --> Fixed["Fixed Distribution"]
        Distributions --> AllTeams["All Teams Distribution"]
        Distributions --> Position["Position Distribution"]
        
        Features --> AdvancedObs["Advanced Observations"]
        Features --> EnhancedRewards["Enhanced Rewards"]
        
        Capabilities --> UnitTypes["Different Unit Types"]
        Capabilities --> Abilities["Unit Abilities"]
    end
```

Sources: [README.md:3](), [README.md:20](), [README.md:74]()

Key features:
- **Environment Distributions**: Multiple distribution types for increased variability
- **Enhanced Capabilities**: More sophisticated unit capabilities and interactions
- **Procedural Generation**: Support for generating diverse scenarios
- **Same Core Interface**: Maintains compatibility with the original SMAC interface

SMAC v2 offers more challenging and diverse scenarios while maintaining backward compatibility with the original SMAC environment.

## Environment Interface

All environments in the framework implement a common interface pattern to ensure consistency across different environment types. This standardization allows the training algorithms to work with any supported environment.

```mermaid
classDiagram
    class Environment {
        +reset() List
        +step(actions) List
        +get_obs() List
        +get_state() List
        +get_avail_actions() List
        +render() Image
        +close() None
    }
    
    class StarCraft2Env {
        +map_name: String
        +n_agents: Integer
        +episode_limit: Integer
        +reward_battle() Float
        +get_unit_by_id(id) Unit
        +get_obs_agent(agent_id) Array
        +get_state(agent_id) Array
    }
    
    class MPEEnv {
        +scenario_name: String
        +n_agents: Integer
        +episode_limit: Integer
        +get_obs() List
        +get_state() List
    }
    
    class HanabiEnv {
        +players: Integer
        +hand_size: Integer
        +get_obs() List
        +get_state() List
    }
    
    class GRFEnv {
        +scenario_name: String
        +n_agents: Integer
        +episode_limit: Integer
        +get_obs() List
        +get_state() List
    }
    
    Environment <|-- StarCraft2Env
    Environment <|-- MPEEnv
    Environment <|-- HanabiEnv
    Environment <|-- GRFEnv
```

Sources: [onpolicy/envs/starcraft2/StarCraft2_Env.py:63-1142](), [onpolicy/runner/shared/mpe_runner.py:11-249](), [onpolicy/runner/separated/mpe_runner.py:16-313]()

## Observation and State Spaces

The distinction between observations and states is important in multi-agent environments:

- **Observations**: Local information available to individual agents
- **State**: Global information about the entire environment (may not be available during execution)

This table summarizes the observation and state spaces for each environment:

| Environment | Observation Space | State Space | Centralized Value Function |
|-------------|------------------|------------|---------------------------|
| StarCraft II | Agent's view of allies, enemies, and terrain | Full information about all units and map | Optional |
| MPE | Agent's position, velocity, other visible entities | Concatenated observations or full environment state | Optional |
| Hanabi | Visible cards, hints received, game state | Full game state including all players' cards | Usually required |
| GRF | Player's view of the field, ball, and nearby players | Full game state including all players and ball | Optional |

Sources: [onpolicy/envs/starcraft2/StarCraft2_Env.py:978-1142](), [onpolicy/envs/starcraft2/StarCraft2_Env.py:1152-1325](), [onpolicy/runner/shared/mpe_runner.py:132-139]()

## Environment Integration with Runners

The environment is accessed through Runner classes that handle the training loop, data collection, and agent-environment interaction. There are two main types of runners:

1. **Shared Policy Runners**: All agents share the same policy network
2. **Separated Policy Runners**: Each agent has its own policy network

```mermaid
sequenceDiagram
    participant Runner as Runner
    participant Env as Environment
    participant Buffer as ReplayBuffer
    participant Trainer as Trainer
    
    Runner->>Env: reset()
    Env-->>Runner: initial_obs, initial_state
    
    loop For each episode
        loop For each step
            Runner->>Trainer: get_actions(obs)
            Trainer-->>Runner: actions
            Runner->>Env: step(actions)
            Env-->>Runner: next_obs, rewards, dones, info
            Runner->>Buffer: insert(obs, actions, rewards, etc.)
        end
        Runner->>Buffer: compute_returns()
        Runner->>Trainer: update_policy(buffer_data)
    end
```

Sources: [onpolicy/runner/shared/mpe_runner.py:16-94](), [onpolicy/runner/separated/mpe_runner.py:20-81]()

## Environment Configuration

Environments are configured through command-line arguments or configuration files. Key configuration parameters include:

| Parameter | Description | Applicable Environments |
|-----------|-------------|------------------------|
| `env_name` | Name of the environment to use (e.g., "StarCraft2", "MPE") | All |
| `map_name` / `scenario_name` | Specific map or scenario within the environment | SMAC, MPE, GRF |
| `episode_length` | Maximum number of steps per episode | All |
| `n_rollout_threads` | Number of parallel environments for data collection | All |
| `use_centralized_V` | Whether to use centralized value function | All |
| `use_obs_instead_of_state` | Use observations instead of state for centralized critic | All |

Sources: [README.md:35-39]()

## Summary

The multi-agent environments in this framework provide diverse challenges for testing and developing cooperative multi-agent reinforcement learning algorithms. Each environment offers unique characteristics:

- **StarCraft II**: Complex tactical combat requiring coordinated action
- **MPE**: Simpler physics-based scenarios with optional communication
- **Hanabi**: Limited information cooperative game with communication constraints
- **GRF**: Dynamic team sports simulation with hierarchical tasks
- **SMAC v2**: Enhanced version of SMAC with more diverse scenarios

These environments integrate with the MAPPO algorithm through a standardized interface, allowing for consistent training and evaluation across different domains. The framework's modular design enables researchers to focus on algorithm development while leveraging established environment implementations.

---

