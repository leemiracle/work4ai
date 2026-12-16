<!-- source: DeepWiki mcp.deepwiki.com · repo FilippoAiraldi/mpc-reinforcement-learning · page 2 Core Concepts · fetched 2026-12-07 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [src/mpcrl/core/experience.py](src/mpcrl/core/experience.py)
- [src/mpcrl/core/exploration.py](src/mpcrl/core/exploration.py)
- [src/mpcrl/core/parameters.py](src/mpcrl/core/parameters.py)
- [src/mpcrl/core/update.py](src/mpcrl/core/update.py)
- [src/mpcrl/util/named.py](src/mpcrl/util/named.py)
- [tests/test_core.py](tests/test_core.py)

</details>



This document explains the fundamental concepts underlying the MPC-RL training paradigm, including learnable parameters, experience replay, and the overall learning framework. These core components form the foundation for all MPC-based reinforcement learning agents in the library.

For information about specific RL algorithms that use these concepts, see [Agents](#3). For implementation details of optimization algorithms, see [Optimization](#5).

## MPC-RL Training Paradigm

The core training paradigm in MPC-RL involves parametrizing an MPC controller and using reinforcement learning to tune these parameters based on observed rewards. The MPC controller serves dual roles: as a policy provider (generating actions) and as a function approximator (estimating value functions).

### Training Loop Architecture

```mermaid
flowchart TD
    Env["Environment<br/>(gymnasium.Env)"] 
    Agent["RL Agent<br/>(LstdQLearningAgent)"]
    MPC["MPC Controller<br/>(csnlp.wrappers.Mpc)"]
    Params["LearnableParametersDict"]
    Experience["ExperienceReplay"]
    Update["UpdateStrategy"]
    
    Env -->|"state, reward"| Agent
    Agent -->|"action"| Env
    Agent -->|"queries for action"| MPC
    MPC -->|"optimal action"| Agent
    Agent -->|"parameter updates"| Params
    Params -->|"current values"| MPC
    Agent -->|"stores transitions"| Experience
    Experience -->|"samples batch"| Agent
    Update -->|"determines timing"| Agent
```

**Training Paradigm Flow:**
The environment provides states and rewards to the agent. The agent queries the MPC controller for optimal actions using current parameter values. After observing transitions, the agent stores them in experience replay and periodically updates the learnable parameters based on temporal difference errors or policy gradients.

Sources: [README.md:95-275](), [src/mpcrl/core/experience.py:1-8]()

## Learnable Parameters System

The learnable parameters system manages MPC controller parameters that can be adjusted during training. This system provides bounds checking, symbolic variable management, and batch operations for parameter updates.

### LearnableParameter Structure

```mermaid
classDiagram
    class LearnableParameter {
        +str name
        +tuple shape
        +ndarray value
        +ndarray lb
        +ndarray ub
        +SymType sym
        +int size
        +_update_value(value)
        +_check_sym_shape()
    }
    
    class LearnableParametersDict {
        +int size
        +ndarray lb
        +ndarray ub
        +ndarray value
        +dict value_as_dict
        +dict sym
        +update_values(new_values)
        +stringify()
    }
    
    LearnableParametersDict *-- LearnableParameter : "contains multiple"
```

### Parameter Management Workflow

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Dict as "LearnableParametersDict"
    participant Param as "LearnableParameter"
    participant MPC as "MPC Controller"
    
    Agent->>Dict: update_values(new_values)
    Dict->>Param: _update_value(value)
    Param->>Param: check bounds (lb ≤ value ≤ ub)
    Param->>Param: update self.value
    Dict->>Dict: invalidate cached properties
    Agent->>Dict: get value_as_dict
    Dict->>MPC: set parameter values
```

**Key Features:**
- **Bounds enforcement**: [src/mpcrl/core/parameters.py:100-107]() ensures parameter values stay within specified bounds using `np.clip`
- **Symbolic references**: [src/mpcrl/core/parameters.py:64]() maintains references to CasADi symbolic variables
- **Cached properties**: [src/mpcrl/core/parameters.py:158-202]() with automatic cache invalidation when parameters change
- **Batch operations**: [src/mpcrl/core/parameters.py:204-238]() for updating multiple parameters simultaneously

Sources: [src/mpcrl/core/parameters.py:1-330](), [tests/test_core.py:423-559]()

## Experience Replay Mechanism

Experience replay stores past transitions and provides sampling capabilities for batch learning. This enables stable learning by breaking temporal correlations and allowing multiple updates from the same data.

### ExperienceReplay Architecture

```mermaid
classDiagram
    class ExperienceReplay~ExpType~ {
        +int maxlen
        +Union[int,float] sample_size
        +Union[int,float] include_latest
        +Generator np_random
        +reset(seed)
        +sample() Iterator~ExpType~
    }
    
    class deque~ExpType~ {
        +append(item)
        +extend(items)
        +popleft()
    }
    
    ExperienceReplay --|> deque : "inherits from"
```

### Sampling Strategy

```mermaid
flowchart TD
    Memory["ExperienceReplay<br/>deque storage"]
    
    subgraph "Sampling Process"
        CalcSize["Calculate sample_size<br/>(int or % of maxlen)"]
        CalcLatest["Calculate include_latest<br/>(int or % of sample_size)"]
        GetLatest["Get latest N items<br/>range(L-last_n, L)"]
        SampleRest["Sample remaining items<br/>np_random.choice()"]
        Combine["Combine samples<br/>chain(sampled, latest)"]
    end
    
    Memory --> CalcSize
    CalcSize --> CalcLatest
    CalcLatest --> GetLatest
    CalcLatest --> SampleRest
    GetLatest --> Combine
    SampleRest --> Combine
```

**Sampling Features:**
- **Flexible sizing**: [src/mpcrl/core/experience.py:87-92]() supports both absolute counts and percentages
- **Latest inclusion**: [src/mpcrl/core/experience.py:90-97]() ensures recent experiences are always included
- **Random sampling**: [src/mpcrl/core/experience.py:96]() uses `np.random.choice` without replacement
- **Memory management**: [src/mpcrl/core/experience.py:21]() automatic oldest-item removal when `maxlen` exceeded

Sources: [src/mpcrl/core/experience.py:1-98](), [tests/test_core.py:78-136]()

## Update Strategy Framework

The update strategy controls when and how frequently the agent updates its learnable parameters during training. This timing mechanism is crucial for balancing learning stability with computational efficiency.

### UpdateStrategy Mechanics

```mermaid
stateDiagram-v2
    [*] --> Waiting
    Waiting --> SkipFirst : frequency counter
    SkipFirst --> Waiting : skip_first > 0
    SkipFirst --> Update : skip_first == 0
    Update --> Waiting : update complete
    
    state "Update Required" as Update
    state "Skip First N Updates" as SkipFirst
    state "Waiting for Next Cycle" as Waiting
```

**Update Timing Control:**
- **Frequency-based**: [src/mpcrl/core/update.py:47-48]() uses `bool_cycle(frequency)` to create update patterns
- **Skip mechanism**: [src/mpcrl/core/update.py:47-48]() delays first updates using `repeat(False, skip_first * frequency)`
- **Hook integration**: [src/mpcrl/core/update.py:29-36]() supports both timestep-end and episode-end triggers

### Integration with Training Loop

```mermaid
sequenceDiagram
    participant Env as "Environment"
    participant Agent as "RL Agent"
    participant Strategy as "UpdateStrategy"
    participant Experience as "ExperienceReplay"
    
    loop Training Steps
        Env->>Agent: step(action) → state, reward
        Agent->>Experience: store transition
        Agent->>Strategy: can_update()
        
        alt Update Required
            Strategy->>Agent: True
            Agent->>Experience: sample()
            Experience->>Agent: batch of transitions
            Agent->>Agent: compute parameter updates
        else Skip Update
            Strategy->>Agent: False
            Agent->>Agent: continue training
        end
    end
```

Sources: [src/mpcrl/core/update.py:1-81](), [tests/test_core.py:561-598]()

## Component Integration

The core components work together to enable stable and efficient MPC-RL training. The integration follows a clear separation of concerns while maintaining tight coupling for performance.

### System Dependencies

```mermaid
graph TB
    subgraph "Agent Layer"
        Agent["LstdQLearningAgent<br/>LstdDpgAgent"]
    end
    
    subgraph "Core Components"
        Params["LearnableParametersDict"]
        Experience["ExperienceReplay"]
        Update["UpdateStrategy"]
        Exploration["ExplorationStrategy"]
    end
    
    subgraph "External Systems"
        MPC["MPC Controller<br/>(csnlp.wrappers.Mpc)"]
        Env["Environment<br/>(gymnasium.Env)"]
    end
    
    Agent --> Params
    Agent --> Experience
    Agent --> Update
    Agent --> Exploration
    Agent --> MPC
    Agent --> Env
    
    Params --> MPC
```

**Integration Patterns:**
- **Parameter synchronization**: Learnable parameters maintain symbolic references to MPC variables for automatic value propagation
- **Experience-driven updates**: Update strategy coordinates with experience replay to ensure sufficient data before learning
- **Exploration integration**: Exploration strategies hook into update cycles for parameter scheduling
- **Error handling**: Unified error handling through [src/mpcrl/core/errors.py:28-30]() for MPC solver failures and update errors

| Component | Primary Role | Key Interface |
|-----------|--------------|---------------|
| `LearnableParametersDict` | Parameter management | `update_values()`, `value_as_dict` |
| `ExperienceReplay` | Memory storage | `sample()`, `append()` |
| `UpdateStrategy` | Timing control | `can_update()` |
| `ExplorationStrategy` | Action perturbation | `can_explore()`, `perturbation()` |

Sources: [src/mpcrl/core/parameters.py:1-11](), [src/mpcrl/core/experience.py:1-8](), [src/mpcrl/core/update.py:1-8](), [tests/test_core.py:1-641]()

---

