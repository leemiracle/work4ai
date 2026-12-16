<!-- source: DeepWiki mcp.deepwiki.com · repo AVSLab/bsk_rl · page 9 Multi-Agent Systems · fetched 2026-12-07 -->

# Multi-Agent Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/release_notes.rst](docs/source/release_notes.rst)
- [examples/communication_action.ipynb](examples/communication_action.ipynb)
- [src/bsk_rl/act/discrete_actions.py](src/bsk_rl/act/discrete_actions.py)
- [src/bsk_rl/comm/__init__.py](src/bsk_rl/comm/__init__.py)
- [src/bsk_rl/comm/communication.py](src/bsk_rl/comm/communication.py)
- [src/bsk_rl/gym.py](src/bsk_rl/gym.py)
- [tests/unittest/comm/test_communication.py](tests/unittest/comm/test_communication.py)
- [tests/unittest/test_gym_env.py](tests/unittest/test_gym_env.py)

</details>



This document covers the multi-agent capabilities in `bsk_rl`, focusing on how multiple satellites can be controlled cooperatively or competitively in a single environment. The primary interface for multi-agent scenarios is the `ConstellationTasking` environment, which implements the PettingZoo Parallel API. This page provides an overview of multi-agent environment configuration, meta-agent groupings, inter-satellite communication basics, and asynchronous control mechanisms.

