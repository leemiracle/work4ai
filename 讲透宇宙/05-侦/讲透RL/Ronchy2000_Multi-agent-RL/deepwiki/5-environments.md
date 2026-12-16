<!-- source: DeepWiki mcp.deepwiki.com · repo Ronchy2000/Multi-agent-RL · page 5 Environments · fetched 2026-12-07 -->

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MADDPG_Continous/README.md](MADDPG_Continous/README.md)
- [MADDPG_Continous/README_EN.md](MADDPG_Continous/README_EN.md)
- [MATD3_Continous/readme.md](MATD3_Continous/readme.md)
- [MATD3_Continous/readme_en.md](MATD3_Continous/readme_en.md)
- [README.md](README.md)
- [README_en.md](README_en.md)
- [RL_Learning-main/scripts/Chapter6_Stochastic_approximation/Robbins-Monro algorithm.py](RL_Learning-main/scripts/Chapter6_Stochastic_approximation/Robbins-Monro algorithm.py)
- [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py](RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py)
- [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/2.n-step Sarsa.py](RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/2.n-step Sarsa.py)
- [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/3.Q-learning.py](RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/3.Q-learning.py)
- [RL_Learning-main/scripts/grid_env.py](RL_Learning-main/scripts/grid_env.py)

</details>



This page provides an overview of the simulation environments used throughout the repository for training and evaluating reinforcement learning agents. The codebase utilizes two primary environment categories: a custom **Grid World** environment for foundational RL algorithms, and **PettingZoo Multi-Particle Environments (MPE)** for multi-agent scenarios. For detailed implementation specifics, see page 5.1 (Grid World Environment) and page 5.2 (PettingZoo Multi-Particle Environments).

## Environment Architecture Overview

The repository employs distinct environments based on the complexity and learning paradigm:

**Environment-to-Algorithm Mapping**

```mermaid
graph TB
    subgraph "Foundational RL (RL_Learning-main)"
        GridEnv["GridEnv (grid_env.py)"]
        Render["Render (render.py)"]
        GridEnv -->|"visualization"| Render
    end

    subgraph "Multi-Agent RL"
        PZ["pettingzoo.mpe (v1.25.0)"]
        CustomTag["envs/simple_tag_env.py"]
        CustomDyn["envs/custom_agents_dynamics.py"]
        PZ -->|"base class"| CustomTag
        CustomTag -->|"physics"| CustomDyn
    end

    subgraph "Foundational Algorithms"
        Basic["ValueIteration / PolicyIteration\nMC / SARSA / Q-learning"]
        Deep["DQN / REINFORCE / ActorCritic"]
    end

    subgraph "MARL Algorithms"
        MADDPG["MADDPG_agent (MADDPG_Continous)"]
        MATD3["MATD3_agent (MATD3_Continous)"]
        HAPPO["HAPPO (HAPPO-MAPPO_Continous_Heterogeneous)"]
        MAPPO["MAPPO (MAPPO_Continous_Homogeneous)"]
    end

    GridEnv --> Basic
    GridEnv --> Deep
    CustomTag --> MADDPG
    CustomTag --> MATD3
    CustomTag --> HAPPO
    CustomTag --> MAPPO
```

Sources: [README.md:39-82](), [RL_Learning-main/scripts/grid_env.py:1-209](), [MADDPG_Continous/README.md:184-200]()

## Environment Comparison

| Feature | Grid World | Multi-Particle Environments |
|---------|-----------|---------------------------|
| **Implementation** | Custom (`grid_env.GridEnv`) | PettingZoo MPE (modified) |
| **State Space** | Discrete (5×5 grid = 25 states) | Continuous 2D positions |
| **Action Space** | Discrete (5 actions: ↑↓←→●) | Continuous (2D force vectors) |
| **Observation Type** | Fully observable | Partially observable (agent-centric) |
| **Agent Count** | Single agent | Multiple agents (3-4 typical) |
| **Primary Use Cases** | DP, MC, TD, Function Approximation | MADDPG, MATD3, HAPPO, MAPPO |
| **Coordinate System** | Grid-based (row, col) | Continuous (x, y) |
| **Physics** | Deterministic transitions | Simulated dynamics with damping |
| **Random Seed Support** | Yes (`seed=42` default) | Yes (configurable per run) |

**Sources:** [RL_Learning-main/scripts/grid_env.py:32-89](), [MADDPG_Continous/envs/simple_tag_env.py](), [MATD3_Continous/readme.md:67-77]()

## Grid World Environment Structure

The `GridEnv` class implements a discrete navigation environment compatible with Gymnasium (formerly OpenAI Gym):

**GridEnv Internal Structure**

