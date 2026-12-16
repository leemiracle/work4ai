<!-- source: DeepWiki mcp.deepwiki.com · repo neardws/Game-Theoretic-Deep-Reinforcement-Learning · extra page Random Actor · fetched 2026-12-07 -->

# Random Actor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/RANDOM/actors.py](Agents/RANDOM/actors.py)

</details>



## Purpose and Scope

The Random Actor serves as a baseline agent implementation that generates purely random actions within the vehicular network environment. Its primary purpose is to provide a performance floor against which other, more sophisticated algorithms can be compared. Unlike optimization-based approaches ([OptRes](#3.3.1)) or learning-based methods ([DDPG](#3.2.2), [MAD4PG](#3.1.1)), the Random Actor makes no effort to learn or improve its policy.

This document details the implementation of the Random Actor, its architecture, and how it integrates into the experiment framework of the system.

## Architecture

The Random Actor follows a simple design pattern that conforms to the agent interface used throughout the codebase, allowing it to be seamlessly substituted for other agent types in experiments.

```mermaid
classDiagram
    class "core.Actor" {
        <<interface>>
        +select_action(observation)
        +observe_first(timestep)
        +observe(action, next_timestep)
        +update(wait)
    }
    
    class "RandomActor" {
        -_spec: specs.EnvironmentSpec
        -num_updates: int
        +__init__(spec)
        +select_action(observation)
        +observe_first(timestep)
        +observe(action, next_timestep)
        +update(wait)
    }
    
    "core.Actor" <|-- "RandomActor"
```

Sources: [Agents/RANDOM/actors.py:9-34]()

The Random Actor implements the core Actor interface which requires four primary methods:
- `select_action`: Generates a random action based on the environment's action specification
- `observe_first`: Validates the first observation received from the environment
- `observe`: Validates actions, rewards, discounts, and observations
- `update`: In this implementation, simply increments a counter

## Operational Flow

The following sequence diagram illustrates how the Random Actor interacts with the environment during execution:

```mermaid
sequenceDiagram
    participant EnvironmentLoop
    participant RandomActor
    participant Environment
    
    EnvironmentLoop->>RandomActor: Initialize with environment spec
    EnvironmentLoop->>Environment: reset()
    Environment-->>EnvironmentLoop: initial_timestep
    EnvironmentLoop->>RandomActor: observe_first(initial_timestep)
    
    loop For each step in episode
        EnvironmentLoop->>RandomActor: select_action(observation)
        RandomActor-->>RandomActor: Validate observation against spec
        RandomActor-->>RandomActor: Generate random action
        RandomActor-->>EnvironmentLoop: random_action
        EnvironmentLoop->>Environment: step(random_action)
        Environment-->>EnvironmentLoop: next_timestep
        EnvironmentLoop->>RandomActor: observe(random_action, next_timestep)
        RandomActor-->>RandomActor: Validate action, reward, discount, observation
    end
    
    EnvironmentLoop->>RandomActor: update()
    RandomActor-->>RandomActor: Increment num_updates
```

Sources: [Agents/RANDOM/actors.py:16-34]()

## Implementation Details

### Class Definition and Initialization

The `RandomActor` class is defined in `actors.py` within the RANDOM agent module. It inherits from `core.Actor` and is initialized with an environment specification that defines the shape and structure of observations, actions, rewards, and discounts.

```python
def __init__(self, spec: specs.EnvironmentSpec):
    self._spec = spec
    self.num_updates = 0
```

Sources: [Agents/RANDOM/actors.py:12-14]()

### Action Selection

The `select_action` method is responsible for generating random actions. It first validates that the observation conforms to the expected specification, then generates a random action within the constraints of the action specification:

```python
def select_action(self, observation: types.NestedArray) -> types.NestedArray:
    _validate_spec(self._spec.observations, observation)
    return _generate_from_spec(self._spec.actions)
```

Sources: [Agents/RANDOM/actors.py:16-18]()

### Observation and Validation

The `observe_first` and `observe` methods validate that inputs match their expected specifications:

```python
def observe_first(self, timestep: dm_env.TimeStep):
    _validate_spec(self._spec.observations, timestep.observation)

def observe(
    self,
    action: types.NestedArray,
    next_timestep: dm_env.TimeStep,
):
    _validate_spec(self._spec.actions, action)
    _validate_spec(self._spec.rewards, next_timestep.reward)
    _validate_spec(self._spec.discounts, next_timestep.discount)
    _validate_spec(self._spec.observations, next_timestep.observation)
```

Sources: [Agents/RANDOM/actors.py:20-31]()

### Update Method

Since the Random Actor does not learn or adapt, its `update` method is minimal:

```python
def update(self, wait: bool = False):
    self.num_updates += 1
```

Sources: [Agents/RANDOM/actors.py:33-34]()

### Utility Functions

The Random Actor implementation uses two key utility functions:

1. `_validate_spec`: Ensures that a value conforms to its specification, including handling nested structures.
2. `_generate_from_spec`: Creates random values based on a specification's shape.

```python
def _validate_spec(spec: types.NestedSpec, value: types.NestedArray):
    """Validate a value from a potentially nested spec."""
    tree.assert_same_structure(value, spec)
    tree.map_structure(lambda s, v: s.validate(v), spec, value)

def _generate_from_spec(spec: types.NestedSpec) -> types.NestedArray:
    """Generate a value from a potentially nested spec."""
    return tree.map_structure(lambda s: np.random.random(size=s.shape), spec)
```

Sources: [Agents/RANDOM/actors.py:36-44]()

## Integration with the Experiment Framework

The RandomActor integrates into the experiment framework as follows:

```mermaid
graph TD
    subgraph "Experiment System"
        exp["Experiment Orchestration"]
        loop["EnvironmentLoop"]
    end
    
    subgraph "Agent Component"
        ra["RandomActor"]
        spec["EnvironmentSpec"]
    end
    
    subgraph "Environment"
        env["vehicularNetworkEnv"]
        obs["Observations"]
        action["Actions"]
        reward["Rewards"]
    end
    
    exp -->|"Creates"| loop
    exp -->|"Configures"| env
    env -->|"Provides"| spec
    spec -->|"Initializes"| ra
    
    loop -->|"Runs episodes with"| ra
    loop -->|"Steps"| env
    
    ra -->|"select_action"| action
    obs -->|"Input to"| ra
    env -->|"Generates"| obs
    env -->|"Processes"| action
    env -->|"Returns"| reward
```

Sources: [Agents/RANDOM/actors.py:9-34]()

## Comparison with Other Agents

The following table highlights the key differences between the RandomActor and other agent types in the system:

| Feature | RandomActor | DDPG/D4PG | MADDPG/MAD4PG | OptRes |
|---------|------------|-----------|---------------|--------|
| Action Selection | Purely random | Neural network policy | Multi-agent neural network policies | Optimization-based |
| Learning | None | Policy gradient | Multi-agent policy gradient | None |
| State Tracking | None | Critic estimates value function | Critics estimate value functions | None |
| Purpose | Baseline comparison | Single-agent learning | Multi-agent learning | Optimization baseline |
| Parameter Updates | Counts updates but does nothing | Updates network weights | Updates multiple agents' network weights | No updates |

Sources: [Agents/RANDOM/actors.py:9-34]()

## Usage Example

To use the RandomActor in experiments, it must be instantiated with the environment specification and then passed to an EnvironmentLoop:

```python
# Create environment
environment = vehicularNetworkEnv(config)

# Create environment specification
environment_spec = specs.make_environment_spec(environment)

# Create RandomActor with the environment specification
random_actor = RandomActor(environment_spec)

# Create and run EnvironmentLoop
loop = EnvironmentLoop(environment, random_actor)
loop.run(num_episodes=100)
```

The RandomActor will select completely random actions for each observation it receives, providing a baseline performance level for task offloading and resource allocation in the vehicular network environment.

Sources: [Agents/RANDOM/actors.py:9-34]()

---