For detailed information about specific communication methods, see [Communication Methods](#9.1). For asynchronous control and semi-MDP handling, see [Asynchronous Agent Control](#9.3). For RLlib-specific multi-agent training, see [RLlib Integration](#10).

---

## ConstellationTasking Environment

The `ConstellationTasking` class extends `GeneralSatelliteTasking` to implement the PettingZoo Parallel API, enabling standard multi-agent RL algorithms to train on satellite tasking problems. Unlike `GeneralSatelliteTasking`, which returns joint observations and rewards as tuples, `ConstellationTasking` returns dictionaries keyed by agent names.

**Key Features:**
- **PettingZoo Parallel API:** Compatible with multi-agent RL libraries like RLlib, PettingZoo, and others
- **Agent Lifecycle Management:** Tracks active, dead, and newly dead agents
- **Meta-Agent Support:** Groups satellites into hierarchical agents with concatenated spaces
- **Per-Agent Rewards:** Distributes global rewards to individual agents based on their satellites

### Basic Usage

```python
from bsk_rl import ConstellationTasking
from bsk_rl.sats import ImagingSatellite

env = ConstellationTasking(
    satellites=[
        ImagingSatellite("sat_0", sat_args),
        ImagingSatellite("sat_1", sat_args),
        ImagingSatellite("sat_2", sat_args),
    ],
    scenario=scenario,
    rewarder=rewarder,
    communicator=communicator,
)

obs, info = env.reset()
# obs: dict[str, np.ndarray] keyed by agent names
# info: dict[str, dict] keyed by agent names, plus "__common__"
```

Sources: [src/bsk_rl/gym.py:600-636]()

---

### ConstellationTasking Data Flow

```mermaid
sequenceDiagram
    participant Policy as "Multi-Agent Policy"
    participant Env as "ConstellationTasking"
    participant Sats as "Satellites"
    participant Comm as "CommunicationMethod"
    participant Reward as "GlobalReward"

    Note over Policy,Reward: Reset Phase
    Policy->>Env: reset()
    Env->>Sats: reset satellites
    Env->>Reward: reset and create DataStores
    Env-->>Policy: obs_dict, info_dict

    Note over Policy,Reward: Step Loop
    loop Each Step
        Policy->>Env: step(action_dict)
        Note over Env: Map actions to satellites
        Env->>Sats: set_action() for each agent
        Env->>Sats: run simulation
        Env->>Reward: compute rewards per satellite
        Env->>Comm: communicate() - share data
        Note over Env: Format outputs as dicts
        Env-->>Policy: obs_dict, reward_dict, term_dict, trunc_dict, info_dict
    end
```

**PettingZoo API Format**

The environment returns all step outputs as dictionaries keyed by agent names:

| Output | Type | Description |
|--------|------|-------------|
| `observations` | `dict[AgentID, SatObs]` | Observation for each active agent |
| `rewards` | `dict[AgentID, float]` | Reward for each agent (includes failure penalties) |
| `terminations` | `dict[AgentID, bool]` | Whether each agent is terminated (dead) |
| `truncations` | `dict[AgentID, bool]` | Whether each agent is truncated (time limit) |
| `infos` | `dict[AgentID, dict]` | Info for each agent, plus `"__common__"` key |

Sources: [src/bsk_rl/gym.py:770-876](), [tests/unittest/test_gym_env.py:402-460]()

---

### Agent Lifecycle Management

`ConstellationTasking` tracks agent status throughout the episode. Agents become inactive when their satellites die or when the episode is truncated.

```mermaid
graph LR
    subgraph "Agent States"
        POSSIBLE["possible_agents<br/>(all agents)"]
        ACTIVE["agents<br/>(alive agents)"]
        NEWLY["newly_dead<br/>(died this step)"]
        PREV["previously_dead<br/>(died earlier)"]
    end
    
    POSSIBLE -->|"satellite.is_alive()"| ACTIVE
    POSSIBLE -->|"died this step"| NEWLY
    POSSIBLE -->|"died earlier"| PREV
    
    ACTIVE -->|"satellite dies"| NEWLY
    NEWLY -->|"next step"| PREV
```

**Agent Properties:**

- **`env.possible_agents`**: All agent IDs that could exist, defined by `meta_agent_groupings`
- **`env.agents`**: Currently active agents (satellites are alive and not truncated)
- **`env.newly_dead`**: Agents whose satellites died during the last step
- **`env.previously_dead`**: Agents whose satellites died at least one step ago

**Key Behavior:**
- Dead agents do not appear in `observations`, `rewards`, `terminations`, `truncations`, or `infos`
- The `agents` property is cached per simulation time to avoid redundant computation
- Agents are removed from the active set immediately upon satellite death

Sources: [src/bsk_rl/gym.py:661-699](), [tests/unittest/test_gym_env.py:676-693]()

---

## Meta-Agent Groupings

Meta-agents enable hierarchical control by grouping multiple satellites under a single agent ID. This is useful for:
- **Coordinated control:** Controlling fleets of satellites with a single policy
- **Scalability:** Reducing the number of agents for training efficiency
- **Formation flying:** Keeping related satellites synchronized

### Configuration

Meta-agents are defined via the `meta_agent_groupings` parameter, which maps agent IDs to lists of satellite names:

```python
env = ConstellationTasking(
    satellites=[
        ImagingSatellite("sat_0", sat_args),
        ImagingSatellite("sat_1", sat_args),
        ImagingSatellite("sat_2", sat_args),
        ImagingSatellite("sat_3", sat_args),
    ],
    meta_agent_groupings={
        "fleet_A": ["sat_0", "sat_1"],
        "fleet_B": ["sat_2", "sat_3"],
    },
    ...
)
```

In this configuration:
- The environment has 2 agents: `"fleet_A"` and `"fleet_B"`
- Each agent controls 2 satellites
- Action and observation spaces are concatenated for each meta-agent

**Default Behavior:** If `meta_agent_groupings` is not specified or does not include a satellite, that satellite becomes its own meta-agent (i.e., `{satellite.name: [satellite.name]}`).

Sources: [src/bsk_rl/gym.py:603-636]()

---

### Action and Observation Space Concatenation

For meta-agents with multiple satellites, spaces are concatenated:

**Discrete Actions:**
```python
# If each satellite has Discrete(5) action space
# Meta-agent gets MultiDiscrete([5, 5, 5]) for 3 satellites
```

**Continuous Actions (Box):**
```python
# If each satellite has Box(low=-1, high=1, shape=(3,))
# Meta-agent gets Box(low=[-1,-1,-1,-1,-1,-1], high=[1,1,1,1,1,1], shape=(6,))
```

**Observations:**
```python
# If each satellite has Box(shape=(10,))
# Meta-agent gets Box(shape=(30,)) for 3 satellites
# Observations are concatenated: np.concatenate([sat0_obs, sat1_obs, sat2_obs])
```

**Decomposition:** The environment automatically decomposes meta-agent actions into individual satellite actions using `_decompose_meta_action`.

Sources: [src/bsk_rl/gym.py:732-761](), [src/bsk_rl/gym.py:878-914]()

---

### Meta-Agent Retasking Control

The `only_retask_idle_meta_agent_members` parameter controls how actions are distributed within a meta-agent:

| Parameter | Behavior |
|-----------|----------|
| `False` (default) | All satellites in the meta-agent receive actions from the policy output |
| `True` | Only satellites with `requires_retasking=True` receive actions; others are sent `None` |

This is useful when satellites in a meta-agent have different action durations and you want to avoid interrupting long-duration actions.

```mermaid
graph TB
    subgraph "only_retask_idle_meta_agent_members = False"
        ACTION1["Meta-Agent Action<br/>[a0, a1, a2]"]
        SAT1A["Satellite 0<br/>receives a0"]
        SAT1B["Satellite 1<br/>receives a1"]
        SAT1C["Satellite 2<br/>receives a2"]
        ACTION1 --> SAT1A
        ACTION1 --> SAT1B
        ACTION1 --> SAT1C
    end
    
    subgraph "only_retask_idle_meta_agent_members = True"
        ACTION2["Meta-Agent Action<br/>[a0, a1, a2]"]
        SAT2A["Satellite 0<br/>requires_retasking=True<br/>receives a0"]
        SAT2B["Satellite 1<br/>requires_retasking=False<br/>receives None"]
        SAT2C["Satellite 2<br/>requires_retasking=True<br/>receives a2"]
        ACTION2 --> SAT2A
        ACTION2 --> SAT2B
        ACTION2 --> SAT2C
    end
```

Sources: [src/bsk_rl/gym.py:878-914](), [tests/unittest/test_gym_env.py:710-740]()

---

## Communication Between Satellites

Communication enables satellites to share data with each other, allowing for collaborative decision-making in multi-agent scenarios. The communication system operates through `CommunicationMethod` subclasses that determine which pairs of satellites can exchange data.

### Communication Architecture

```mermaid
graph TB
    subgraph "Communication Flow"
        STEP["Environment Step"]
        PAIRS["communication_pairs()<br/>Returns list of (sender, receiver)"]
        STAGE["Stage Data<br/>DataStore.stage_communicated_data()"]
        UPDATE["Update Data<br/>DataStore.update_with_communicated_data()"]
        COMPLETE["Communication Complete"]
    end
    
    STEP --> PAIRS
    PAIRS --> STAGE
    STAGE --> UPDATE
    UPDATE --> COMPLETE
    
    subgraph "CommunicationMethod Subclasses"
        NONE["NoCommunication<br/>Returns []"]
        FREE["FreeCommunication<br/>Returns all pairs"]
        LOS["LOSCommunication<br/>Returns LOS pairs"]
        MULTI["MultiDegreeCommunication<br/>Adds transitive paths"]
        BROADCAST["BroadcastCommunication<br/>Filters by action"]
    end
    
    PAIRS -.implements.-> NONE
    PAIRS -.implements.-> FREE
    PAIRS -.implements.-> LOS
    PAIRS -.implements.-> MULTI
    PAIRS -.implements.-> BROADCAST
```

### Communication Methods Overview

| Method | Description | Use Case |
|--------|-------------|----------|
| `NoCommunication` | No data sharing | Independent satellites |
| `FreeCommunication` | All satellites share with all others | Fully connected network |
| `LOSCommunication` | Share only when line-of-sight exists | Realistic physical constraints |
| `MultiDegreeCommunication` | Share through relay paths | Multi-hop networks |
| `BroadcastCommunication` | Share only when broadcast action taken | Action-triggered communication |

**Note:** Communication methods can be composed using multiple inheritance. For example:
```python
class LOSMultiCommunication(MultiDegreeCommunication, LOSCommunication):
    pass
```

For detailed information about each communication type, see [Communication Methods](#9.1).

Sources: [src/bsk_rl/comm/communication.py:22-93](), [src/bsk_rl/comm/__init__.py:1-48]()

---

### Communication Data Flow

Communication occurs at the end of each environment step, after the simulation has run and rewards have been computed:

```mermaid
sequenceDiagram
    participant Env as "Environment"
    participant Comm as "CommunicationMethod"
    participant Sat1 as "Satellite 1 DataStore"
    participant Sat2 as "Satellite 2 DataStore"
    participant Sat3 as "Satellite 3 DataStore"

    Note over Env,Sat3: After simulation step
    Env->>Comm: communicate()
    Comm->>Comm: communication_pairs()
    Note over Comm: Returns [(Sat1, Sat2), (Sat2, Sat3)]
    
    Comm->>Sat2: stage_communicated_data(Sat1.data)
    Comm->>Sat3: stage_communicated_data(Sat2.data)
    
    Comm->>Sat1: update_with_communicated_data()
    Comm->>Sat2: update_with_communicated_data()
    Comm->>Sat3: update_with_communicated_data()
    
    Note over Sat1,Sat3: Data now shared
```

**Key Points:**
- Communication is one-way per pair: `(sender, receiver)`
- Data is staged before updating to prevent race conditions
- All satellites update their data stores simultaneously after staging
- Communication can be rate-limited using `min_period` parameter

Sources: [src/bsk_rl/comm/communication.py:56-93](), [tests/unittest/comm/test_communication.py:18-82]()

---

## Asynchronous Agent Control

Multi-agent satellite scenarios often involve asynchronous control, where different satellites require retasking at different times due to variable-duration actions. `bsk_rl` supports this through:

1. **`requires_retasking` flag:** Indicates when a satellite needs a new action
2. **`NO_ACTION` placeholder:** Allows policies to indicate "continue current action"
3. **Variable step durations (`d_ts`):** Each step can have a different duration

### NO_ACTION Handling

The `NO_ACTION` constant represents "no new action" and is defined as `2^31 - 1`:

```python
from bsk_rl.gym import NO_ACTION, is_no_action, no_action_like

# Check if an action is NO_ACTION
is_no_action(NO_ACTION)  # True
is_no_action(2147483647)  # True
is_no_action(None)  # True
is_no_action([NO_ACTION, NO_ACTION])  # True

# Generate NO_ACTION of appropriate type
no_action_like(5)  # Returns NO_ACTION as int
no_action_like(np.array([1, 2, 3]))  # Returns [NO_ACTION, NO_ACTION, NO_ACTION]
```

When a satellite receives `NO_ACTION`, it:
1. Does not call `set_action()`
2. Continues its current action
3. Does not update `requires_retasking` to `False`

Sources: [src/bsk_rl/gym.py:32-51](), [src/bsk_rl/gym.py:476-493]()

---

### Requires Retasking Workflow

```mermaid
graph TB
    START["Satellite Initialized<br/>requires_retasking=True"]
    WAIT["Waiting for Action"]
    RECEIVE["Receives Action"]
    CHECK_NO{"Action is<br/>NO_ACTION?"}
    EXEC["Execute Action<br/>set requires_retasking=False"]
    CONTINUE["Continue Current Action<br/>requires_retasking=True"]
    FINISH["Action Completes"]
    RETASK["Set requires_retasking=True"]
    
    START --> WAIT
    WAIT --> RECEIVE
    RECEIVE --> CHECK_NO
    CHECK_NO -->|"Yes"| CONTINUE
    CHECK_NO -->|"No"| EXEC
    EXEC --> FINISH
    FINISH --> RETASK
    RETASK --> WAIT
    CONTINUE --> WAIT
```

**Info Dictionary:**
Each satellite's info includes `requires_retasking` status:
```python
obs, reward, terminated, truncated, info = env.step(actions)
# info = {
#     "sat_0": {"requires_retasking": True, "d_ts": 15.0},
#     "sat_1": {"requires_retasking": False, "d_ts": 15.0},
#     "__common__": {"d_ts": 15.0}
# }
```

**Observation Generation:**
Use `generate_obs_retasking_only=True` to only compute observations for satellites that require retasking, improving performance:

```python
env = ConstellationTasking(
    ...,
    generate_obs_retasking_only=True,
)
```

For more details on semi-MDP handling and RLlib integration, see [Asynchronous Agent Control](#9.3) and [ConnectorV2 Pipeline](#10.3).

Sources: [src/bsk_rl/gym.py:400-423](), [src/bsk_rl/gym.py:476-509](), [tests/unittest/test_gym_env.py:147-164]()

---

## Episode Termination and Truncation

In multi-agent scenarios, termination and truncation are tracked per agent:

### Termination

An agent is terminated when:
- Any of its satellites dies (`satellite.is_alive() == False`)
- The rewarder marks any satellite as terminated (`rewarder.is_terminated(satellite) == True`)
- Time limit is reached AND `terminate_on_time_limit=True`

### Truncation

An agent is truncated when:
- The episode time limit is reached
- The rewarder marks any satellite as truncated (`rewarder.is_truncated(satellite) == True`)

**Per-Agent Returns:**
```python
terminations = {
    "sat_0": False,
    "sat_1": True,   # This satellite died
    "sat_2": False,
}

truncations = {
    "sat_0": True,   # Time limit reached
    "sat_1": True,   # Dead agents also truncated
    "sat_2": True,
}
```

**Note:** Dead agents (those with `terminations[agent] == True`) are removed from the environment's `agents` list and do not appear in subsequent step outputs.

Sources: [src/bsk_rl/gym.py:817-843](), [tests/unittest/test_gym_env.py:569-637]()

---

## Reward Distribution

Rewards are distributed per agent based on the satellites they control:

1. **GlobalReward computes per-satellite rewards:** `reward_dict = rewarder.reward(new_data_dict)`
2. **Failure penalties are added:** Satellites that die receive `failure_penalty`
3. **Rewards are summed per meta-agent:** Each meta-agent's reward is the sum of its satellites' rewards

```python
# reward_dict from GlobalReward
reward_dict = {
    "sat_0": 10.0,
    "sat_1": 5.0,
    "sat_2": 15.0,
    "sat_3": 0.0,  # Dead satellite
}

# Meta-agent groupings
meta_agent_groupings = {
    "fleet_A": ["sat_0", "sat_1"],
    "fleet_B": ["sat_2", "sat_3"],
}

# Final rewards with failure_penalty = -20.0
final_rewards = {
    "fleet_A": 15.0,    # 10.0 + 5.0
    "fleet_B": -5.0,    # 15.0 + 0.0 + (-20.0)
}
```

Sources: [src/bsk_rl/gym.py:792-815](), [tests/unittest/test_gym_env.py:525-567]()

---

## Multi-Agent Environment Configuration Example

```python
from bsk_rl import ConstellationTasking
from bsk_rl.sats import ImagingSatellite
from bsk_rl.scene import UniformTargets
from bsk_rl.data import UniqueImageReward
from bsk_rl.comm import LOSMultiCommunication
from bsk_rl.utils.orbital import walker_delta_args

# Define satellite class
class AgileImager(ImagingSatellite):
    observation_spec = [...]
    action_spec = [...]
    dyn_type = ...
    fsw_type = ...

# Configure constellation
n_satellites = 6
satellites = [
    AgileImager(f"sat_{i}", sat_args)
    for i in range(n_satellites)
]

# Define meta-agents (2 fleets of 3 satellites each)
meta_agent_groupings = {
    "fleet_north": [f"sat_{i}" for i in range(3)],
    "fleet_south": [f"sat_{i}" for i in range(3, 6)],
}

# Create environment
env = ConstellationTasking(
    satellites=satellites,
    scenario=UniformTargets(n_targets=1000),
    rewarder=UniqueImageReward(),
    communicator=LOSMultiCommunication(),
    meta_agent_groupings=meta_agent_groupings,
    sat_arg_randomizer=walker_delta_args(
        altitude=600.0,
        inc=45.0,
        n_planes=2,
        clustersize=3,
    ),
    generate_obs_retasking_only=True,
    failure_penalty=-10.0,
    time_limit=5700.0,
)

# Training loop
obs, info = env.reset()
for step in range(1000):
    actions = {
        agent: policy.compute_action(obs[agent])
        for agent in env.agents
    }
    obs, reward, terminated, truncated, info = env.step(actions)
    
    if all(terminated.values()) or all(truncated.values()):
        obs, info = env.reset()
```

Sources: [examples/communication_action.ipynb:28-131](), [src/bsk_rl/gym.py:600-636]()

---

