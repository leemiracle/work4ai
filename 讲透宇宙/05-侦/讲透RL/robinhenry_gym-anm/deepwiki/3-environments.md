<!-- source: DeepWiki mcp.deepwiki.com · repo robinhenry/gym-anm · page 3 Environments · fetched 2026-12-07 -->

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/topics/about.rst](docs/source/topics/about.rst)
- [examples/mpc_constant.py](examples/mpc_constant.py)
- [examples/mpc_perfect.py](examples/mpc_perfect.py)
- [gym_anm/__init__.py](gym_anm/__init__.py)
- [tests/test_dcopf_agent.py](tests/test_dcopf_agent.py)

</details>



This page provides an overview of the reinforcement learning environments available in `gym-anm`. These environments simulate power grid management scenarios and follow the Gymnasium interface, making them compatible with standard reinforcement learning algorithms. For information about the underlying power grid simulator, see [Power Grid Simulator](#2.2), and for details on creating your own custom environments, see [Creating Custom Environments](#3.3).

## Environment Overview

The `gym-anm` package provides standardized reinforcement learning environments for Active Network Management (ANM) in electricity distribution networks. These environments are designed to allow reinforcement learning agents to learn optimal control strategies for managing power grids with renewable energy sources and storage units.

```mermaid
classDiagram
    class ANMEnv {
        +simulator: Simulator
        +observation_space: gym.Space
        +action_space: gym.Space
        +reward_range: tuple
        +metadata: dict
        +render_mode: str
        +reset(seed, options)
        +step(action)
        +render()
        +close()
    }
    
    class ANM6 {
        +n_buses: int
        +n_lines: int
        +n_loads: int
        +n_generators: int
        +n_storage: int
        +delta_t: float
        +gamma: float
        +reset(seed, options)
        +obs_func(state)
        +reward_func(state, action, next_state)
    }
    
    class ANM6Easy {
        +n_buses: int
        +n_lines: int
        +n_loads: int
        +n_generators: int
        +n_storage: int
        +delta_t: float
        +gamma: float
        +reset(seed, options)
        +obs_func(state)
        +reward_func(state, action, next_state)
    }
    
    ANMEnv <|-- ANM6
    ANMEnv <|-- ANM6Easy
```

Sources: [gym_anm/__init__.py]()

## Available Environments

Currently, `gym-anm` provides the following environments:

| Environment | Description | Grid Topology | Registered ID |
|-------------|-------------|--------------|---------------|
| `ANM6` | A 6-bus distribution network with renewable generation and energy storage | 6 buses, 5 lines | N/A (must be instantiated directly) |
| `ANM6Easy` | A simplified version of ANM6 with easier control requirements | 6 buses, 5 lines | "ANM6Easy-v0" |

The `ANM6Easy` environment is registered with Gymnasium and can be created using `gym.make("ANM6Easy-v0")`.

Sources: [gym_anm/__init__.py:8-11](), [examples/mpc_constant.py:16](), [examples/mpc_perfect.py:15]()

## Environment Structure

All environments in `gym-anm` inherit from the base class `ANMEnv`, which implements the Gymnasium interface. Each environment is defined by:

1. A power grid topology with buses, lines, and devices (loads, generators, and storage units)
2. Observation and action spaces
3. Reset, step, and render methods
4. A reward function
5. Termination conditions

```mermaid
flowchart TD
    subgraph "Environment Components"
        A["Observation Space"] --> E["ANMEnv"]
        B["Action Space"] --> E
        C["Reward Function"] --> E
        D["Termination Conditions"] --> E
        E --> F["Power Grid Simulator"]
    end
    
    subgraph "Environment Methods"
        E --> G["reset()"]
        E --> H["step(action)"]
        E --> I["render()"]
        E --> J["close()"]
    end
    
    F --> K["Power Flow\nCalculations"]
    G --> L["Initial State"]
    H --> M["State Transition"]
    H --> N["Reward Calculation"]
    I --> O["Visualization"]
```

Sources: [gym_anm/__init__.py:6]()

## Environment-Agent Interaction

The standard interaction loop between an agent and an environment follows the Gymnasium interface:

```mermaid
sequenceDiagram
    participant Agent
    participant Env as ANMEnv
    participant Sim as Simulator
    
    Agent->>Env: reset()
    Env->>Sim: reset(init_state)
    Sim-->>Env: initial state
    Env-->>Agent: initial observation, info
    
    loop Episode
        Agent->>Agent: select action
        Agent->>Env: step(action)
        Env->>Sim: transition(action)
        Sim-->>Env: new state
        Env->>Env: calculate reward
        Env->>Env: check termination
        Env-->>Agent: observation, reward, terminated, truncated, info
        opt if render_mode is set
            Env->>Env: render()
        end
    end
    
    Agent->>Env: close()
```

Sources: [examples/mpc_constant.py:17-27](), [examples/mpc_perfect.py:16-26]()

## Using Environments

### Creating an Environment

To create an environment, you can use the Gymnasium API:

```python
import gymnasium as gym
env = gym.make("ANM6Easy-v0")
```

For environments that aren't registered with Gymnasium, you can instantiate them directly:

```python
from gym_anm.envs import ANM6
env = ANM6()
```

### Interacting with an Environment

The interaction pattern follows the standard Gymnasium interface:

```python
# Reset the environment
observation, info = env.reset()

# Run an episode
for t in range(max_steps):
    # Select an action
    action = agent.act(observation)
    
    # Take a step in the environment
    observation, reward, terminated, truncated, info = env.step(action)
    
    # Check if episode is done
    if terminated or truncated:
        break

# Close the environment
env.close()
```

Sources: [examples/mpc_constant.py:16-27](), [examples/mpc_perfect.py:15-26]()

## Environment Constraints and Physics

The environments enforce various physical constraints related to power grid operation:

1. Power flow constraints at each bus
2. Power generation limits for each generator
3. State of charge limits for storage units
4. Voltage angle constraints
5. Line thermal limits

These constraints ensure that the simulated environment behaves realistically according to power system physics.

```mermaid
flowchart TD
    subgraph "Environment Constraints"
        A["Power Flow\nConstraints"]
        B["Generation\nLimits"]
        C["Storage\nLimits"]
        D["Voltage\nConstraints"]
        E["Thermal\nLimits"]
    end
    
    subgraph "Environment State"
        F["Bus Voltages"]
        G["Line Flows"]
        H["Device Powers"]
        I["Storage SOC"]
    end
    
    A --> F
    A --> G
    B --> H
    C --> I
    D --> F
    E --> G
```

Sources: [tests/test_dcopf_agent.py:65-109]()

The ANM6Easy environment, for example, enforces constraints such as:
- DC power flow equations at each bus
- Generation limited by available potential power
- Storage state of charge within limits
- Voltage angles within bounds (slack bus at 0)

## Summary

The environments in `gym-anm` provide realistic power grid simulations for reinforcement learning research. They implement the Gymnasium interface, making them compatible with existing RL algorithms and frameworks. The currently available environments (ANM6 and ANM6Easy) represent distribution networks with renewable generation and energy storage, providing a platform for developing and testing control strategies for modern power grids.

For more detailed information about specific environments, see [ANM6 Environment](#3.1) and [ANM6Easy Environment](#3.2).

---