```mermaid
graph LR
    subgraph "GridEnv (grid_env.py)"
        ActionSpace["action_space\nspaces.Discrete(5)"]
        ObsSpace["observation_space\nspaces.Dict(agent, target, barrier)"]
        RewardList["reward_list\n[other, target, forbidden, overflow]"]
        Psa["Psa: ndarray (25,5,25)\nP(s_prime|s,a)"]
        Rsa["Rsa: ndarray (25,5,4)\nP(r|s,a)"]
        action_to_direction["action_to_direction\nDict[int, np.ndarray]"]
    end

    subgraph "Coordinate Encoding"
        Grid["Grid (x,y)\nx=column, y=row"]
        StateIdx["state = y*size + x\npos2state() / state2pos()"]
    end

    subgraph "Visualization"
        RenderObj["render_ : Render\n(render.py)"]
        Matplotlib["matplotlib"]
    end

    ActionSpace --> Psa
    ActionSpace --> Rsa
    ObsSpace --> Psa
    RewardList --> Rsa
    Grid --> StateIdx
    StateIdx --> Psa
    RenderObj --> Matplotlib
```

Sources: [RL_Learning-main/scripts/grid_env.py:32-98](), [RL_Learning-main/scripts/grid_env.py:128-153]()

### GridEnv Coordinate System

The Grid World uses a specific coordinate convention:

- **Coordinate origin**: Top-left corner (0, 0)
- **X-axis**: Increases rightward (columns)
- **Y-axis**: Increases downward (rows)
- **State indexing**: `state = y * size + x`, implemented in `pos2state()` [RL_Learning-main/scripts/grid_env.py:146-152]()
- **Position representation**: `[x, y]` as `np.ndarray`

The `action_to_direction` dict [RL_Learning-main/scripts/grid_env.py:81-92]() maps integer actions to coordinate offsets:

| Action Index | Direction | Offset `[dx, dy]` |
|---|---|---|
| 0 | up | `[0, -1]` |
| 1 | right | `[1, 0]` |
| 2 | down | `[0, 1]` |
| 3 | left | `[-1, 0]` |
| 4 | stay | `[0, 0]` |

Sources: [RL_Learning-main/scripts/grid_env.py:23-31](), [RL_Learning-main/scripts/grid_env.py:81-92](), [README.md:56-61]()

### GridEnv Key Methods

| Method | Signature | Purpose | Returns |
|--------|-----------|---------|---------|
| `reset` | `reset(seed, options)` | Initialize episode; agent moves to `[0,0]` | `observation`, `info` |
| `step` | `step(action)` | Execute action, transition state | `observation`, `reward`, `terminated`, `truncated`, `info` |
| `render` | `render(t, block)` | Show or save current frame via `Render` | `None` |
| `state2pos` | `state2pos(state: int)` | Convert flat state index → `[x, y]` | `np.ndarray` |
| `pos2state` | `pos2state(pos: np.ndarray)` | Convert `[x, y]` → flat state index | `int` |
| `psa_rsa_init` | `psa_rsa_init()` | Build `Psa` and `Rsa` transition matrices | `None` |

Sources: [RL_Learning-main/scripts/grid_env.py:99-125](), [RL_Learning-main/scripts/grid_env.py:136-152](), [RL_Learning-main/scripts/grid_env.py:154-206]()

### GridEnv Reward Structure

The reward function is configured via `reward_list` at construction time. The default is `[0, 1, -10, -10]` [RL_Learning-main/scripts/grid_env.py:68]().

| Index | Condition | Default Value |
|-------|-----------|---------------|
| 0 | Normal cell transition | `0` |
| 1 | Reaching target location | `+1` |
| 2 | Entering a forbidden cell | `-10` |
| 3 | Attempting to exit grid boundaries | `-10` |

The `Rsa` matrix (shape `(state_size, action_size, 4)`) stores `P(reward_index | state, action)`. At each `(state, action)` pair, exactly one index is set to 1.0. The `step()` method looks up the active reward index via `Rsa[pos2state(agent_location), action]` [RL_Learning-main/scripts/grid_env.py:106-115]().

Sources: [RL_Learning-main/scripts/grid_env.py:58-72](), [RL_Learning-main/scripts/grid_env.py:154-206]()

## Multi-Particle Environments (MPE)

The multi-agent algorithms utilize modified PettingZoo MPE environments, specifically customized for predator-prey scenarios:

**PettingZoo MPE Extension Architecture**

