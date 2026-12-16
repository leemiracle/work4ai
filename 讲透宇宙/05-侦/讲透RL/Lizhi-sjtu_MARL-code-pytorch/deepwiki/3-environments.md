<!-- source: DeepWiki mcp.deepwiki.com · repo Lizhi-sjtu/MARL-code-pytorch · page 3 Environments · fetched 2026-12-07 -->

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [1.MAPPO_MPE/README.md](1.MAPPO_MPE/README.md)
- [2.MAPPO_SMAC/README.md](2.MAPPO_SMAC/README.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the two multi-agent reinforcement learning environments used throughout the MARL-code-pytorch repository: **Multi-Agent Particle Environment (MPE)** and **StarCraft Multi-Agent Challenge (SMAC)**. These environments serve as testing platforms for the five implemented algorithms (MAPPO, MADDPG, MATD3, QMIX, VDN).

This page focuses on the high-level characteristics, action space requirements, and algorithm-environment relationships. For detailed information about specific environments, see:
- MPE environment details and scenarios: [MPE: Multi-Agent Particle Environment](#3.1)
- SMAC environment details and maps: [SMAC: StarCraft Multi-Agent Challenge](#3.2)
- MPE modifications for action space flexibility: [MPE Environment Modifications](#3.3)

## Environment Overview

The repository utilizes two distinct multi-agent environments, each designed for different types of cooperative tasks:

| Environment | Source Repository | Primary Use Case | Action Space | Complexity Level |
|-------------|------------------|------------------|--------------|------------------|
| **MPE** | [openai/multiagent-particle-envs](https://github.com/openai/multiagent-particle-envs) | Simple cooperative tasks with particle agents | Discrete or Continuous (modified) | Low to Medium |
| **SMAC** | [oxwhirl/smac](https://github.com/oxwhirl/smac) | Complex military tactics in StarCraft II | Discrete only | High |

Both environments support multi-agent cooperative scenarios where agents must coordinate to achieve shared objectives. The key architectural difference is that MPE has been modified in this repository to support both discrete and continuous action spaces, while SMAC exclusively uses discrete actions.

**Sources:** [README.md:10-11](), [1.MAPPO_MPE/README.md:17](), [2.MAPPO_SMAC/README.md:19]()

## Environment-Algorithm Mapping

The following diagram illustrates how the five implemented algorithms map to the two environments, with action space requirements as the primary determining factor:

```mermaid
graph TB
    subgraph Algorithms["Algorithm Implementations"]
        MAPPO_MPE["1.MAPPO_MPE<br/>MAPPO_MPE_main.py"]
        MAPPO_SMAC["2.MAPPO_SMAC<br/>MAPPO_SMAC_main.py"]
        QMIX_VDN["3.QMIX_VDN_SMAC<br/>QMIX_SMAC_main.py"]
        MADDPG_MATD3["4.MADDPG_MATD3_MPE<br/>MADDPG_MATD3_main.py"]
    end
    
    subgraph Environments["Environment Backends"]
        MPE_Discrete["MPE Environment<br/>discrete=True"]
        MPE_Continuous["MPE Environment<br/>discrete=False"]
        SMAC_Env["SMAC Environment<br/>StarCraft II Backend"]
    end
    
    subgraph ActionSpace["Action Space Type"]
        Discrete["Discrete Actions"]
        Continuous["Continuous Actions"]
    end
    
    MAPPO_MPE --> MPE_Discrete
    MADDPG_MATD3 --> MPE_Continuous
    MAPPO_SMAC --> SMAC_Env
    QMIX_VDN --> SMAC_Env
    
    MPE_Discrete --> Discrete
    MPE_Continuous --> Continuous
    SMAC_Env --> Discrete
```

**Diagram: Algorithm-Environment Mapping with Action Space Configuration**

This mapping reveals a strategic design pattern:
- **MPE-based implementations** (directories 1 and 4) leverage the environment's flexibility to test both discrete and continuous control algorithms
- **SMAC-based implementations** (directories 2 and 3) focus on complex discrete action scenarios
- **MAPPO** is uniquely tested across both environments, demonstrating its versatility

**Sources:** [README.md:14-24](), [1.MAPPO_MPE/README.md:9](), [2.MAPPO_SMAC/README.md:9-12]()

## Action Space Architecture

A critical architectural feature of this repository is the support for both discrete and continuous action spaces. The following table summarizes how each environment handles action spaces:

| Environment | Native Action Space | Modified Support | Instantiation Parameter |
|-------------|---------------------|------------------|------------------------|
| **MPE** | Continuous | Both discrete and continuous | `discrete=True` or `discrete=False` |
| **SMAC** | Discrete | Discrete only | N/A (always discrete) |

### MPE Action Space Instantiation Pattern

The MPE environment in this repository has been modified to support both action space types through a `discrete` boolean parameter. The following diagram shows how this parameter propagates through the environment creation process:

```mermaid
graph LR
    subgraph MainScript["Main Script"]
        MPE_Main["MAPPO_MPE_main.py<br/>or<br/>MADDPG_MATD3_main.py"]
    end
    
    subgraph MakeEnv["make_env.py"]
        MakeEnvFunc["make_env function<br/>scenario_name, discrete"]
        DiscreteParam["discrete parameter"]
    end
    
    subgraph EnvClass["environment.py"]
        MultiAgentEnv["MultiAgentEnv class"]
        ActionSpace["action_space attribute"]
    end
    
    subgraph ActionTypes["Action Space Types"]
        DiscreteSpace["gym.spaces.Discrete"]
        BoxSpace["gym.spaces.Box"]
    end
    
    MPE_Main -->|"make_env('simple_spread', discrete=True/False)"| MakeEnvFunc
    MakeEnvFunc --> DiscreteParam
    DiscreteParam -->|"passed to"| MultiAgentEnv
    MultiAgentEnv -->|"discrete=True"| DiscreteSpace
    MultiAgentEnv -->|"discrete=False"| BoxSpace
    DiscreteSpace --> ActionSpace
    BoxSpace --> ActionSpace
```

**Diagram: MPE Environment Instantiation with Action Space Selection**

The `discrete` parameter enables algorithm developers to instantiate the same environment with different action space paradigms:
- `make_env('simple_spread', discrete=True)` creates a discrete action space version for MAPPO
- `make_env('simple_spread', discrete=False)` creates a continuous action space version for MADDPG/MATD3

**Sources:** [README.md:27-36](), [1.MAPPO_MPE/README.md:17]()

## Environment Dependencies and Requirements

Each environment requires specific dependencies for proper operation:

### MPE Environment Dependencies

```
gym==0.10.5
numpy==1.19.4
python==3.7.9
```

The MPE environment interfaces through OpenAI Gym and requires a specific older version (0.10.5) due to compatibility requirements with the modified environment code. The environment must be installed from the [openai/multiagent-particle-envs](https://github.com/openai/multiagent-particle-envs) repository with the modifications described in [MPE Environment Modifications](#3.3).

**Sources:** [1.MAPPO_MPE/README.md:12-17](), [README.md:9]()

### SMAC Environment Dependencies

```
numpy==1.19.4
python==3.7.9
pytorch==1.12.0
```

SMAC requires installation of the StarCraft II game client and the SMAC Python package from [oxwhirl/smac](https://github.com/oxwhirl/smac). Unlike MPE, SMAC does not use the Gym interface directly and instead provides its own environment API.

**Sources:** [2.MAPPO_SMAC/README.md:14-19]()

## Environment Selection Strategy

The following table summarizes when to use each environment based on algorithm characteristics:

| Algorithm Type | Action Space | Recommended Environment | Directory |
|---------------|--------------|------------------------|-----------|
| On-policy (MAPPO) | Discrete | MPE or SMAC | `1.MAPPO_MPE/` or `2.MAPPO_SMAC/` |
| Off-policy deterministic policy gradient (MADDPG, MATD3) | Continuous | MPE | `4.MADDPG_MATD3_MPE/` |
| Off-policy value decomposition (QMIX, VDN) | Discrete | SMAC | `3.QMIX_VDN_SMAC/` |

**Decision factors:**
- **Action space type**: Continuous control algorithms require MPE with `discrete=False`
- **Environment complexity**: SMAC provides more complex scenarios suitable for testing scalability
- **Homogeneity**: MPE scenarios typically have homogeneous agents with identical observation/action spaces
- **Heterogeneity**: SMAC supports heterogeneous agent teams (e.g., different unit types in `2s_3z` map)

**Sources:** [README.md:14-24](), [1.MAPPO_MPE/README.md:2-3]()

## Environment Access Patterns

The following diagram illustrates the common pattern for environment instantiation and interaction across all implementations:

```mermaid
graph TB
    subgraph Init["Initialization Phase"]
        SetSeed["Set random seeds<br/>seed, np.random.seed, torch.manual_seed"]
        CreateEnv["Create environment instance<br/>make_env or SMACEnv"]
        GetDims["Extract dimensions<br/>obs_dim, action_dim, N_agents"]
    end
    
    subgraph Episode["Episode Execution"]
        Reset["env.reset"]
        GetObs["Receive observations<br/>obs, state"]
        SelectAction["Agent selects actions"]
        Step["env.step actions"]
        GetReward["Receive reward, next_obs, done"]
        CheckDone{"Episode done?"}
    end
    
    subgraph Cleanup["Cleanup"]
        CloseEnv["env.close"]
    end
    
    SetSeed --> CreateEnv
    CreateEnv --> GetDims
    GetDims --> Reset
    Reset --> GetObs
    GetObs --> SelectAction
    SelectAction --> Step
    Step --> GetReward
    GetReward --> CheckDone
    CheckDone -->|"No"| GetObs
    CheckDone -->|"Yes"| Reset
    Reset --> CloseEnv
```

**Diagram: Standard Environment Interaction Loop**

Both MPE and SMAC follow this standard reinforcement learning environment interface pattern, though the specific method signatures and return values differ slightly between implementations. The key commonality is the reset-step-done cycle that all implementations follow.

**Sources:** [1.MAPPO_MPE/README.md:6](), [2.MAPPO_SMAC/README.md:6]()

## Environment Characteristics Summary

The table below provides a comprehensive comparison of the two environments across key dimensions:

| Characteristic | MPE | SMAC |
|----------------|-----|------|
| **Observation Type** | Low-dimensional vectors | High-dimensional state + local observations |
| **Observation Space** | Continuous values | Mixed (unit features, terrain, etc.) |
| **Communication** | Implicit through observations | Implicit through observations |
| **Reward Structure** | Dense (per-step) | Sparse (win/loss) |
| **Episode Length** | Fixed (typically 25 steps) | Variable (until win/loss/timeout) |
| **State Representation** | Concatenated agent observations | Global game state |
| **Partial Observability** | Limited (local sensing radius) | High (fog of war) |
| **Agent Count** | Configurable (typically 3-10) | Map-dependent (3-27+) |
| **Agent Types** | Homogeneous | Can be heterogeneous |

These characteristics influence algorithm design choices and performance. For example:
- MPE's dense rewards make it suitable for algorithms that benefit from frequent feedback
- SMAC's sparse rewards and longer episodes test an algorithm's ability to perform credit assignment over extended time horizons
- MPE's homogeneous agents simplify parameter sharing
- SMAC's heterogeneous agents (in maps like `2s_3z`) require more sophisticated agent representation strategies

**Sources:** [1.MAPPO_MPE/README.md:2-3](), [2.MAPPO_SMAC/README.md:1-2]()

---

