<!-- source: DeepWiki mcp.deepwiki.com · repo sjtu-marl/malib · page 4 Environment Integration · fetched 2026-11-13 -->

# Environment Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/imgs/multi_round_nmdp_render.png](docs/imgs/multi_round_nmdp_render.png)
- [docs/source/api/malib.rollout.envs.rst](docs/source/api/malib.rollout.envs.rst)
- [docs/source/environments.rst](docs/source/environments.rst)

</details>



## Purpose and Scope

This document describes MALib's environment abstraction layer and integration architecture. It covers the unified environment interface, parallel execution through vectorization, and integration with supported RL environments including OpenAI Gym, OpenSpiel, PettingZoo, SMAC, and Google Research Football. 

For information about the rollout system that uses these environments, see [Training Infrastructure](#3). For algorithm-specific details, see [Algorithm Library](#5).

## Overview

MALib provides a unified environment abstraction that enables seamless integration with multiple RL environment libraries. The system supports both turn-based and simultaneous-move environments, single-agent and multi-agent scenarios, and offers automatic vectorization for parallel data collection.

```mermaid
graph TB
    subgraph "Environment Layer"
        EnvInterface["Environment<br/>(Base Interface)"]
        VectorEnv["VectorEnv<br/>(Parallel Execution)"]
    end
    
    subgraph "Environment Implementations"
        MDPEnv["MDPEnvironment<br/>malib.rollout.envs.mdp"]
        GymEnv["GymEnv<br/>malib.rollout.envs.gym"]
        OpenSpielEnv["OpenSpielEnv<br/>malib.rollout.envs.open_spiel"]
        PettingZooEnv["PettingZooEnv<br/>malib.rollout.envs.pettingzoo"]
        SC2Env["SC2Env<br/>malib.rollout.envs.sc2"]
        GRFootballEnv["GRFootballEnv<br/>malib.rollout.envs.gr_football"]
    end
    
    subgraph "External Libraries"
        ExtGym["OpenAI Gym 0.23.0"]
        ExtOpenSpiel["OpenSpiel 1.0.2+"]
        ExtPZ["PettingZoo<br/>SuperSuit 3.3.1"]
        ExtSMAC["SMAC"]
        ExtGRF["Google Research Football"]
    end
    
    subgraph "Rollout System"
        RolloutWorkerMgr["RolloutWorkerManager"]
        RolloutWorker["RolloutWorker"]
        InferenceWorker["InferenceWorkerSet"]
    end
    
    EnvInterface --> MDPEnv
    EnvInterface --> GymEnv
    EnvInterface --> OpenSpielEnv
    EnvInterface --> PettingZooEnv
    EnvInterface --> SC2Env
    EnvInterface --> GRFootballEnv
    
    GymEnv --> ExtGym
    OpenSpielEnv --> ExtOpenSpiel
    PettingZooEnv --> ExtPZ
    SC2Env --> ExtSMAC
    GRFootballEnv --> ExtGRF
    
    VectorEnv --> EnvInterface
    RolloutWorkerMgr --> RolloutWorker
    RolloutWorker --> VectorEnv
    RolloutWorker --> InferenceWorker
```

**Sources:** [docs/source/environments.rst:1-226](), [docs/source/api/malib.rollout.envs.rst:1-40](), [README.md:29-40]()

## Environment Interface

### Base Environment Class

The `Environment` base class defines the unified API that all environment implementations must follow. It uses dictionary-based interfaces where keys are agent IDs, enabling multi-agent support.

```mermaid
graph LR
    subgraph "Environment Interface"
        Props["Properties"]
        Methods["Methods"]
    end
    
    subgraph "Properties"
        PossibleAgents["possible_agents<br/>List[AgentID]"]
        ObsSpaces["observation_spaces<br/>Dict[AgentID, Space]"]
        ActSpaces["action_spaces<br/>Dict[AgentID, Space]"]
    end
    
    subgraph "Core Methods"
        Reset["reset()<br/>→ (state, observations)"]
        Step["step(actions)<br/>→ (state, obs, rewards, dones, info)"]
        TimeStep["time_step(actions)<br/>→ implementation-specific"]
    end
    
    subgraph "Utility Methods"
        EnvDone["env_done_check(dones)<br/>→ bool"]
        RecordInfo["record_episode_info_step()"]
        Seed["seed(seed)"]
    end
    
    Props --> PossibleAgents
    Props --> ObsSpaces
    Props --> ActSpaces
    
    Methods --> Reset
    Methods --> Step
    Methods --> TimeStep
    Methods --> EnvDone
    Methods --> RecordInfo
    Methods --> Seed
    
    Step --> TimeStep
    Step --> EnvDone
    Step --> RecordInfo
```

**Sources:** [docs/source/environments.rst:154-199]()

### Key Interface Components

| Component | Type | Description |
|-----------|------|-------------|
| `possible_agents` | Property | Returns list of agent IDs in the environment |
| `observation_spaces` | Property | Dict mapping agent IDs to observation spaces |
| `action_spaces` | Property | Dict mapping agent IDs to action spaces |
| `step(actions)` | Method | Advances environment by one timestep |
| `reset()` | Method | Resets environment to initial state |
| `time_step(actions)` | Method | Core stepping logic (implementation-specific) |

The `step()` method in the base class wraps `time_step()` and performs automatic bookkeeping:

```mermaid
sequenceDiagram
    participant User
    participant Step as "Environment.step()"
    participant TimeStep as "time_step()"
    participant EnvDone as "env_done_check()"
    participant Record as "record_episode_info_step()"
    
    User->>Step: actions Dict[AgentID, Any]
    Step->>Step: Increment counter
    Step->>TimeStep: Forward actions
    TimeStep-->>Step: (state, obs, rewards, dones, info)
    Step->>EnvDone: Check dones dict
    EnvDone-->>Step: __all__ done flag
    Step->>Step: Update dones if episode ended
    Step->>Record: Record episode info
    Step-->>User: (state, obs, rewards, dones, info)
```

**Sources:** [docs/source/environments.rst:166-198]()

### Dictionary-Based Agent Interaction

All environment interactions use dictionaries with agent IDs as keys:

| Return Element | Type | Description |
|----------------|------|-------------|
| `state` | `Dict[AgentID, Any]` or `None` | Global state (if available) |
| `observations` | `Dict[AgentID, Any]` | Agent-specific observations |
| `rewards` | `Dict[AgentID, float]` | Per-agent rewards |
| `dones` | `Dict[AgentID, bool]` | Per-agent done flags (includes `__all__` key) |
| `info` | `Any` | Additional metadata |

**Sources:** [docs/source/environments.rst:169-188]()

## VectorEnv: Parallel Environment Execution

### Architecture

`VectorEnv` enables parallel execution of multiple environment instances, critical for efficient data collection in distributed training.

```mermaid
graph TB
    subgraph "VectorEnv Interface"
        VecEnv["VectorEnv"]
        Config["Configuration"]
    end
    
    subgraph "Configuration Parameters"
        NumEnv["num_env_per_thread<br/>Number of parallel envs"]
        UseSubproc["use_subproc_env<br/>Subprocess vs threading"]
        BatchMode["batch_mode<br/>time_step | episode"]
    end
    
    subgraph "Execution Modes"
        Threading["Threading Mode<br/>(use_subproc_env=False)"]
        Subprocess["Subprocess Mode<br/>(use_subproc_env=True)"]
    end
    
    subgraph "Environment Instances"
        Env1["Environment Instance 1"]
        Env2["Environment Instance 2"]
        EnvN["Environment Instance N"]
    end
    
    VecEnv --> Config
    Config --> NumEnv
    Config --> UseSubproc
    Config --> BatchMode
    
    VecEnv --> Threading
    VecEnv --> Subprocess
    
    Threading --> Env1
    Threading --> Env2
    Threading --> EnvN
    
    Subprocess --> Env1
    Subprocess --> Env2
    Subprocess --> EnvN
```

**Sources:** [docs/source/environments.rst:203-226](), [docs/source/api/malib.rollout.envs.rst:33-39]()

### Rollout Configuration

VectorEnv behavior is controlled through the `rollout_config` dictionary:

```python
rollout_config = {
    "fragment_length": 2000,          # Steps per thread
    "max_step": 200,                  # Max steps per episode
    "num_eval_episodes": 10,          # Episodes for evaluation
    "num_threads": 2,                 # Number of rollout threads
    "num_env_per_thread": 10,         # Parallel envs per thread
    "num_eval_threads": 1,            # Evaluation threads
    "use_subproc_env": False,         # Subprocess vs threading
    "batch_mode": "time_step",        # Batching strategy
    "postprocessor_types": ["defaults"],
    "eval_interval": 1,               # Evaluation frequency
    "inference_server": "ray",        # local | pipe | ray
}
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_env_per_thread` | `int` | Number of parallel environments per thread |
| `use_subproc_env` | `bool` | Use subprocesses (True) or threads (False) |
| `batch_mode` | `str` | Batching mode: `"time_step"` or `"episode"` |
| `num_threads` | `int` | Number of rollout worker threads |
| `inference_server` | `str` | Inference backend: `"ray"`, `"local"`, or `"pipe"` |

**Sources:** [docs/source/environments.rst:210-225]()

## Supported Environment Implementations

### Implementation Overview

| Environment | Module | External Library | Use Cases |
|------------|--------|------------------|-----------|
| MDPEnvironment | `malib.rollout.envs.mdp` | mdp | Simple testbeds, algorithm verification |
| GymEnv | `malib.rollout.envs.gym` | OpenAI Gym 0.23.0 | Single-agent RL, control tasks |
| OpenSpielEnv | `malib.rollout.envs.open_spiel` | OpenSpiel 1.0.2+ | Game theory, multi-agent games |
| PettingZooEnv | `malib.rollout.envs.pettingzoo` | PettingZoo, SuperSuit 3.3.1 | Multi-agent RL, Atari games |
| SC2Env | `malib.rollout.envs.sc2` | SMAC | StarCraft II multi-agent tasks |
| GRFootballEnv | `malib.rollout.envs.gr_football` | Google Research Football | Multi-agent football scenarios |

**Sources:** [README.md:29-40](), [docs/source/api/malib.rollout.envs.rst:9-20]()

### MDPEnvironment

Simple Markov Decision Process environments for rapid algorithm validation.

```mermaid
graph LR
    subgraph "MDPEnvironment"
        MDPEnv["MDPEnvironment"]
        EnvDescGen["env_desc_gen()"]
    end
    
    subgraph "Available Scenarios"
        OneRoundDMDP["one_round_dmdp<br/>One-round deterministic"]
        TwoRoundDMDP["two_round_dmdp<br/>Two-round deterministic"]
        OneRoundNMDP["one_round_nmdp<br/>One-round stochastic"]
        TwoRoundNMDP["two_round_nmdp<br/>Two-round stochastic"]
        MultiRoundNMDP["multi_round_nmdp<br/>Multi-round stochastic"]
    end
    
    MDPEnv --> OneRoundDMDP
    MDPEnv --> TwoRoundDMDP
    MDPEnv --> OneRoundNMDP
    MDPEnv --> TwoRoundNMDP
    MDPEnv --> MultiRoundNMDP
```

**Usage:**
```python
from malib.rollout.envs.mdp import MDPEnvironment, env_desc_gen

# Direct instantiation
env = MDPEnvironment(env_id="one_round_mdp")

# Get environment description
env_desc = env_desc_gen(env_id="one_round_mdp")
# Returns: {
#     "creator": MDPEnvironment,
#     "possible_agents": env.possible_agents,
#     "action_spaces": env.action_spaces,
#     "observation_spaces": env.observation_spaces,
#     "config": {'env_id': env_id},
# }
```

**Sources:** [docs/source/environments.rst:13-54]()

### GymEnv

Integration with OpenAI Gym for single-agent reinforcement learning.

```mermaid
graph LR
    subgraph "GymEnv Adapter"
        GymEnv["GymEnv"]
        EnvDescGen["env_desc_gen()"]
    end
    
    subgraph "OpenAI Gym"
        ClassicControl["Classic Control<br/>(CartPole, MountainCar)"]
        BoxTwoD["Box2D<br/>(LunarLander, BipedalWalker)"]
        MuJoCo["MuJoCo<br/>(Ant, HalfCheetah, Humanoid)"]
        Atari["Atari<br/>(Breakout, Pong, etc.)"]
    end
    
    GymEnv --> ClassicControl
    GymEnv --> BoxTwoD
    GymEnv --> MuJoCo
    GymEnv --> Atari
```

**Usage:**
```python
from malib.rollout.envs.gym import GymEnv, env_desc_gen

env = GymEnv(env_id="CartPole-v1", scenario_configs={})

env_desc = env_desc_gen(env_id="CartPole-v1", scenario_configs={})
# Returns environment description dictionary
```

**Sources:** [docs/source/environments.rst:57-79](), [README.md:34]()

### OpenSpielEnv

Integration with DeepMind OpenSpiel for game-theoretic research.

**Supported Game Types:**
- N-player games (single and multi-agent)
- Zero-sum, cooperative, and general-sum
- One-shot and sequential
- Turn-taking and simultaneous-move
- Perfect and imperfect information
- Grid worlds and social dilemmas

**Usage:**
```python
from malib.rollout.envs.open_spiel import OpenSpielEnv, env_desc_gen

env = OpenSpielEnv(env_id="goofspiel")

env_desc = env_desc_gen(env_id="goofspiel")
```

**Sources:** [docs/source/environments.rst:81-104](), [README.md:33]()

### PettingZooEnv

Integration with PettingZoo for multi-agent reinforcement learning.

```mermaid
graph TB
    subgraph "PettingZooEnv"
        PZEnv["PettingZooEnv"]
        SimMode["Simulation Modes"]
        ScenarioConfigs["scenario_configs_ref.py"]
    end
    
    subgraph "Simulation Modes"
        AECEnv["AECEnv<br/>parallel_simulate=False"]
        ParallelEnv["ParallelEnv<br/>parallel_simulate=True"]
    end
    
    subgraph "Environment Domains"
        Atari["Atari<br/>Multi-player Atari 2600"]
        Butterfly["Butterfly<br/>Cooperative graphical"]
        Classic["Classic<br/>Card & board games"]
        MPE["MPE<br/>Communication tasks"]
        SISL["SISL<br/>Cooperative tasks"]
    end
    
    PZEnv --> SimMode
    SimMode --> AECEnv
    SimMode --> ParallelEnv
    
    PZEnv --> ScenarioConfigs
    
    ScenarioConfigs --> Atari
    ScenarioConfigs --> Butterfly
    ScenarioConfigs --> Classic
    ScenarioConfigs --> MPE
    ScenarioConfigs --> SISL
```

**Environment ID Format:** `{domain_id}.{scenario_id}`

**Usage:**
```python
from malib.rollout.envs.pettingzoo import PettingZooEnv
from malib.rollout.envs.pettingzoo.scenario_configs_ref import SCENARIO_CONFIGS

for env_id, scenario_configs in SCENARIO_CONFIGS.items():
    env = PettingZooEnv(env_id=env_id, scenario_configs=scenario_configs)
    action_spaces = env.action_spaces
    
    _, observations = env.reset()
    done = False
    
    while not done:
        actions = {k: action_spaces[k].sample() for k in observations.keys()}
        _, observations, rewards, dones, infos = env.step(actions)
        done = dones["__all__"]
```

**Simulation Mode Configuration:**
- Set `parallel_simulate=True` in `scenario_configs` for `ParallelEnv` mode
- Set `parallel_simulate=False` in `scenario_configs` for `AECEnv` mode

**Sources:** [docs/source/environments.rst:105-141](), [README.md:37]()

### SC2Env and GRFootballEnv

**SC2Env** integrates with SMAC (StarCraft Multi-Agent Challenge) for cooperative multi-agent tasks in StarCraft II.

**GRFootballEnv** integrates with Google Research Football for multi-agent football scenarios.

**Sources:** [README.md:36](), [README.md:35](), [docs/source/api/malib.rollout.envs.rst:18](), [docs/source/api/malib.rollout.envs.rst:20]()

## Environment Description Generator

Each environment implementation provides an `env_desc_gen()` function that returns a standardized environment description dictionary.

```mermaid
graph LR
    subgraph "env_desc_gen Function"
        Input["env_id<br/>scenario_configs"]
        Function["env_desc_gen()"]
        Output["Environment Description Dict"]
    end
    
    subgraph "Description Dictionary Structure"
        Creator["creator: Environment class"]
        PossibleAgents["possible_agents: List[AgentID]"]
        ActionSpaces["action_spaces: Dict[AgentID, Space]"]
        ObsSpaces["observation_spaces: Dict[AgentID, Space]"]
        Config["config: Dict[str, Any]"]
    end
    
    Input --> Function
    Function --> Output
    Output --> Creator
    Output --> PossibleAgents
    Output --> ActionSpaces
    Output --> ObsSpaces
    Output --> Config
```

**Standard Structure:**
```python
{
    "creator": EnvironmentClass,
    "possible_agents": env.possible_agents,
    "action_spaces": env.action_spaces,
    "observation_spaces": env.observation_spaces,
    "config": configuration_dict,
}
```

**Sources:** [docs/source/environments.rst:24-33](), [docs/source/environments.rst:70-78](), [docs/source/environments.rst:95-103]()

## Integration with Rollout System

### Rollout Worker Integration

The rollout system uses environments through the `RolloutWorker` → `VectorEnv` → `Environment` hierarchy.

```mermaid
sequenceDiagram
    participant RolloutWorkerMgr as "RolloutWorkerManager"
    participant RolloutWorker as "RolloutWorker"
    participant VectorEnv as "VectorEnv"
    participant Env as "Environment Instances"
    participant InferenceWorker as "InferenceWorkerSet"
    participant Dataset as "OfflineDataset"
    
    RolloutWorkerMgr->>RolloutWorker: Initialize with env_desc
    RolloutWorker->>VectorEnv: Create vectorized envs
    VectorEnv->>Env: Instantiate N parallel envs
    
    loop Rollout Loop
        RolloutWorker->>Env: reset()
        Env-->>RolloutWorker: observations
        
        loop Until done
            RolloutWorker->>InferenceWorker: compute_actions(observations)
            InferenceWorker-->>RolloutWorker: actions
            RolloutWorker->>Env: step(actions)
            Env-->>RolloutWorker: (state, obs, rewards, dones, info)
            RolloutWorker->>RolloutWorker: Build trajectories
        end
        
        RolloutWorker->>Dataset: Store trajectories
    end
```

**Sources:** [docs/source/environments.rst:203-207]()

### Environment Wrappers

MALib supports wrapper functionality for environment augmentation.

**GroupWrapper:** Maps agent IDs to group IDs for hierarchical agent organization.

```mermaid
graph LR
    subgraph "Wrapper System"
        BaseEnv["Base Environment"]
        Wrapper["Wrapper"]
        GroupWrapper["GroupWrapper"]
    end
    
    subgraph "Wrapper Functions"
        IDMapping["Agent ID → Group ID mapping"]
        ObsTransform["Observation transformation"]
        ActionTransform["Action transformation"]
    end
    
    BaseEnv --> Wrapper
    Wrapper --> GroupWrapper
    
    GroupWrapper --> IDMapping
    GroupWrapper --> ObsTransform
    GroupWrapper --> ActionTransform
```

**Sources:** [docs/source/environments.rst:200-201]()

## Creating Custom Environments

### Required Implementations

To create a custom environment, implement the following interface:

| Component | Type | Required | Description |
|-----------|------|----------|-------------|
| `possible_agents` | Property | Yes | Return list of agent IDs |
| `observation_spaces` | Property | Yes | Return dict of observation spaces |
| `action_spaces` | Property | Yes | Return dict of action spaces |
| `time_step(actions)` | Method | Yes | Core stepping logic |
| `reset()` | Method | Inherited | Resets environment (can override) |
| `step(actions)` | Method | Inherited | Wraps `time_step()` (usually don't override) |

### Custom Environment Template

```mermaid
graph TB
    subgraph "Custom Environment Implementation"
        BaseClass["Environment<br/>(Base Class)"]
        CustomEnv["CustomEnvironment<br/>(Your Implementation)"]
    end
    
    subgraph "Required Properties"
        PropAgents["possible_agents<br/>@property"]
        PropObs["observation_spaces<br/>@property"]
        PropAct["action_spaces<br/>@property"]
    end
    
    subgraph "Required Methods"
        TimeStep["time_step(actions)<br/>Core logic implementation"]
    end
    
    subgraph "Optional Overrides"
        Reset["reset()<br/>Custom reset logic"]
        EnvDone["env_done_check(dones)<br/>Custom termination logic"]
    end
    
    BaseClass --> CustomEnv
    CustomEnv --> PropAgents
    CustomEnv --> PropObs
    CustomEnv --> PropAct
    CustomEnv --> TimeStep
    CustomEnv -.optional.-> Reset
    CustomEnv -.optional.-> EnvDone
```

**Key Implementation Points:**

1. **Agent Dictionary Interface:** All inputs/outputs use `Dict[AgentID, value]` format
2. **Done Checking:** Include `"__all__"` key in dones dictionary
3. **State vs Observation:** Return state only if global state is available
4. **Episode Recording:** The base `step()` method automatically handles episode info recording

**Sources:** [docs/source/environments.rst:154-199]()

### Environment Registration Flow

```mermaid
graph LR
    subgraph "Custom Environment"
        Impl["CustomEnvironment<br/>Implementation"]
        DescGen["env_desc_gen()<br/>Description Generator"]
    end
    
    subgraph "Registration"
        EnvDesc["Environment Description"]
        Creator["creator field"]
        Metadata["Spaces + Config"]
    end
    
    subgraph "Usage in Scenario"
        ScenarioConfig["Scenario Config<br/>env_description field"]
        Runner["Runner"]
        RolloutMgr["RolloutWorkerManager"]
    end
    
    Impl --> DescGen
    DescGen --> EnvDesc
    EnvDesc --> Creator
    EnvDesc --> Metadata
    
    EnvDesc --> ScenarioConfig
    ScenarioConfig --> Runner
    Runner --> RolloutMgr
    RolloutMgr --> Creator
```

**Sources:** [docs/source/environments.rst:154-158]()

## Summary

MALib's environment integration layer provides:

1. **Unified Interface:** Dictionary-based API supporting single and multi-agent scenarios
2. **Automatic Vectorization:** Parallel environment execution via `VectorEnv`
3. **Multiple Backends:** Support for 6+ environment libraries through adapters
4. **Flexible Configuration:** Runtime configuration through `rollout_config` and `scenario_configs`
5. **Extensibility:** Clear interface for custom environment implementations

The environment layer abstracts over diverse external libraries while maintaining a consistent internal API, enabling algorithm implementations to work uniformly across all supported environments.

**Sources:** [docs/source/environments.rst:1-226](), [README.md:29-40](), [docs/source/api/malib.rollout.envs.rst:1-40]()

---