```mermaid
graph TB
    subgraph "pettingzoo.mpe (v1.25.0)"
        PZCore["simple_tag_v3"]
        PZSpread["simple_spread_v3"]
        PZAdv["simple_adversary_v3"]
    end

    subgraph "Custom Extensions (envs/)"
        CustomTag["simple_tag_env.py\n(MADDPG_Continous and MATD3_Continous)"]
        CustomDyn["custom_agents_dynamics.py"]
        CustomRewards["Modified reward function\n(adversary capture reward)"]
    end

    subgraph "Observation and Action Spaces"
        ContObs["Continuous obs: positions, velocities\nrelative landmark/agent positions"]
        ContAct["Continuous actions: force [fx, fy]\nrange [-1, 1]"]
    end

    subgraph "Physics Parameters"
        PhysicsParams["world_size=2.5\ndt=0.1s\ndamping=0.2\ncontact_force=1e2\ncontact_margin=1e-3"]
    end

    PZCore -->|"base"| CustomTag
    CustomTag -->|"uses"| CustomDyn
    CustomTag -->|"overrides"| CustomRewards
    CustomTag --> ContObs
    CustomTag --> ContAct
    CustomDyn --> PhysicsParams
```

Sources: [MADDPG_Continous/README.md:7-13](), [MADDPG_Continous/README.md:184-200](), [MATD3_Continous/readme.md:1-25]()

### MPE Environment Scenarios

Three primary scenarios are referenced throughout the codebase:

#### simple_tag_v3 (Predator-Prey)
- **Agents**: 3 adversaries (predators) + 1 good agent (prey)
- **Objective**: Adversaries cooperatively tag the good agent; good agent evades
- **Observation dim**: Varies by agent (position, velocity, relative positions)
- **Action dim**: 2 (continuous force in x, y)
- **World size**: 2.5 units (customizable)
- **Episode termination**: Time limit (25 steps default)

#### simple_spread_v3 (Cooperative Navigation)
- **Agents**: 3 agents + 3 landmarks
- **Objective**: Each agent reaches a unique landmark with minimal collisions
- **Reward**: Negative distance to nearest landmark + collision penalty

#### simple_adversary_v3 (Mixed Cooperation/Competition)
- **Agents**: 2 good agents + 1 adversary
- **Objective**: Good agents reach target landmark; adversary prevents them
- **Reward structure**: Mixed cooperative and competitive objectives

Sources: [README.md:81-98](), [MADDPG_Continous/README.md:15-22](), [MATD3_Continous/readme.md:69-77]()

### MPE Custom Modifications

The repository includes significant customizations to the base MPE environments:

| Modification | File | Purpose |
|---|---|---|
| Reward function | `envs/simple_tag_env.py` | Optimize adversary cooperation for capture |
| Agent dynamics | `envs/custom_agents_dynamics.py` | Tunable physics (damping, contact force) |
| World size | Environment initialization | Configurable arena dimensions (default 2.5) |
| Physics parameters | `custom_agents_dynamics.py` | Damping (0.2), contact force (1e2), timestep (0.1s) |

> The official PettingZoo reward configuration cannot train effective capture behaviors. Both MADDPG and MATD3 modules override the adversary reward function.

Sources: [MADDPG_Continous/README.md:24-27](), [MADDPG_Continous/README.md:184-200](), [MATD3_Continous/readme.md:22-24]()

### MPE Environment Interface

The MPE environments follow the PettingZoo parallel API:

**PettingZoo Parallel API Lifecycle**

```mermaid
graph LR
    Init["parallel_env()"]
    Reset["env.reset(seed)\n→ Dict[agent_id, obs]"]
    Step["env.step(actions)\n→ obs, rewards,\n  dones, truncations, infos"]
    Render["env.render()"]
    Close["env.close()"]

    Init --> Reset
    Reset --> Step
    Step --> Step
    Step --> Render
    Step --> Close
```

All dictionaries are keyed by `agent_id` strings (e.g. `"adversary_0"`, `"agent_0"`). The `dim_info` dict and `action_bound` values are extracted at environment setup time and used to configure agent network input/output dimensions.

Sources: [MADDPG_Continous/README.md:148-183](), [MATD3_Continous/readme.md:158-193]()

### MPE Physics Configuration

The custom dynamics in `custom_agents_dynamics.py` provide tunable simulation parameters:

| Parameter | Default Value | Effect |
|-----------|---------------|--------|
| `world_size` | 2.5 units | Arena dimensions for agent movement |
| `dt` (timestep) | 0.1 seconds | Temporal resolution of physics simulation |
| `damping` | 0.2 | Friction coefficient affecting agent inertia |
| `contact_force` | 1e2 | Magnitude of collision response forces |
| `contact_margin` | 1e-3 | Distance threshold for collision detection |

