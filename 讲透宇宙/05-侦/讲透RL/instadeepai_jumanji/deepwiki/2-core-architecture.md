<!-- source: DeepWiki mcp.deepwiki.com · repo instadeepai/jumanji · page 2 Core Architecture · fetched 2026-11-13 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jumanji/env.py](jumanji/env.py)
- [jumanji/environments/packing/bin_pack/space.py](jumanji/environments/packing/bin_pack/space.py)
- [jumanji/environments/routing/connector/generator.py](jumanji/environments/routing/connector/generator.py)
- [jumanji/environments/routing/connector/types.py](jumanji/environments/routing/connector/types.py)
- [jumanji/environments/routing/snake/types.py](jumanji/environments/routing/snake/types.py)
- [jumanji/training/networks/distribution.py](jumanji/training/networks/distribution.py)
- [jumanji/training/timer.py](jumanji/training/timer.py)
- [jumanji/types.py](jumanji/types.py)

</details>



This document explains the fundamental architecture of Jumanji, a JAX-based reinforcement learning environment framework. It covers the core abstractions and interfaces that all environments in Jumanji implement. For information about wrappers and specifications, see [Wrappers and Specifications](#2.1). For details on the environment registry, see [Environment Registry](#2.2).

## Environment Framework Overview

Jumanji provides a clean, well-defined interface for reinforcement learning environments. The core architecture is designed to be fully compatible with JAX, enabling JIT compilation, automatic vectorization, and other JAX features.

```mermaid
flowchart TD
    subgraph "Core Architecture Components"
        A["Environment Interface"] --> B["StateProtocol"]
        A --> C["TimeStep Structure"]
        A --> D["Specification System"]
        A --> E["State Management"]
    end
    
    subgraph "Key Methods"
        F["reset()"]
        G["step()"]
        H["observation_spec()"]
        I["action_spec()"]
    end
    
    A --- F
    A --- G
    A --- H
    A --- I
```

Sources: [jumanji/env.py](), [jumanji/types.py]()

## The Environment Interface

The main abstraction in Jumanji is the `Environment` class, which defines a common interface that all environments must implement. Unlike traditional RL frameworks like OpenAI Gym, Jumanji's design focuses on making environment steps JAX-compatible.

```mermaid
classDiagram
    class Environment~State,ActionSpec,Observation~ {
        +reset(key: PRNGKey) -> Tuple[State, TimeStep]
        +step(state: State, action: Array) -> Tuple[State, TimeStep]
        +observation_spec() -> Spec
        +action_spec() -> ActionSpec
        +reward_spec() -> Spec.Array
        +discount_spec() -> Spec.BoundedArray
        +render(state: State) -> Any
        +close() -> None
    }
    
    class StateProtocol {
        +key: PRNGKey
    }
    
    class TimeStep~Observation~ {
        +step_type: StepType
        +reward: Array
        +discount: Array
        +observation: Observation
        +extras: Dict
        +first() -> Array
        +mid() -> Array
        +last() -> Array
    }
    
    Environment --> StateProtocol: "Uses"
    Environment --> TimeStep: "Returns"
```

Sources: [jumanji/env.py:40-138]()

The `Environment` abstract class defines several essential methods:

1. `reset(key)`: Initializes the environment to a starting state using the provided random key
2. `step(state, action)`: Executes one step of the environment's dynamics
3. `observation_spec()`: Returns a specification of the observation space
4. `action_spec()`: Returns a specification of the action space

Both `reset` and `step` return a tuple of `(state, timestep)` where:
- `state` contains the environment's full internal state
- `timestep` contains the agent's observation, reward, and other information

This design pattern separates the internal state (which may contain privileged information) from the observation (what the agent can see), enabling JAX to efficiently compile and execute environment transitions.

Sources: [jumanji/env.py:57-80]()

## State Protocol

All environments in Jumanji follow a special protocol for their state objects. The `StateProtocol` interface enforces that every environment state must include a `key` field that contains a JAX PRNG key.

```python
class StateProtocol(Protocol):
    """Enforce that the State for every Environment must implement a key."""
    key: chex.PRNGKey
```

This design allows environments to use random number generation while remaining deterministic and compatible with JAX transformation functions. Environment-specific state classes extend this protocol with additional fields needed for their particular dynamics.

Sources: [jumanji/env.py:30-36]()

## TimeStep Structure

Jumanji uses a `TimeStep` structure, inspired by DeepMind's dm_env, to represent the agent's observation at each step.

```mermaid
classDiagram
    class TimeStep~Observation~ {
        +step_type: StepType
        +reward: Array
        +discount: Array
        +observation: Observation
        +extras: Dict
        +first() -> Array
        +mid() -> Array
        +last() -> Array
    }
    
    class StepType {
        +FIRST: int8(0)
        +MID: int8(1)
        +LAST: int8(2)
    }
    
    TimeStep --> StepType: "Uses"
```

The `TimeStep` structure includes:

- `step_type`: Indicates whether the step is the first step, a middle step, or the last step of an episode
- `reward`: The reward received from the previous action
- `discount`: The discount factor for future rewards
- `observation`: The agent's observation of the environment
- `extras`: Additional information that is not part of the observation (e.g., metrics)

Helper functions to create timesteps include:
- `restart()`: Creates a timestep with `step_type=FIRST`
- `transition()`: Creates a timestep with `step_type=MID`
- `termination()`: Creates a timestep with `step_type=LAST` and zero discount
- `truncation()`: Creates a timestep with `step_type=LAST` and non-zero discount

Sources: [jumanji/types.py:27-92](), [jumanji/types.py:94-235]()

## Environment State Examples

Here are examples of state classes from different environments in Jumanji:

```mermaid
classDiagram
    class StateProtocol {
        +key: PRNGKey
    }
    
    class ConnectorState {
        +grid: Array
        +step_count: Array
        +agents: Agent
        +key: PRNGKey
    }
    
    class SnakeState {
        +body: Array
        +body_state: Array
        +head_position: Position
        +tail: Array
        +fruit_position: Position
        +length: Numeric
        +step_count: Numeric
        +action_mask: Array
        +key: PRNGKey
    }
    
    StateProtocol <|-- ConnectorState: "Implements"
    StateProtocol <|-- SnakeState: "Implements"
```

Each environment defines its own state class, which must include the `key` field required by `StateProtocol`. The rest of the fields depend on the specific environment:

- `ConnectorState` contains a grid, step counter, and agent data
- `SnakeState` contains the snake's body segments, head position, fruit position, and more

This design allows environments to encapsulate all the information they need while remaining compatible with the core architecture.

Sources: [jumanji/environments/routing/connector/types.py:56-69](), [jumanji/environments/routing/snake/types.py:49-71]()

## Integration with JAX

A key feature of Jumanji's core architecture is its compatibility with JAX transformations:

```mermaid
flowchart LR
    A["Environment\nInterface"] --> B["JAX\nTransformations"]
    B --> C["jax.jit"]
    B --> D["jax.vmap"]
    B --> E["jax.pmap"]
    C --> F["Faster\nExecution"]
    D --> G["Vectorized\nEnvironments"]
    E --> H["Parallel\nEnvironments"]
```

Because environment methods like `reset` and `step` take their full state as an input and return the new state as an output (rather than maintaining state internally), they can be:

1. **JIT-compiled** with `jax.jit` for faster execution
2. **Vectorized** with `jax.vmap` to efficiently run multiple environments in parallel
3. **Parallelized** with `jax.pmap` across multiple devices

This design enables significantly faster training and experimentation compared to traditional imperative RL frameworks.

Sources: [jumanji/env.py:40-80]()

## Specification System Overview

Jumanji uses a specification system to define the structure and bounds of actions and observations. The system provides:

- `Array`: Specifies arrays with a shape and dtype
- `BoundedArray`: Extends `Array` with minimum and maximum bounds
- Nested structures for complex spaces

Every environment must implement:
- `observation_spec()`: Describes what the agent observes
- `action_spec()`: Describes what actions the agent can take

Default implementations are provided for:
- `reward_spec()`: Typically a scalar float
- `discount_spec()`: Typically a float between 0 and 1

The specification system makes it easy to validate actions, sample random values, and convert between different frameworks.

Sources: [jumanji/env.py:82-116]()

## Complete Core Architecture

The following diagram illustrates how all components of Jumanji's core architecture fit together:

```mermaid
flowchart TD
    A["Environment~State,ActionSpec,Observation~"] --> B["reset(key)"]
    A --> C["step(state, action)"]
    
    B --> D["State"] & E["TimeStep"]
    C --> D & E
    
    E --> F["step_type"] & G["reward"] & H["discount"] & I["observation"] & J["extras"]
    
    F --> K["StepType.FIRST"]
    F --> L["StepType.MID"]
    F --> M["StepType.LAST"]
    
    D --> N["StateProtocol"]
    N --> O["key: PRNGKey"]
    
    A --> P["observation_spec()"]
    A --> Q["action_spec()"]
    A --> R["reward_spec()"]
    A --> S["discount_spec()"]
    
    P --> T["Spec"]
    Q --> T
    R --> T
    S --> T
    
    T --> U["Array"]
    T --> V["BoundedArray"]
```

This architecture enables Jumanji to provide a clean, JAX-compatible interface for reinforcement learning environments that can be efficiently compiled, vectorized, and parallelized.

Sources: [jumanji/env.py](), [jumanji/types.py]()

## Key Design Decisions

Jumanji's core architecture makes several important design decisions that differentiate it from other RL frameworks:

1. **State as an explicit object**: Unlike frameworks where environment state is stored internally, Jumanji requires environments to return their complete state, making them compatible with JAX transformations.

2. **Separation of state and observation**: The internal state is separated from what the agent observes, allowing for partially observable environments and preventing agents from accessing privileged information.

3. **PRNG key management**: Every environment state includes a random key, ensuring deterministic behavior even with stochastic environments.

4. **TimeStep structure**: The timestep structure provides a consistent interface for representing the agent's view of the environment, with clear indication of episode boundaries.

5. **Functional style**: The environment methods are designed in a functional style, where the new state is returned rather than modifying an internal state.

These design decisions enable Jumanji to provide a powerful, flexible framework for reinforcement learning that takes full advantage of JAX's capabilities.

Sources: [jumanji/env.py](), [README.md:164-197]()

---