These parameters directly influence:
- **Agent responsiveness**: Lower damping = more inertia
- **Collision handling**: Higher contact force = stronger repulsion
- **Training stability**: Timestep affects action impact duration

Sources: [MADDPG_Continous/README.md:184-200](), [MATD3_Continous/readme.md:195-203]()

## Environment Integration with Training

Both environment types integrate with training loops through consistent interfaces:

**Training Loop and Environment Interaction**

```mermaid
graph TB
    Params["main_parameters.py\nenv_name / seed / episode_num"]
    EnvSetup["env = parallel_env()\nenv.reset(seed=seed)"]

    subgraph "Episode Loop"
        GetObs["obs = env.reset()"]
        SelectAction["actions = MADDPG_agent.choose_action(obs)"]
        EnvStep["next_obs, rewards,\ndones, _ = env.step(actions)"]
        Store["buffer.add(transition)"]

        GetObs --> SelectAction
        SelectAction --> EnvStep
        EnvStep --> Store
        Store --> SelectAction
    end

    Checkpoint["./models/\n{timestamp}_agent_N_actor.pth"]
    Eval["main_evaluate.py"]

    Params --> EnvSetup
    EnvSetup --> GetObs
    EnvStep --> Checkpoint
    Checkpoint --> Eval
```

Sources: [MADDPG_Continous/README.md:148-183](), [MATD3_Continous/readme.md:158-189]()

### Environment Selection and Configuration

Environment setup varies by algorithm module:

**Basic RL Algorithms (RL_Learning-main):**
```python
# Example from Chapter7 Sarsa
grid = GridEnv(size=5, 
               target=[2, 3],
               forbidden=[[1, 1], [2, 1], [2, 2], [1, 3], [3, 3], [1, 4]],
               render_mode='')
```

**Multi-Agent Algorithms (MADDPG/MATD3/HAPPO/MAPPO):**
```python
# Configured in main_parameters.py
env_name = 'simple_tag_v3'  # Options: simple_adversary_v3, simple_spread_v3
seed = None  # Set integer for reproducibility
```

Sources: [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py:131-133](), [MADDPG_Continous/README.md:148-158](), [MATD3_Continous/readme.md:160-169]()

## Environment Observation and Action Spaces

### GridEnv Spaces

`observation_space` is a `spaces.Dict` with three keys, each a 2D integer `spaces.Box` [RL_Learning-main/scripts/grid_env.py:73-79]():

| Key | Shape | Description |
|-----|-------|-------------|
| `"agent"` | `(2,)` int | Current agent position `[x, y]` |
| `"target"` | `(2,)` int | Target location `[x, y]` |
| `"barrier"` | `(2,)` int | One forbidden cell `[x, y]` |

`action_space` is `spaces.Discrete(5, seed=42)` [RL_Learning-main/scripts/grid_env.py:56]() — actions 0–4 mapped via `action_to_direction`.

Sources: [RL_Learning-main/scripts/grid_env.py:54-83]()

### MPE Spaces

Observation and action dimensions vary per agent and scenario. The training scripts extract these at startup into `dim_info` (a dict mapping agent IDs to `[obs_dim, act_dim]`) and `action_bound`.

**Per-agent observation components:**
- Own position: 2D continuous `[x, y]`
- Own velocity: 2D continuous `[vx, vy]`
- Relative positions to other agents: `n_agents × 2` dimensions
- Relative positions to landmarks: `n_landmarks × 2` dimensions

**Per-agent action space:**
- Physical force: continuous `[fx, fy]` in `[-1, 1]`

Sources: [MADDPG_Continous/README.md:68-82](), [MATD3_Continous/readme.md:69-77]()

## Version Compatibility and Installation

### PettingZoo Version Requirements

The multi-agent environments require specific PettingZoo versions:

- **Original development**: PettingZoo 1.24.4 (from GitHub source)
- **Current compatible version**: PettingZoo 1.25.0 (PyPI)
- **Note**: MPE has been separated into standalone MPE2 package

**Installation command:**
```bash
pip install pettingzoo==1.25.0
```

Alternatively, use the provided setup script:
```bash
python utils/setupPettingzoo.py
```

**Sources:** [MADDPG_Continous/README.md:120-133](), [MATD3_Continous/readme.md:140-153](), [README.md:13-14]()

### Environment Dependencies

| Environment | Key Dependencies |
|-------------|-----------------|
| **GridEnv** | `gymnasium>=0.26`, `numpy`, `matplotlib` |
| **MPE** | `pettingzoo[mpe]==1.25.0`, `numpy`, `pygame` (for rendering) |

**Sources:** [RL_Learning-main/scripts/grid_env.py:4-10](), [MADDPG_Continous/README.md:69-133]()

---

