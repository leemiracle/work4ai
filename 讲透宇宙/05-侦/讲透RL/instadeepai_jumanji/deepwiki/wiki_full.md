# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jumanji/__init__.py](jumanji/__init__.py)
- [jumanji/environments/__init__.py](jumanji/environments/__init__.py)
- [jumanji/environments/routing/lbf/viewer.py](jumanji/environments/routing/lbf/viewer.py)
- [jumanji/training/configs/config.yaml](jumanji/training/configs/config.yaml)
- [jumanji/training/networks/__init__.py](jumanji/training/networks/__init__.py)
- [jumanji/training/setup_train.py](jumanji/training/setup_train.py)
- [pyproject.toml](pyproject.toml)

</details>



Jumanji is a diverse suite of reinforcement learning environments written in JAX. It provides a collection of environments ranging from simple games to complex NP-hard combinatorial optimization problems. The library leverages JAX's capabilities for hardware acceleration, automatic vectorization, and JIT compilation to enable fast environment execution and large-scale experimentation.

For detailed information about specific components, see:
- [Core Architecture](#2) for details on the environment interface and key abstractions
- [Wrappers and Specifications](#2.1) for information on adapting environments
- [Environment Registry](#2.2) for details on environment registration
- [Environments](#3) for details on specific environment categories

## Goals and Features

Jumanji has four primary goals:

1. Provide a simple, well-tested API for JAX-based environments
2. Make research in reinforcement learning more accessible
3. Facilitate research on RL for industrial problems
4. Provide environments whose difficulty can be scaled to be arbitrarily hard

Key features of Jumanji include:
- **Environment API**: Core abstractions for JAX-based environments
- **Environment Suite**: 22+ RL environments across different categories
- **Wrappers**: Connections to popular RL frameworks
- **Training System**: Components for training and evaluating agents

Sources: [README.md:74-80](), [README.md:84-96]()

## System Architecture

Jumanji's architecture consists of several key components that work together to provide a complete framework for reinforcement learning research.

### Core Architecture Diagram

```mermaid
graph TD
    Jumanji --> EnvFramework["Environment Framework"]
    Jumanji --> EnvSuite["Environment Suite"]
    Jumanji --> Wrappers["Wrappers"]
    Jumanji --> Training["Training System"]
    Jumanji --> Registry["Registry"]
    
    EnvFramework --> EnvInterface["Environment Interface"]
    EnvFramework --> TimeStep["TimeStep Structure"]
    EnvFramework --> Specs["Action/Observation Specs"]
    
    EnvSuite --> Logic["Logic Environments"]
    EnvSuite --> Packing["Packing Environments"]
    EnvSuite --> Routing["Routing Environments"]
    EnvSuite --> Swarms["Swarms Environments"]
    
    Wrappers --> FrameworkAdapters["Framework Adapters"]
    Wrappers --> MultiToSingle["MultiToSingleWrapper"]
    Wrappers --> VmapWrapper["VmapWrapper"]
    
    Training --> Agents["Agents (Random, A2C)"]
    Training --> Networks["Networks"]
    Training --> Loggers["Loggers"]
    Training --> Evaluator["Evaluator"]
    
    Registry --> MakeFunction["jumanji.make()"]
    Registry --> RegisterFunction["jumanji.register()"]
```

Sources: [README.md:84-96](), [jumanji/__init__.py:19-24](), [jumanji/training/setup_train.py:92-104]()

### Environment Interface

All Jumanji environments implement a common interface defined by the `Environment` class. This interface includes methods for resetting the environment, taking steps, and querying specifications.

```mermaid
classDiagram
    class Environment {
        +reset(key: PRNGKey) -> (State, TimeStep)
        +step(state: State, action: Action) -> (State, TimeStep)
        +observation_spec() -> ArraySpec
        +action_spec() -> ArraySpec
        +render(state: State) -> Optional[NDArray]
    }
    
    class TimeStep {
        +step_type: StepType
        +reward: Array
        +discount: Array
        +observation: Array
        +extras: Dict
    }
    
    class State {
        // Environment-specific state representation
    }
    
    class Generator {
        +generate(key: PRNGKey) -> State
    }
    
    class Viewer {
        +render(state: State) -> Optional[NDArray]
        +animate(states: Sequence[State]) -> Animation
    }
    
    Environment --> TimeStep: returns
    Environment --> State: manipulates
    Environment "1" --> "1" Generator: uses
    Environment "1" --> "1" Viewer: uses
```

Key components:
- **State**: Contains all information needed for environment execution
- **TimeStep**: Contains step_type, reward, discount, observation, and extras
- **Generator**: Creates initial states for the environment
- **Viewer**: Renders the environment state for visualization

Sources: [README.md:163-191]()

### Environment Registry and Instantiation

Jumanji maintains a registry of standard environments with their configurations. Environments are versioned for reproducibility, with IDs like `Snake-v1`. The registry is used through the `jumanji.make()` function.

```mermaid
sequenceDiagram
    participant User
    participant Registry as "jumanji.registration"
    participant EnvClass as "Environment Class"
    participant EnvInstance as "Environment Instance"
    
    User->>Registry: jumanji.make("Snake-v1")
    Registry->>Registry: Look up in registered_environments
    Registry->>EnvClass: Import class from entry_point
    EnvClass->>EnvInstance: Instantiate with default params
    EnvInstance->>User: Return environment instance
    
    User->>EnvInstance: env.reset(key)
    EnvInstance->>User: state, timestep
    
    User->>EnvInstance: env.step(state, action)
    EnvInstance->>User: new_state, new_timestep
```

Sources: [jumanji/__init__.py:26-151](), [README.md:201-208]()

## Environment Categories

Jumanji organizes its environments into several categories, each addressing different types of problems and challenges.

```mermaid
graph TD
    JumanjiEnvs["Jumanji Environments"] --> Logic["Logic Environments"]
    JumanjiEnvs --> Packing["Packing Environments"]
    JumanjiEnvs --> Routing["Routing Environments"]
    JumanjiEnvs --> Swarms["Swarms Environments"]
    
    Logic --> Game2048["Game2048"]
    Logic --> GraphColoring["GraphColoring"]
    Logic --> Minesweeper["Minesweeper"]
    Logic --> RubiksCube["RubiksCube"]
    Logic --> SlidingTilePuzzle["SlidingTilePuzzle"]
    Logic --> Sudoku["Sudoku"]
    
    Packing --> BinPack["BinPack"]
    Packing --> FlatPack["FlatPack"]
    Packing --> JobShop["JobShop"]
    Packing --> Knapsack["Knapsack"]
    Packing --> Tetris["Tetris"]
    
    Routing --> Cleaner["Cleaner"]
    Routing --> Connector["Connector"]
    Routing --> CVRP["CVRP"]
    Routing --> Maze["Maze"]
    Routing --> MMST["MMST"]
    Routing --> MultiCVRP["MultiCVRP"]
    Routing --> PacMan["PacMan"]
    Routing --> RobotWarehouse["RobotWarehouse"]
    Routing --> Snake["Snake"]
    Routing --> Sokoban["Sokoban"]
    Routing --> TSP["TSP"]
    Routing --> LBF["LevelBasedForaging"]
    
    Swarms --> SearchAndRescue["SearchAndRescue"]
```

Sources: [README.md:97-127](), [jumanji/environments/__init__.py:15-62]()

| Category | Description | Examples |
|----------|-------------|----------|
| Logic | Puzzle and logic game environments | Game2048, Sudoku, RubiksCube |
| Packing | Resource allocation and packing problems | BinPack, Knapsack, Tetris |
| Routing | Pathfinding and routing problems | CVRP, Maze, Snake, TSP |
| Swarms | Multi-agent coordination problems | SearchAndRescue |

Sources: [README.md:97-127]()

## Training System

Jumanji includes a training system that provides components for training agents on the environments. The system includes:

1. **Agents**: Implementation of reinforcement learning algorithms
   - `RandomAgent`: Selects random actions
   - `A2CAgent`: Actor-Critic implementation

2. **Networks**: Neural network architectures specialized for different environments
   - Environment-specific actor-critic networks
   - Random policy implementations

3. **Loggers**: Components for recording training progress
   - `TensorboardLogger`
   - `NeptuneLogger`
   - `TerminalLogger`

4. **Evaluators**: Components for evaluating agent performance

The training system supports both standard and environment-specific network architectures to capture the symmetries and structure of each environment.

Sources: [jumanji/training/setup_train.py:69-104](), [jumanji/training/networks/__init__.py:15-111](), [README.md:212-228]()

## Basic Usage

Using Jumanji follows a familiar pattern for RL practitioners:

```python
import jax
import jumanji

# Instantiate a Jumanji environment
env = jumanji.make('Snake-v1')

# Reset the environment
key = jax.random.PRNGKey(0)
state, timestep = jax.jit(env.reset)(key)

# Render the environment state
env.render(state)

# Take a step in the environment
action = env.action_spec.generate_value()
state, timestep = jax.jit(env.step)(state, action)
```

Being written in JAX, Jumanji environments benefit from:
- JIT compilation with `jax.jit`
- Automatic vectorization with `jax.vmap`
- Parallelization with `jax.pmap`

These features enable efficient execution of environment simulations and agent training.

Sources: [README.md:163-191](), [README.md:193-199]()

## Environment Rendering

Jumanji environments can be visualized through their `render()` method, which typically uses a `Viewer` class specialized for each environment. For example, the `LevelBasedForagingViewer` is responsible for rendering the `LevelBasedForaging` environment:

```mermaid
classDiagram
    class MatplotlibViewer {
        +render(state) -> Optional[NDArray]
        +animate(states) -> Animation
        #_get_fig_ax() -> (Figure, Axes)
        #_display(fig) -> Optional[NDArray]
    }
    
    class LevelBasedForagingViewer {
        +render(state, save_path) -> Optional[NDArray]
        +animate(states, interval, save_path) -> Animation
        -_draw_state(ax, state) -> None
        -_draw_grid(ax) -> None
        -_draw_agents(agents, ax) -> None
        -_draw_food(food_items, ax) -> None
    }
    
    MatplotlibViewer <|-- LevelBasedForagingViewer
```

Sources: [jumanji/environments/routing/lbf/viewer.py:35-247]()

The rendering system supports both single-frame rendering and animation creation, allowing researchers to visualize agent behavior and environment dynamics.

---

# Page: Core Architecture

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

# Page: Wrappers and Specifications

# Wrappers and Specifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/wrappers.md](docs/api/wrappers.md)
- [docs/guides/wrappers.md](docs/guides/wrappers.md)
- [jumanji/conftest.py](jumanji/conftest.py)
- [jumanji/specs.py](jumanji/specs.py)
- [jumanji/specs_test.py](jumanji/specs_test.py)
- [jumanji/wrappers.py](jumanji/wrappers.py)
- [jumanji/wrappers_test.py](jumanji/wrappers_test.py)
- [requirements/requirements.txt](requirements/requirements.txt)

</details>



This document explains the wrapper system and specification architecture in Jumanji. These two components form a crucial part of Jumanji's design, enabling environment customization and interoperability with other RL frameworks.

## Specifications System Overview

Specifications (or "specs") in Jumanji define the structure, type, and constraints of observation and action spaces. They allow environments to communicate their interface to agents before any interaction occurs.

```mermaid
classDiagram
    class Spec {
        +constructor
        +name
        +validate(value)
        +generate_value()
        +replace(**kwargs)
    }
    
    class Array {
        +shape
        +dtype
        +validate(value)
        +generate_value()
    }
    
    class BoundedArray {
        +shape
        +dtype
        +minimum
        +maximum
        +validate(value)
        +generate_value()
    }
    
    class DiscreteArray {
        +shape
        +dtype
        +minimum
        +maximum
        +num_values
        +validate(value)
        +generate_value()
    }
    
    class MultiDiscreteArray {
        +shape
        +dtype
        +minimum
        +maximum
        +num_values
        +validate(value)
        +generate_value()
    }
    
    Spec <|-- Array
    Array <|-- BoundedArray
    BoundedArray <|-- DiscreteArray
    BoundedArray <|-- MultiDiscreteArray
```

### Core Specification Types

Jumanji provides several specification types for different use cases:

1. **`Spec`**: The base class for nested specifications that can represent complex data structures
2. **`Array`**: Defines a JAX array with a specific shape and data type
3. **`BoundedArray`**: Extends `Array` with minimum and maximum values
4. **`DiscreteArray`**: A special case of `BoundedArray` for scalar integer values (0 to n-1)
5. **`MultiDiscreteArray`**: A vector version of `DiscreteArray` for multi-dimensional action spaces

Each specification type provides:
- Validation of values against constraints
- Generation of example values
- Clear error messages for invalid inputs
- Serialization support

Sources: [jumanji/specs.py:46-136](), [jumanji/specs.py:139-238](), [jumanji/specs.py:240-360](), [jumanji/specs.py:363-412](), [jumanji/specs.py:423-487]()

### Nested Specifications

The `Spec` class supports nested specifications through its constructor, which takes a target class and child specifications:

```mermaid
graph TD
    A["Spec(constructor=Observation)"] --> B["Array(shape=(3, 1), dtype=int32)"]
    A --> C["BoundedArray(shape=(5, 5), min=0, max=3)"]
    A --> D["MultiDiscreteArray(num_values=[4, 5])"]
```

This allows for representing complex observation and action spaces that have hierarchical structure, such as:
- Multiple agents' observations
- Composite observations (e.g., visual + vector features)
- Structured action spaces (e.g., different action components)

Sources: [jumanji/specs.py:51-73](), [jumanji/specs.py:88-110](), [jumanji/specs_test.py:51-82]()

### Specification Conversion

Jumanji provides functions to convert between its own specification system and those of other frameworks:

1. **`jumanji_specs_to_dm_env_specs`**: Converts Jumanji specs to DeepMind Environment specs
2. **`jumanji_specs_to_gym_spaces`**: Converts Jumanji specs to Gymnasium spaces

These conversion functions maintain the semantic properties of specifications while adapting to the target framework's API requirements.

Sources: [jumanji/specs.py:490-534](), [jumanji/specs.py:537-586](), [jumanji/specs_test.py:555-635]()

## Wrapper System

Wrappers in Jumanji follow the decorator pattern, where each wrapper encapsulates an environment and implements the same interface, potentially modifying behavior while maintaining compatibility.

```mermaid
classDiagram
    class Environment {
        +reset(key)
        +step(state, action)
        +observation_spec()
        +action_spec()
        +render(state)
    }
    
    class Wrapper {
        -env: Environment
        +reset(key)
        +step(state, action)
        +unwrapped()
    }
    
    class JumanjiToDMEnvWrapper {
        -env: Environment
        +reset()
        +step(action)
        +observation_spec()
        +action_spec()
    }
    
    class JumanjiToGymWrapper {
        -env: Environment
        +reset(seed, options)
        +step(action)
        +render()
    }
    
    class MultiToSingleWrapper {
        -env: Environment
        -reward_aggregator
        -discount_aggregator
        +reset(key)
        +step(state, action)
    }
    
    class VmapWrapper {
        -env: Environment
        +reset(key)
        +step(state, action)
        +render(state)
    }
    
    class AutoResetWrapper {
        -env: Environment
        +reset(key)
        +step(state, action)
    }
    
    Environment <|-- Wrapper
    Wrapper <|-- MultiToSingleWrapper
    Wrapper <|-- VmapWrapper
    Wrapper <|-- AutoResetWrapper
    Environment <|.. JumanjiToDMEnvWrapper
    Environment <|.. JumanjiToGymWrapper
```

### Base Wrapper Architecture

The `Wrapper` class is the foundation of Jumanji's wrapper system. It implements the `Environment` interface and delegates all method calls to the wrapped environment by default. Subclasses override specific methods to modify behavior.

Key features of the base `Wrapper`:
- Maintains the same interface as the wrapped environment
- Provides access to the unwrapped environment via `unwrapped` property
- Passes through attributes not defined on the wrapper
- Maintains compatibility with JAX transformations

Sources: [jumanji/wrappers.py:34-121]()

### Framework Adapter Wrappers

Jumanji provides wrappers to adapt its environments to other popular RL frameworks:

#### JumanjiToDMEnvWrapper

Converts a Jumanji environment to DeepMind's `dm_env.Environment` interface:
- Adapts the state-based Jumanji API to dm_env's stateless API
- Converts specs to dm_env format
- Handles JIT compilation for improved performance

Sources: [jumanji/wrappers.py:124-218](), [jumanji/wrappers_test.py:191-242]()

#### JumanjiToGymWrapper

Converts a Jumanji environment to Gymnasium's `gym.Env` interface:
- Adapts the state-based Jumanji API to Gym's stateless API
- Converts specs to Gym spaces
- Handles JAX to NumPy array conversion
- Supports Gym's newer API with truncation vs termination

Sources: [jumanji/wrappers.py:584-729](), [jumanji/wrappers_test.py:247-339]()

### Functionality Wrappers

Jumanji includes several wrappers that extend environment functionality:

#### MultiToSingleWrapper

Converts multi-agent environments to single-agent environments:
- Aggregates rewards using a configurable function (default: sum)
- Aggregates discounts using a configurable function (default: max)
- Maintains the original observation and action structure

Sources: [jumanji/wrappers.py:221-295](), [jumanji/wrappers_test.py:342-453]()

#### VmapWrapper

Vectorizes environments to run multiple instances in parallel:
- Uses JAX's `vmap` for efficient vectorization
- Allows batched reset and step operations
- Preserves compatibility with JAX transformations

Sources: [jumanji/wrappers.py:298-355](), [jumanji/wrappers_test.py:456-509]()

#### AutoResetWrapper

Automatically resets environments when episodes terminate:
- Resets the environment state when the episode ends
- Preserves the terminal observation in the extras
- Maintains compatibility with JAX transformations

Sources: [jumanji/wrappers.py:377-452](), [jumanji/wrappers_test.py:512-592]()

#### VmapAutoResetWrapper

Combines vectorization with auto-reset for efficiency:
- More efficient than composing `VmapWrapper` with `AutoResetWrapper`
- Handles homogeneous computation (parallelizable) and heterogeneous computation (conditional auto-reset) separately

Sources: [jumanji/wrappers.py:455-581](), [jumanji/wrappers_test.py:594-745]()

## Wrapper Usage Patterns

Wrappers can be combined in different ways to adapt environments for specific use cases. Here's a diagram showing common wrapper stacks:

```mermaid
graph TD
    subgraph "Multi-Agent Training"
        E1["Jumanji Environment"] --> M["MultiToSingleWrapper"]
        M --> V1["VmapWrapper"]
        V1 --> A["AutoResetWrapper"]
    end
    
    subgraph "DeepMind Environment Integration"
        E2["Jumanji Environment"] --> DM["JumanjiToDMEnvWrapper"]
    end
    
    subgraph "Gymnasium Integration"
        E3["Jumanji Environment"] --> G["JumanjiToGymWrapper"]
    end
    
    subgraph "Vectorized Training"
        E4["Jumanji Environment"] --> VA["VmapAutoResetWrapper"]
    end
```

### Typical Usage Examples

1. **Using with Gymnasium**:
   ```python
   env = jumanji.make("Snake-6x6-v0")
   gym_env = jumanji.wrappers.JumanjiToGymWrapper(env)
   obs, info = gym_env.reset()
   action = gym_env.action_space.sample()
   ```

2. **Using with DeepMind Environments**:
   ```python
   env = jumanji.make("Snake-6x6-v0")
   dm_env = jumanji.wrappers.JumanjiToDMEnvWrapper(env)
   timestep = dm_env.reset()
   action = dm_env.action_spec().generate_value()
   ```

3. **Auto-resetting Environments**:
   ```python
   env = jumanji.make("Snake-6x6-v0")
   auto_reset_env = jumanji.wrappers.AutoResetWrapper(env)
   state, timestep = auto_reset_env.reset(key)
   # No need to check for terminal states and reset
   ```

4. **Vectorized Environments**:
   ```python
   env = jumanji.make("Snake-6x6-v0")
   vmap_env = jumanji.wrappers.VmapAutoResetWrapper(env)
   keys = jax.random.split(key, num=8)  # 8 environments
   state, timestep = vmap_env.reset(keys)
   ```

Sources: [docs/guides/wrappers.md:1-59](), [jumanji/wrappers.py:584-704](), [jumanji/wrappers.py:124-218](), [jumanji/wrappers.py:377-452](), [jumanji/wrappers.py:455-581]()

## Creating Custom Wrappers

To create a custom wrapper, subclass `Wrapper` and override the methods you want to modify:

```python
class MyCustomWrapper(jumanji.wrappers.Wrapper):
    def reset(self, key):
        state, timestep = self._env.reset(key)
        # Modify state or timestep
        return state, timestep
        
    def step(self, state, action):
        state, timestep = self._env.step(state, action)
        # Modify state or timestep
        return state, timestep
```

For framework interoperability or more complex behaviors, use the provided wrapper implementations as examples.

Sources: [jumanji/wrappers.py:34-121](), [jumanji/wrappers_test.py:67-186]()

---

# Page: Environment Registry

# Environment Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jumanji/__init__.py](jumanji/__init__.py)
- [jumanji/environments/__init__.py](jumanji/environments/__init__.py)
- [jumanji/environments/routing/lbf/viewer.py](jumanji/environments/routing/lbf/viewer.py)
- [jumanji/training/configs/config.yaml](jumanji/training/configs/config.yaml)
- [jumanji/training/networks/__init__.py](jumanji/training/networks/__init__.py)
- [jumanji/training/setup_train.py](jumanji/training/setup_train.py)
- [pyproject.toml](pyproject.toml)

</details>



The Environment Registry in Jumanji provides a centralized system for registering, retrieving, and versioning reinforcement learning environments. This system enables users to easily instantiate environments using a simple identifier string and ensures reproducibility by maintaining strict versioning of environments.

For information about the core environment interface that all registered environments implement, see [Core Architecture](#2).

## Overview

The Environment Registry maintains a collection of available environments that can be instantiated through the `jumanji.make()` function. Each environment is registered with a unique identifier that includes a version suffix (e.g., `Snake-v1`), allowing for backward compatibility when environments are updated.

```mermaid
graph TD
    A["Environment Registry"] --> B["register()"]
    A --> C["make()"]
    A --> D["registered_environments"]
    
    B --> D
    C --> D
    
    D --> E["Environment Classes"]
    E --> F["Game2048-v1"]
    E --> G["Snake-v1"]
    E --> H["CVRP-v1"]
    E --> I["..."]
    
    C --> J["Environment Instance"]
```

Sources: [jumanji/__init__.py:23-24](), [README.md:161-168]()

## Registration Process

Environments are registered in the registry using the `register()` function, which associates an environment ID with its implementation class and optional configuration parameters.

```mermaid
sequenceDiagram
    participant Code as "Library Code"
    participant Register as "register()"
    participant Registry as "registered_environments"
    
    Code->>Register: "register(id='Snake-v1', entry_point='jumanji.environments:Snake')"
    Register->>Registry: "Add entry to registry dictionary"
    Note over Registry: "Stores mapping from 'Snake-v1' to Snake class"
    
    Code->>Register: "register(id='Sudoku-very-easy-v0', entry_point, kwargs=...)"
    Register->>Registry: "Add entry with custom kwargs"
    Note over Registry: "Stores mapping with custom configuration"
```

Sources: [jumanji/__init__.py:27-151](), [README.md:200-207]()

### Basic Registration

Most environments are registered with just an ID and an entry point:

```python
register(id="Snake-v1", entry_point="jumanji.environments:Snake")
```

The entry point is a string that points to the environment class, which will be dynamically imported when needed.

Sources: [jumanji/__init__.py:128]()

### Registration with Configuration

Some environments are registered with additional configuration parameters:

```python
register(
    id="RubiksCube-partly-scrambled-v0",
    entry_point="jumanji.environments:RubiksCube",
    kwargs={"time_limit": 20, "generator": partly_scrambled_rubiks_cube_generator},
)
```

These parameters are passed to the environment constructor when instantiated through `make()`.

Sources: [jumanji/__init__.py:47-53]()

## Using Registered Environments

To instantiate a registered environment, use the `jumanji.make()` function with the appropriate environment ID:

```python
import jumanji
env = jumanji.make("Snake-v1")
```

The `make()` function looks up the environment in the registry, imports the environment class, and instantiates it with any registered configuration parameters.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Make as "jumanji.make()"
    participant Registry as "registered_environments"
    participant Factory as "Environment Class"
    participant Instance as "Environment Instance"
    
    User->>Make: "jumanji.make('Snake-v1')"
    Make->>Registry: "Look up 'Snake-v1'"
    Registry-->>Make: "Return entry_point and kwargs"
    Make->>Factory: "Import and instantiate class"
    Factory-->>Instance: "Create environment instance"
    Instance-->>User: "Return environment instance"
```

Sources: [README.md:166-170](), [jumanji/training/setup_train.py:93]()

## Environment Versioning

Jumanji follows a strict versioning scheme for environments to ensure reproducibility in research. When changes are made to environments that might impact learning results, the version number is incremented by one.

For example:
- `Snake-v1`: The current version of the Snake environment
- `RubiksCube-v0`: The base version of the RubiksCube environment
- `RubiksCube-partly-scrambled-v0`: A variant of the RubiksCube environment with specific configuration

This versioning approach provides a clear way to reference specific environment configurations in research papers and ensures that experiments can be reliably reproduced.

Sources: [README.md:200-208]()

## Registered Environment Categories

Jumanji organizes environments into categories based on their problem domains:

### Logic Environments

These environments focus on logical puzzles and games:

| Environment ID | Description |
|----------------|-------------|
| `Game2048-v1` | The game of 2048 with a 4x4 board |
| `GraphColoring-v0` | The graph coloring problem with 20 nodes and 0.8 edge probability |
| `Minesweeper-v0` | Minesweeper on a 10x10 board with 10 mines |
| `RubiksCube-v0` | The standard Rubik's Cube with 3x3 faces |
| `RubiksCube-partly-scrambled-v0` | Easier version with only 7 scrambles |
| `SlidingTilePuzzle-v0` | A sliding tile puzzle with grid size 5x5 |
| `Sudoku-v0` | Standard Sudoku with 9x9 grid |
| `Sudoku-very-easy-v0` | Very easy Sudoku with >46 clues |

### Packing Environments

These environments focus on resource allocation and packing problems:

| Environment ID | Description |
|----------------|-------------|
| `BinPack-v2` | 3D bin-packing with 20 random items |
| `FlatPack-v0` | 2D grid filling with 25 blocks and 11x11 grid |
| `JobShop-v0` | Job-shop scheduling with 20 jobs and 10 machines |
| `Knapsack-v1` | Knapsack problem with 50 random items |
| `Tetris-v0` | Tetris with 10x10 grid |

### Routing Environments

These environments focus on pathfinding and routing problems:

| Environment ID | Description |
|----------------|-------------|
| `Cleaner-v0` | Multi-agent cleaning with 10x10 grid and 3 agents |
| `Connector-v2` | Connecting points with 10x10 grid and 10 agents |
| `CVRP-v1` | Capacitated Vehicle Routing Problem with 20 nodes |
| `MultiCVRP-v0` | Multi-agent CVRP with 20 nodes and 2 vehicles |
| `Maze-v0` | Maze navigation with 10x10 grid |
| `RobotWarehouse-v0` | Warehouse robotics simulation |
| `Snake-v1` | Snake game on 12x12 board |
| `TSP-v1` | Traveling Salesman Problem with 20 cities |
| `Sokoban-v0` | Sokoban puzzle game |
| `PacMan-v1` | Pac-Man game |
| `LevelBasedForaging-v0` | Multi-agent foraging with levels |

### Swarms Environments

These environments focus on multi-agent coordination:

| Environment ID | Description |
|----------------|-------------|
| `SearchAndRescue-v0` | Multi-agent search and rescue simulation |

Sources: [jumanji/__init__.py:28-151](), [README.md:97-127]()

## Custom Environment Registration

For custom environment implementations, you can register your own environments:

```python
import jumanji
from your_module import YourEnvironment

jumanji.register(
    id="YourEnvironment-v0",
    entry_point="your_module:YourEnvironment",
    kwargs={"param1": value1, "param2": value2}
)

# Later use your environment
env = jumanji.make("YourEnvironment-v0")
```

This allows you to integrate custom environments into the Jumanji ecosystem and use them with the same API as built-in environments.

Sources: [jumanji/__init__.py:33-151]()

## Integration with Training Pipeline

The environment registry plays a crucial role in Jumanji's training pipeline. The training system's setup functions use `jumanji.make()` to instantiate environments based on configuration:

```python
def _make_raw_env(cfg: DictConfig) -> Environment:
    env = jumanji.make(cfg.env.registered_version)
    if cfg.env.name in {"lbf", "connector", "search_and_rescue"}:
        # Convert a multi-agent environment to a single-agent environment
        env = MultiToSingleWrapper(env)
    return env
```

This demonstrates how the registry facilitates the transition from environment specifications in configuration files to working environment instances in the training pipeline.

Sources: [jumanji/training/setup_train.py:92-97]()

## Implementation Details

The registry system is implemented in `jumanji/registration.py` and consists of three main components:

1. `registered_environments`: A dictionary mapping environment IDs to their specifications
2. `register()`: A function for adding environments to the registry
3. `make()`: A function for creating environment instances from the registry

The environment registry follows a similar pattern to other reinforcement learning libraries like OpenAI Gym (now Gymnasium) and DeepMind's dm_env, making it familiar to researchers and practitioners.

Sources: [jumanji/__init__.py:23](), [README.md:158-160]()

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jumanji/__init__.py](jumanji/__init__.py)
- [jumanji/environments/__init__.py](jumanji/environments/__init__.py)
- [jumanji/environments/routing/lbf/viewer.py](jumanji/environments/routing/lbf/viewer.py)
- [jumanji/training/configs/config.yaml](jumanji/training/configs/config.yaml)
- [jumanji/training/networks/__init__.py](jumanji/training/networks/__init__.py)
- [jumanji/training/setup_train.py](jumanji/training/setup_train.py)
- [pyproject.toml](pyproject.toml)

</details>



This page provides an overview of the environment suite in Jumanji, a diverse collection of reinforcement learning environments implemented in JAX. We'll cover the different environment categories, their common structure, and how they can be used for reinforcement learning research and applications. For information about the core environment architecture and interfaces, see [Core Architecture](#2).

Sources: [README.md:59-100](), [jumanji/__init__.py:15-27]()

## Environment Categories

Jumanji environments are organized into four main categories based on their problem domains. Each environment is designed with a consistent interface while capturing the unique challenges of its domain.

### Logic Environments

Environments focused on logical reasoning and puzzle-solving:

| Environment | Description | Registered Version(s) |
|-------------|-------------|------------------------|
| Game2048 | The classic 2048 sliding puzzle game | `Game2048-v1` |
| GraphColoring | Graph coloring problem with configurable graph size | `GraphColoring-v0` |
| Minesweeper | Classic Minesweeper game on a 10×10 board with 10 mines | `Minesweeper-v0` |
| RubiksCube | Rubik's Cube puzzle with standard 3×3 faces | `RubiksCube-v0`, `RubiksCube-partly-scrambled-v0` |
| SlidingTilePuzzle | Sliding tile puzzle with 5×5 grid | `SlidingTilePuzzle-v0` |
| Sudoku | Sudoku puzzle solver with 9×9 grid | `Sudoku-v0`, `Sudoku-very-easy-v0` |

Sources: [README.md:102-109](), [jumanji/__init__.py:28-74]()

### Packing Environments

Environments focused on resource allocation and optimization problems:

| Environment | Description | Registered Version(s) |
|-------------|-------------|------------------------|
| BinPack | 3D bin packing problem with random items | `BinPack-v2` |
| FlatPack | 2D grid filling problem with 25 blocks on an 11×11 grid | `FlatPack-v0` |
| JobShop | Job shop scheduling problem with 20 jobs and 10 machines | `JobShop-v0` |
| Knapsack | Knapsack optimization with 50 random items | `Knapsack-v1` |
| Tetris | The classic Tetris game on a 10×10 grid | `Tetris-v0` |

Sources: [README.md:110-114](), [jumanji/__init__.py:76-97]()

### Routing Environments

Environments focused on pathfinding, navigation, and routing optimization:

| Environment | Description | Registered Version(s) |
|-------------|-------------|------------------------|
| Cleaner | Multi-agent environment for cleaning a 10×10 grid | `Cleaner-v0` |
| Connector | Environment for connecting points in a grid | `Connector-v2` |
| CVRP | Capacitated Vehicle Routing Problem with 20 nodes | `CVRP-v1` |
| Maze | Navigating through a 10×10 maze | `Maze-v0` |
| MMST | Multi-Minimum Spanning Tree with 3 agents and 36 nodes | `MMST-v0` |
| MultiCVRP | Multi-agent CVRP with 2 vehicles | `MultiCVRP-v0` |
| PacMan | Classic PacMan game | `PacMan-v1` |
| RobotWarehouse | Warehouse logistics with 4 agents | `RobotWarehouse-v0` |
| Snake | Classic Snake game on a 12×12 board | `Snake-v1` |
| Sokoban | Box-pushing puzzle game | `Sokoban-v0` |
| TSP | Travelling Salesman Problem with 20 cities | `TSP-v1` |
| LevelBasedForaging | Multi-agent foraging on an 8×8 grid | `LevelBasedForaging-v0` |

Sources: [README.md:115-126](), [jumanji/__init__.py:99-144]()

### Swarm Environments

Environments focused on multi-agent coordination and emergent behavior:

| Environment | Description | Registered Version(s) |
|-------------|-------------|------------------------|
| SearchAndRescue | Coordinated search and rescue operations | `SearchAndRescue-v0` |

Sources: [README.md:127](), [jumanji/__init__.py:146-151]()

## Environment Organization

### Environment Package Structure

```mermaid
flowchart TD
    A["jumanji.environments"] --> B1["logic"]
    A --> B2["packing"]
    A --> B3["routing"]
    A --> B4["swarms"]
    
    B1 --> C1["game_2048"]
    B1 --> C2["graph_coloring"]
    B1 --> C3["minesweeper"]
    B1 --> C4["rubiks_cube"]
    B1 --> C5["sliding_tile_puzzle"]
    B1 --> C6["sudoku"]
    
    B2 --> D1["bin_pack"]
    B2 --> D2["flat_pack"]
    B2 --> D3["job_shop"]
    B2 --> D4["knapsack"]
    B2 --> D5["tetris"]
    
    B3 --> E1["cleaner"]
    B3 --> E2["connector"]
    B3 --> E3["cvrp"]
    B3 --> E4["maze"]
    B3 --> E5["mmst"]
    B3 --> E6["multi_cvrp"]
    B3 --> E7["pac_man"]
    B3 --> E8["snake"]
    B3 --> E9["tsp"]
    B3 --> E10["robot_warehouse"]
    B3 --> E11["sokoban"]
    B3 --> E12["lbf"]
    
    B4 --> F1["search_and_rescue"]
```

Sources: [jumanji/environments/__init__.py:15-62]()

### Environment Component Structure

Each environment in Jumanji follows a common structure with these key components:

```mermaid
classDiagram
    class Environment {
        +reset(key) Tuple[State, TimeStep]
        +step(state, action) Tuple[State, TimeStep]
        +observation_spec() specs.Spec
        +action_spec() specs.Spec
        +render(state) Optional[NDArray]
    }
    
    class State {
        +environment-specific state fields
    }
    
    class TimeStep {
        +step_type StepType
        +reward Array
        +discount Array
        +observation Any
        +extras Any
    }
    
    class Generator {
        +generate(key) State
    }
    
    class RewardFunction {
        +__call__(state, action, next_state) Array
    }
    
    class Viewer {
        +render(state) Optional[NDArray]
        +animate(states) Animation
    }
    
    Environment --> State : uses
    Environment --> TimeStep : returns
    Environment --> Generator : "uses at reset"
    Environment --> RewardFunction : "uses for rewards"
    Environment --> Viewer : "uses for rendering"
```

Sources: [jumanji/environments/routing/lbf/viewer.py:35-246]()

## Environment Registry and Versioning

Environments in Jumanji are registered with unique IDs that include version numbers (e.g., `Snake-v1`), ensuring reproducibility across different versions of the library. The environment registry system allows environments to be instantiated using the `jumanji.make()` function.

### Registry System Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Make as "jumanji.make()"
    participant Registry as "Environment Registry"
    participant EnvClass as "Environment Class"
    participant Env as "Environment Instance"
    
    User->>Make: make("Snake-v1")
    Make->>Registry: Look up "Snake-v1"
    Registry-->>Make: Return "jumanji.environments:Snake"
    Make->>EnvClass: Import Snake class
    Make->>Env: Instantiate Snake with defaults
    Env-->>User: Return environment instance
```

Sources: [jumanji/__init__.py:28-151](), [README.md:200-208]()

## Using Environments

### Basic Usage

```python
import jax
import jumanji

# Create an environment
env = jumanji.make('Snake-v1')

# Reset the environment
key = jax.random.PRNGKey(0)
state, timestep = env.reset(key)

# Take a step
action = env.action_spec.generate_value()
state, timestep = env.step(state, action)

# Render the environment
env.render(state)
```

The `state` contains the internal environment state, while the `timestep` contains the observation, reward, and other information for the agent.

Sources: [README.md:164-191]()

### Environment Interaction Flow

```mermaid
flowchart TD
    A["jumanji.make('Snake-v1')"] --> B["env = Snake()"]
    B --> C["key = jax.random.PRNGKey(0)"]
    C --> D["state, timestep = env.reset(key)"]
    D --> E["action = select_action(timestep.observation)"]
    E --> F["state, timestep = env.step(state, action)"]
    F --> G{"timestep.step_type == LAST?"}
    G -->|"No"| E
    G -->|"Yes"| H["Episode complete"]
```

Sources: [README.md:164-191]()

## Integration with Training

Jumanji environments can be used with the training system provided in the `jumanji/training/` module:

### Training System Integration

```mermaid
flowchart TD
    A["Environment"] --> B["VmapAutoResetWrapper"]
    B --> C["Agent Interface"]
    
    C --> D1["RandomAgent"]
    C --> D2["A2CAgent"]
    
    D1 --> E1["env-specific\nRandomPolicy"]
    D2 --> E2["env-specific\nActorCriticNetworks"]
    
    F["setup_train.py"] --> G["setup_env()"]
    F --> H["setup_agent()"]
    F --> I["setup_evaluators()"]
    F --> J["setup_training_state()"]
    
    G --> B
    H --> C
```

The training system includes:

1. **Agents**: `RandomAgent` and `A2CAgent`
2. **Networks**: Environment-specific network architectures
3. **Wrappers**: `VmapAutoResetWrapper` and `MultiToSingleWrapper` 
4. **Setup Functions**: Utility functions to configure environments and agents

For each environment, there are dedicated network implementations that capture the unique structure of the environment. For example:

- For grid-based environments like `Maze` and `Snake`, convolutional networks are used
- For complex environments like `BinPack` and `Connector`, transformer-based architectures are used
- For graph-based environments like `TSP` and `CVRP`, graph neural networks are used

Sources: [jumanji/training/setup_train.py:69-498](), [jumanji/training/networks/__init__.py:15-111](), [jumanji/training/configs/config.yaml:1-12]()

## Environment Implementation Examples

To provide a concrete example, let's look at how `LevelBasedForaging`, one of the multi-agent environments, implements the rendering functionality:

The `LevelBasedForagingViewer` class handles rendering the environment state, drawing agents, food items, and their respective levels on a grid:

```python
class LevelBasedForagingViewer(MatplotlibViewer[State]):
    def __init__(self, grid_size: int, name: str = "LevelBasedForaging", render_mode: str = "human"):
        # Initialize the viewer with grid size and other parameters
        
    def render(self, state: State, save_path: Optional[str] = None) -> Optional[NDArray]:
        # Render the current state of the environment
        
    def animate(self, states: Sequence[State], interval: int = 200, save_path: Optional[str] = None):
        # Create an animation from a sequence of states
        
    def _draw_state(self, ax: plt.Axes, state: State) -> None:
        # Draw the grid, food items, and agents
```

Sources: [jumanji/environments/routing/lbf/viewer.py:35-246]()

## Conclusion

Jumanji provides a diverse suite of environments across multiple domains, all following a consistent interface that makes them easy to use for reinforcement learning research. The environments leverage JAX's capabilities for high-performance computation, including JIT compilation, vectorization, and parallelization.

With 24 environments spanning logic puzzles, packing problems, routing tasks, and multi-agent coordination, Jumanji offers a rich testbed for developing and evaluating reinforcement learning algorithms.

---

# Page: Logic Environments

# Logic Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/visualize_random_agent.py](examples/visualize_random_agent.py)
- [jumanji/environments/commons/graph_view_utils.py](jumanji/environments/commons/graph_view_utils.py)
- [jumanji/environments/logic/game_2048/env.py](jumanji/environments/logic/game_2048/env.py)
- [jumanji/environments/logic/game_2048/utils.py](jumanji/environments/logic/game_2048/utils.py)
- [jumanji/environments/logic/game_2048/utils_test.py](jumanji/environments/logic/game_2048/utils_test.py)
- [jumanji/environments/logic/graph_coloring/viewer.py](jumanji/environments/logic/graph_coloring/viewer.py)
- [jumanji/environments/logic/minesweeper/viewer.py](jumanji/environments/logic/minesweeper/viewer.py)
- [jumanji/environments/logic/rubiks_cube/env_test.py](jumanji/environments/logic/rubiks_cube/env_test.py)
- [jumanji/environments/logic/rubiks_cube/viewer.py](jumanji/environments/logic/rubiks_cube/viewer.py)
- [jumanji/environments/logic/sudoku/viewer.py](jumanji/environments/logic/sudoku/viewer.py)

</details>



Logic environments in Jumanji represent puzzle and game-based RL tasks that focus on logical reasoning and decision-making. These environments differ from routing or packing environments as they typically involve solving abstract puzzles rather than spatial navigation or resource allocation problems.

This page documents the various logic environments available in Jumanji, their common characteristics, and how to use them. For information about other environment categories, see [Environments](#3).

## Overview of Logic Environments

Jumanji's logic environments include classic puzzles and games that present unique challenges for reinforcement learning agents:

| Environment | Description | Problem Type |
|-------------|-------------|-------------|
| Game2048 | Slide and merge numbered tiles to reach 2048 | Tile merging game |
| GraphColoring | Color vertices in a graph with no adjacent vertices sharing colors | Constraint satisfaction |
| Minesweeper | Uncover cells without detonating mines | Logical deduction |
| RubiksCube | Restore scrambled cube to original configuration | 3D puzzle |
| SlidingTilePuzzle | Rearrange shuffled tiles into ordered sequence | Permutation puzzle |
| Sudoku | Fill grid with numbers following specific rules | Number placement puzzle |

Sources: [jumanji/environments/logic/game_2048/env.py:33-77](), [jumanji/environments/logic/rubiks_cube/env_test.py:84-96](), [examples/visualize_random_agent.py:24-49]()

## Common Architecture

Logic environments in Jumanji follow a consistent design pattern. They all inherit from the base `Environment` class and implement similar components adjusted for their specific gameplay mechanics.

### Logic Environment Common Structure

```mermaid
classDiagram
    class Environment {
        +reset(key)
        +step(state, action)
        +observation_spec()
        +action_spec()
        +render(state)
    }
    
    class LogicEnvironment {
        +reset(key)
        +step(state, action)
        +observation_spec()
        +action_spec()
        +render(state)
        +animate(states)
    }
    
    class Game2048 {
        -board_size
        -viewer
        +reset(key)
        +step(state, action)
    }
    
    class RubiksCube {
        -cube_size
        -time_limit
        -generator
        +reset(key)
        +step(state, action)
    }
    
    class Minesweeper {
        -num_rows
        -num_cols
        -num_mines
        +reset(key)
        +step(state, action)
    }
    
    class Sudoku {
        -puzzle_generator
        -time_limit
        +reset(key)
        +step(state, action)
    }
    
    Environment <|-- LogicEnvironment
    LogicEnvironment <|-- Game2048
    LogicEnvironment <|-- RubiksCube
    LogicEnvironment <|-- Minesweeper
    LogicEnvironment <|-- Sudoku
    LogicEnvironment <|-- GraphColoring
    LogicEnvironment <|-- SlidingTilePuzzle
```

Sources: [jumanji/environments/logic/game_2048/env.py:33-77](), [jumanji/environments/logic/rubiks_cube/env_test.py:34-48](), [jumanji/environments/logic/minesweeper/viewer.py:33-48]()

### State and Observation Types

Each logic environment implements custom state and observation types tailored to its specific game mechanics. However, they generally follow a common pattern:

```mermaid
classDiagram
    class State {
        +board/puzzle_state
        +step_count
        +action_mask
        +key
        +additional_state_info
    }
    
    class Observation {
        +board/puzzle_state
        +action_mask
        +additional_observation_info
    }
    
    class TimeStep {
        +observation
        +reward
        +discount
        +extras
        +step_type
        +first()
        +mid()
        +last()
    }
    
    State --> Observation: generates
    Observation --> TimeStep: included in
```

Sources: [jumanji/environments/logic/game_2048/env.py:153-163](), [jumanji/environments/logic/game_2048/env.py:195-209]()

## Key Components

### State Representation

The state representation varies across environments but typically includes:

- A data structure representing the game board or puzzle state
- The current step count
- A random key for stochastic elements
- Any additional game-specific state variables

For example, in Game2048:

```python
State(
    board=board,             # 2D grid of tile values
    step_count=jnp.array(0, jnp.int32),
    action_mask=action_mask, # Valid action indicators
    key=key,                 # RNG key
    score=jnp.array(0, float),
)
```

Sources: [jumanji/environments/logic/game_2048/env.py:154-160]()

### Action Spaces

Logic environments typically use discrete action spaces, but the semantics vary:

| Environment | Action Space | Description |
|-------------|--------------|-------------|
| Game2048 | DiscreteArray(4) | Move tiles up, right, down, left |
| RubiksCube | DiscreteArray(n) | Various face rotations |
| Minesweeper | Position selection | Select board positions to uncover |
| Sudoku | Position and value | Select position and assign a number |

Sources: [jumanji/environments/logic/game_2048/env.py:126-135]()

### Reward Functions

Reward functions are environment-specific:

- **Game2048**: Rewards equal the value of newly created tiles when merging
- **RubiksCube**: Rewards for solved faces and completed cube
- **Minesweeper**: Penalties for uncovering mines, rewards for clearing the board
- **Sudoku**: Rewards for correctly placed numbers, penalties for violations

Sources: [jumanji/environments/logic/game_2048/env.py:50-52](), [jumanji/environments/logic/game_2048/utils.py:189-194]()

### Termination Conditions

Episodes typically terminate when:

- The puzzle is solved
- No more valid moves remain
- A failure condition is met (e.g., mine explosion in Minesweeper)
- Time limit is reached (if specified)

Sources: [jumanji/environments/logic/game_2048/env.py:54-55](), [jumanji/environments/logic/rubiks_cube/env_test.py:112-126]()

## Environment Utilities

### Action Masking

Most logic environments implement action masking to indicate valid actions in the current state. This helps agents avoid illegal moves and can significantly improve learning efficiency.

```python
# Example from Game2048
action_mask = self._get_action_mask(board=updated_board)

# Check if the episode terminates (i.e. there are no legal actions)
done = ~jnp.any(action_mask)
```

Sources: [jumanji/environments/logic/game_2048/env.py:195](), [jumanji/environments/logic/game_2048/env.py:213]()

### Visualization

Each logic environment implements its own viewer class for rendering and visualization:

```mermaid
graph TD
    A["MatplotlibViewer"] --> B["Game2048Viewer"]
    A --> C["RubiksCubeViewer"]
    A --> D["MinesweeperViewer"]
    A --> E["SudokuViewer"]
    A --> F["GraphColoringViewer"]
    
    B -- "render()" --> G["Game2048 Board"]
    C -- "render()" --> H["Rubik's Cube Faces"]
    D -- "render()" --> I["Minesweeper Grid"]
    E -- "render()" --> J["Sudoku Board"]
    F -- "render()" --> K["Graph Visualization"]
    
    B -- "animate()" --> L["Game2048 Animation"]
    C -- "animate()" --> M["Rubik's Cube Animation"]
    D -- "animate()" --> N["Minesweeper Animation"]
    E -- "animate()" --> O["Sudoku Animation"]
    F -- "animate()" --> P["GraphColoring Animation"]
```

Sources: [jumanji/environments/logic/minesweeper/viewer.py:33-151](), [jumanji/environments/logic/rubiks_cube/viewer.py:30-151](), [jumanji/environments/logic/sudoku/viewer.py:28-159](), [jumanji/environments/logic/graph_coloring/viewer.py:30-216]()

## Example Usage

### Basic Interaction

```python
from jumanji.environments import Game2048
import jax

# Create the environment
env = Game2048()

# Reset the environment
key = jax.random.PRNGKey(0)
state, timestep = jax.jit(env.reset)(key)

# Render the current state
env.render(state)

# Take an action
action = env.action_spec.generate_value()
state, timestep = jax.jit(env.step)(state, action)

# Render the new state
env.render(state)
```

Sources: [jumanji/environments/logic/game_2048/env.py:67-76]()

### Creating Animations

Logic environments support creating animations from a sequence of states, which is useful for visualizing agent behavior:

```python
# Generate a sequence of states
states = []
for _ in range(num_episodes):
    state, timestep = env.reset(key)
    states.append(state)
    
    while not timestep.last():
        action = policy(timestep.observation, action_key)
        state, timestep = env.step(state, action)
        states.append(state)

# Create and save an animation
env.animate(states, interval=200, save_path="animation.gif")
```

Sources: [examples/visualize_random_agent.py:63-98](), [jumanji/environments/logic/rubiks_cube/env_test.py:129-134]()

## Game2048 Example

Let's examine Game2048 in more detail as a representative logic environment:

### Game2048 State Transitions

```mermaid
flowchart TD
    A["Initial State\nEmpty Board"] --> B["Reset\nGenerate Random Tile"]
    B --> C["Agent Action\nMove Up/Right/Down/Left"]
    C --> D["Move Tiles\nMerge Same Values"]
    D --> E["Add Random Tile\nIn Empty Cell"]
    E --> F{"Valid Moves\nExist?"}
    F -->|"Yes"| C
    F -->|"No"| G["Episode End"]
```

Sources: [jumanji/environments/logic/game_2048/env.py:167-232](), [jumanji/environments/logic/game_2048/utils.py:229-235]()

### Game2048 Action Mechanics

Game2048 implements sophisticated tile movement and merging logic:

1. The board is transformed based on the action direction
2. Tiles are shifted and merged in the left direction
3. The board is transformed back to the original orientation
4. Rewards are calculated based on the value of merged tiles

```python
# Take the action in the environment: Up, Right, Down, Left.
updated_board, reward = move(state.board, action)

# Update the state of the board by adding a new random cell.
updated_board = jax.lax.cond(
    state.action_mask[action],
    self._add_random_cell,
    lambda board, key: board,
    updated_board,
    random_cell_key,
)
```

Sources: [jumanji/environments/logic/game_2048/env.py:179-191](), [jumanji/environments/logic/game_2048/utils.py:229-235]()

## Conclusion

Logic environments in Jumanji provide a diverse set of puzzle-like challenges that test an agent's ability to perform logical reasoning and planning. By implementing consistent interfaces with environment-specific mechanics, these environments enable research into reinforcement learning approaches for solving complex logical problems.

The design pattern used across all logic environments makes it easy to implement new puzzles while maintaining compatibility with Jumanji's training infrastructure and other components such as wrappers and visualization tools.

---

# Page: Packing Environments

# Packing Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/api/environments/tetris.md](docs/api/environments/tetris.md)
- [docs/environments/bin_pack.md](docs/environments/bin_pack.md)
- [docs/environments/tetris.md](docs/environments/tetris.md)
- [jumanji/environments/logic/graph_coloring/env.py](jumanji/environments/logic/graph_coloring/env.py)
- [jumanji/environments/packing/bin_pack/env.py](jumanji/environments/packing/bin_pack/env.py)
- [jumanji/training/networks/graph_coloring/actor_critic.py](jumanji/training/networks/graph_coloring/actor_critic.py)
- [jumanji/training/networks/mmst/actor_critic.py](jumanji/training/networks/mmst/actor_critic.py)
- [jumanji/training/networks/tsp/actor_critic.py](jumanji/training/networks/tsp/actor_critic.py)

</details>



This page documents the resource allocation environments in Jumanji that involve packing items into limited spaces to maximize utilization. These environments simulate classic optimization problems like bin packing, knapsack, and the game of Tetris, providing standardized interfaces for reinforcement learning algorithms.

## Overview

Packing environments represent a family of combinatorial optimization problems where the goal is to place items efficiently within constrained spaces. These problems are typically NP-hard, making them challenging test beds for reinforcement learning approaches.

```mermaid
flowchart TB
    A["Jumanji Packing Environments"] --> B["BinPack"]
    A --> C["FlatPack"]
    A --> D["JobShop"]
    A --> E["Knapsack"]
    A --> F["Tetris"]

    B --> B1["3D packing of items<br>in a container"]
    C --> C1["2D packing of items<br>in a flat space"]
    D --> D1["Scheduling jobs on<br>machines"]
    E --> E1["Selecting items to<br>maximize value under<br>weight constraint"]
    F --> F1["Game of Tetris<br>clearing lines with<br>falling blocks"]
```

Sources: [jumanji/environments/packing/bin_pack/env.py:47-112](), [docs/environments/bin_pack.md:1-56](), [docs/environments/tetris.md:1-66]()

## Common Structure

Packing environments in Jumanji follow a consistent structure, making them interoperable with the rest of the framework. They implement the `Environment` interface with environment-specific `State` and `Observation` types.

```mermaid
classDiagram
    class Environment {
        +reset(key)
        +step(state, action)
        +observation_spec()
        +action_spec()
        +render(state)
    }
    
    class PackingEnvironment {
        +generator: Generator
        +reward_fn: RewardFn
        +reset(key)
        +step(state, action)
        +_make_observation_and_extras(state)
    }
    
    class State {
        +container/grid
        +items
        +items_placed/grid_state
        +action_mask
        +key
    }
    
    class Observation {
        +spaces/grid
        +items/tetromino
        +items_placed/grid_state
        +action_mask
    }
    
    Environment <|-- PackingEnvironment
    PackingEnvironment -- State
    PackingEnvironment -- Observation
```

Sources: [jumanji/environments/packing/bin_pack/env.py:47-173](), [docs/environments/tetris.md:12-53]()

### Key Components

1. **Generator**: Creates problem instances with specific characteristics
2. **State**: Represents the complete state of the environment
3. **Observation**: A (possibly partial) view of the state provided to the agent
4. **Reward Function**: Evaluates the quality of actions
5. **Action Mask**: Indicates which actions are valid in the current state

Sources: [jumanji/environments/packing/bin_pack/env.py:114-158]()

## BinPack Environment

BinPack simulates a 3D bin packing problem where the goal is to efficiently pack a set of boxes (items) of different sizes into a single container with minimal empty space.

### State and Observation

The BinPack environment uses the Empty Maximal Space (EMS) formulation, where possible placements are represented as 3D rectangular spaces inside the container.

```mermaid
flowchart TB
    subgraph State["BinPack State"]
        container["Container Space"]
        ems["Empty Maximal Spaces (EMSs)"]
        ems_mask["EMS Mask"]
        items["Items to Place"]
        items_mask["Items Mask"]
        items_placed["Items Placed"]
        items_location["Items Location"]
        action_mask["Action Mask"]
        sorted_ems_indexes["Sorted EMS Indexes"]
        key["Random Key"]
    end

    subgraph Observation["BinPack Observation"]
        obs_ems["EMSs (subset)"]
        obs_ems_mask["EMS Mask"]
        obs_items["Items"]
        obs_items_mask["Items Mask"]
        obs_items_placed["Items Placed"]
        obs_action_mask["Action Mask"]
    end

    State --> Observation
```

Sources: [jumanji/environments/packing/bin_pack/env.py:47-101](), [jumanji/environments/packing/bin_pack/env.py:174-242]()

### Action Space

The action in BinPack is a pair of integers specifying which item to place in which EMS:

```
action = [ems_id, item_id]
```

This is represented as a `MultiDiscreteArray` in the action specification.

Sources: [jumanji/environments/packing/bin_pack/env.py:244-254](), [docs/environments/bin_pack.md:35-38]()

### Reward Function

BinPack supports two reward functions:

1. **Dense Reward**: Increase in volume utilization due to packing the chosen item
2. **Sparse Reward**: Final volume utilization at the end of the episode

Sources: [jumanji/environments/packing/bin_pack/env.py:78-86](), [docs/environments/bin_pack.md:40-50]()

## Tetris Environment

Tetris is a classic game where tetrominoes (shapes made of four blocks) fall from the top of the grid, and the player must position them to create complete horizontal lines.

### State and Observation

The Tetris environment maintains a grid representing filled and empty cells, along with information about the current tetromino.

```mermaid
flowchart LR
    subgraph Observation["Tetris Observation"]
        grid["Grid: int32[num_rows, num_cols]"]
        tetromino["Tetromino: int32[4, 4]"]
        action_mask["Action Mask: bool[4, num_cols]"]
        step_count["Step Count: int32"]
    end
```

Sources: [docs/environments/tetris.md:12-53]()

### Action Space

The action in Tetris is a pair of integers specifying:
1. The X-position where the tetromino will be placed
2. The rotation of the tetromino (0, 90, 180, or 270 degrees)

Sources: [docs/environments/tetris.md:55-57]()

### Reward Function

Tetris uses a dense reward function based on the number of lines cleared in a single move:
- 0 lines: 0 points
- 1 line: 40 points
- 2 lines: 100 points
- 3 lines: 300 points
- 4 lines: 1200 points

Sources: [docs/environments/tetris.md:60-61]()

## Common Implementation Patterns

Packing environments in Jumanji follow several common implementation patterns that enable efficient execution with JAX.

```mermaid
sequenceDiagram
    participant Agent
    participant Env as PackingEnvironment
    participant Generator
    participant State
    participant RewardFn

    Agent->>Env: reset(key)
    Env->>Generator: __call__(key)
    Generator-->>Env: state
    Env->>Env: _make_observation_and_extras(state)
    Env-->>Agent: state, timestep

    loop Until episode end
        Agent->>Env: step(state, action)
        Env->>Env: Check action validity
        alt Action is valid
            Env->>Env: Update state
        end
        Env->>Env: _make_observation_and_extras(state)
        Env->>RewardFn: __call__(state, action, next_state, valid, done)
        RewardFn-->>Env: reward
        Env-->>Agent: next_state, timestep
    end
```

Sources: [jumanji/environments/packing/bin_pack/env.py:256-348]()

### Key Implementation Features

1. **Generator Pattern**: Problem instances are created through specialized generator classes
2. **Action Masking**: Invalid actions are identified through action masks
3. **JAX Compatibility**: All operations use JAX primitives for computational efficiency
4. **Functional Updates**: State is updated functionally to maintain JAX compatibility

Sources: [jumanji/environments/packing/bin_pack/env.py:114-158](), [jumanji/environments/packing/bin_pack/env.py:286-346]()

## Usage Example

Packing environments can be instantiated and interacted with using the standard Jumanji interface:

```python
from jumanji.environments import BinPack
import jax

# Create environment instance
env = BinPack()

# Initialize
key = jax.random.PRNGKey(0)
state, timestep = jax.jit(env.reset)(key)

# Render the initial state
env.render(state)

# Take an action
action = env.action_spec.generate_value()  # Random action
state, timestep = jax.jit(env.step)(state, action)

# Render the updated state
env.render(state)
```

Sources: [jumanji/environments/packing/bin_pack/env.py:102-111]()

## Available Environments

Jumanji provides the following packing environments:

| Environment | Description | Registered Version |
|-------------|-------------|-------------------|
| BinPack | 3D bin packing problem with one container | `BinPack-v2` |
| FlatPack | 2D packing of rectangular items | Not specified in provided files |
| JobShop | Scheduling jobs on machines | Not specified in provided files |
| Knapsack | Selecting items to maximize value under weight constraint | Not specified in provided files |
| Tetris | Game of tetris with falling tetrominoes | `Tetris-v0` |

Sources: [docs/environments/bin_pack.md:53-55](), [docs/environments/tetris.md:64-65]()

---

# Page: Routing Environments

# Routing Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [jumanji/environments/packing/job_shop/env.py](jumanji/environments/packing/job_shop/env.py)
- [jumanji/environments/routing/cvrp/img/city_map.jpeg](jumanji/environments/routing/cvrp/img/city_map.jpeg)
- [jumanji/environments/routing/cvrp/viewer.py](jumanji/environments/routing/cvrp/viewer.py)
- [jumanji/environments/routing/maze/env.py](jumanji/environments/routing/maze/env.py)
- [jumanji/environments/routing/maze/generator.py](jumanji/environments/routing/maze/generator.py)
- [jumanji/environments/routing/multi_cvrp/img/city_map.jpeg](jumanji/environments/routing/multi_cvrp/img/city_map.jpeg)
- [jumanji/environments/routing/multi_cvrp/viewer.py](jumanji/environments/routing/multi_cvrp/viewer.py)
- [jumanji/environments/routing/multi_cvrp/viewer_test.py](jumanji/environments/routing/multi_cvrp/viewer_test.py)
- [jumanji/environments/routing/tsp/img/city_map.jpeg](jumanji/environments/routing/tsp/img/city_map.jpeg)
- [jumanji/environments/routing/tsp/viewer.py](jumanji/environments/routing/tsp/viewer.py)

</details>



This page provides an overview of the routing environments in Jumanji, a category of reinforcement learning environments focused on pathfinding and route optimization problems. These include classic problems like maze navigation, the traveling salesman problem (TSP), and vehicle routing problems where agents must find optimal paths through spaces, often visiting specific locations in an efficient order.

For details about specific routing environments, see their respective pages:
- [Maze Environment](#3.3.1)
- [Connector Environment](#3.3.2)
- [Cleaner Environment](#3.3.3)
- [Multi-CVRP and TSP Environments](#3.4)

## Architecture Overview

All routing environments in Jumanji follow a consistent architecture:

```mermaid
graph TD
    A["Environment<State,ActionSpec,Observation>"] -->|contains| B["State"]
    A -->|provides| C["Observation"]
    A -->|defines| D["Action Spec"]
    A -->|uses| E["Generator"]
    A -->|uses| F["Viewer"]
    
    A -->|implements| G["reset(key)"]
    A -->|implements| H["step(state, action)"]
    A -->|implements| I["render(state)"]
    A -->|implements| J["animate(states)"]
    
    E -->|creates instance| B
    B -->|transformed to| C
    F -->|visualizes| B
```

Sources: [jumanji/environments/routing/maze/env.py:33-329]()

### Common Components

1. **Environment Class**: Each routing environment inherits from `jumanji.env.Environment` and implements core logic
2. **State**: A dataclass containing the complete environment state (positions, maps, etc.)
3. **Observation**: Derived from state, providing information visible to the agent
4. **Action Spec**: Specification of valid actions (typically `specs.DiscreteArray`)
5. **Generator**: Creates environment instances (e.g., random mazes, city layouts)
6. **Viewer**: Renders the environment state for visualization

Sources: [jumanji/environments/routing/maze/env.py:33-329](), [jumanji/environments/routing/maze/generator.py:24-118]()

## Available Routing Environments

The Jumanji library includes the following routing environments:

### Maze

A 2D grid-based environment where an agent navigates from a starting position to a target position while avoiding walls.

```mermaid
graph TD
    A["Agent Position"] -->|navigates| B["2D Grid"]
    B -->|contains| C["Walls"]
    B -->|contains| D["Target Position"]
    E["Actions"] -->|"Up/Right/Down/Left"| A
    A -->|reaches| D -->|reward=1| F["Episode End"]
```

**Key components:**
- **State**: Agent position, target position, wall layout, action mask, step count
- **Actions**: `[0,1,2,3]` corresponding to `[Up, Right, Down, Left]`
- **Reward**: 1 when target is reached, 0 otherwise
- **Termination**: When agent reaches target, no actions available, or time limit exceeded

Sources: [jumanji/environments/routing/maze/env.py:33-329]()

### Capacitated Vehicle Routing Problem (CVRP)

A vehicle routing problem where a vehicle starts at a depot, visits customers with demands, and returns to the depot while respecting capacity constraints.

```mermaid
graph TD
    A["Depot"] -->|start/end| B["Vehicle"]
    B -->|visits| C["Customers"]
    C -->|have| D["Demands"]
    B -->|has| E["Capacity"]
    B -->|constructs| F["Route"]
    F -->|minimizes| G["Total Distance"]
```

**Key components:**
- Vehicle starts at depot, must visit all customers and return to depot
- Each customer has a specific demand that consumes vehicle capacity
- The objective is to minimize the total travel distance

Sources: [jumanji/environments/routing/cvrp/viewer.py:34-249]()

### Multi-CVRP

A multi-agent extension of CVRP where multiple vehicles operate simultaneously from the same depot.

```mermaid
graph TD
    A["Depot"] -->|dispatches| B["Multiple Vehicles"]
    B -->|construct| C["Independent Routes"]
    C -->|serve| D["All Customers"]
    B -->|minimize| E["Total Distance"]
    B -->|respect| F["Capacity Constraints"]
```

**Key components:**
- Multiple vehicles make independent routing decisions
- Each vehicle has its own capacity constraints
- Shared objective of serving all customers efficiently

Sources: [jumanji/environments/routing/multi_cvrp/viewer.py:34-260]()

### Traveling Salesman Problem (TSP)

The classic problem of finding the shortest path that visits all cities exactly once and returns to the origin.

```mermaid
graph TD
    A["Start City"] -->|first/last in tour| B["Complete Tour"]
    B -->|visits| C["All Cities Once"]
    B -->|minimizes| D["Total Distance"]
```

**Key components:**
- Agent must visit all cities exactly once
- The objective is to minimize the total travel distance
- Final destination is the starting city

Sources: [jumanji/environments/routing/tsp/viewer.py:32-169]()

## Common Interface Pattern

All routing environments follow a consistent interface pattern:

```python
# Create environment
env = Maze()  # Or other routing environment

# Initialize
key = jax.random.PRNGKey(0)
state, timestep = jax.jit(env.reset)(key)

# Take a step
action = env.action_spec.generate_value()  # Or agent's policy
state, timestep = jax.jit(env.step)(state, action)

# Visualize
env.render(state)
```

Sources: [jumanji/environments/routing/maze/env.py:69-78]()

## Visualization System

Routing environments provide rich visualization capabilities through their viewer classes:

```mermaid
graph TD
    A["Environment State"] -->|render| B["Static Visualization"]
    C["Sequence of States"] -->|animate| D["Animation"]
    
    E["MatplotlibViewer"] -->|base class for| F["MazeViewer/TSPViewer/CVRPViewer"]
    F -->|implements| G["render(state)"]
    F -->|implements| H["animate(states)"]
```

All the routing environments have specialized viewers that create visualizations using matplotlib:

- **Static renders**: Show the current state
- **Animations**: Visualize state progression over time
- **Background maps**: Some environments (CVRP, TSP) include background maps for context
- **Visual elements**: Routes are displayed with arrows, nodes with appropriate markers

Sources: [jumanji/environments/routing/maze/env.py:295-320](), [jumanji/environments/routing/cvrp/viewer.py:56-74](), [jumanji/environments/routing/tsp/viewer.py:48-67](), [jumanji/environments/routing/multi_cvrp/viewer.py:67-86]()

## State and Observation Structure

Routing environments typically contain the following state elements:

| Environment | State Components | Observation Components |
|-------------|------------------|------------------------|
| Maze | Agent position, target position, walls, action mask, step count, random key | Same as state except random key |
| CVRP | Coordinates, demands, capacity, visitation status, trajectory | Coordinates, demands, capacity, action mask |
| Multi-CVRP | Nodes (coordinates, demands), vehicle states, orders (trajectories) | Nodes, vehicle states, action masks |
| TSP | Coordinates, trajectory, visitation status | Coordinates, visitation status, action mask |

Sources: [jumanji/environments/routing/maze/env.py:58-67]()

## Generator System

Each routing environment has generators that create problem instances:

```mermaid
graph TD
    A["Generator"] -->|abstract class| B["RandomGenerator"]
    A -->|abstract class| C["ToyGenerator"]
    
    B -->|creates| D["Random Problem Instance"]
    C -->|creates| E["Predefined Problem Instance"]
    
    F["Environment"] -->|uses| A
```

The generator system allows for creating both random problem instances and predefined benchmark instances.

Sources: [jumanji/environments/routing/maze/generator.py:24-118]()

---

# Page: Maze Environment

# Maze Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jumanji/environments/commons/maze_utils/maze_rendering.py](jumanji/environments/commons/maze_utils/maze_rendering.py)
- [jumanji/environments/packing/bin_pack/viewer.py](jumanji/environments/packing/bin_pack/viewer.py)
- [jumanji/environments/packing/job_shop/env.py](jumanji/environments/packing/job_shop/env.py)
- [jumanji/environments/packing/job_shop/viewer.py](jumanji/environments/packing/job_shop/viewer.py)
- [jumanji/environments/packing/knapsack/viewer.py](jumanji/environments/packing/knapsack/viewer.py)
- [jumanji/environments/routing/cleaner/viewer.py](jumanji/environments/routing/cleaner/viewer.py)
- [jumanji/environments/routing/connector/viewer.py](jumanji/environments/routing/connector/viewer.py)
- [jumanji/environments/routing/maze/env.py](jumanji/environments/routing/maze/env.py)
- [jumanji/environments/routing/maze/generator.py](jumanji/environments/routing/maze/generator.py)
- [jumanji/environments/routing/maze/viewer.py](jumanji/environments/routing/maze/viewer.py)
- [jumanji/viewer.py](jumanji/viewer.py)

</details>



The Maze environment is a 2D navigation task in Jumanji's routing environments category. This environment challenges an agent to find a path through a maze from a starting position to a target position while avoiding walls. It provides a simple yet effective testbed for pathfinding and exploration algorithms.

## Environment Overview

The Maze environment simulates a 2D grid world with walls, an agent, and a target. The goal is to navigate from the agent's starting position to the target position in the shortest number of steps.

```mermaid
classDiagram
    class Maze {
        +reset(key)
        +step(state, action)
        +observation_spec()
        +action_spec()
        +render(state)
        +animate(states, interval, save_path)
    }
    class State {
        +agent_position: Position
        +target_position: Position
        +walls: Array[bool]
        +action_mask: Array[bool]
        +step_count: int
        +key: PRNGKey
    }
    class Observation {
        +agent_position: Position
        +target_position: Position
        +walls: Array[bool]
        +action_mask: Array[bool]
        +step_count: int
    }
    class Position {
        +row: int
        +col: int
    }
    class Generator {
        <<abstract>>
        +__call__(key)
    }
    class RandomGenerator {
        +num_rows: int
        +num_cols: int
        +__call__(key)
    }
    class ToyGenerator {
        +__call__(key)
    }
    class MazeEnvViewer {
        +render(state, save_path)
        +animate(states, interval, save_path)
    }
    
    Maze --> State : "manages"
    Maze --> Observation : "provides"
    Maze --> Generator : "uses"
    Maze --> MazeEnvViewer : "uses for visualization"
    State --> Position : "contains"
    Observation --> Position : "contains"
    Generator <|-- RandomGenerator
    Generator <|-- ToyGenerator
```

Sources: [jumanji/environments/routing/maze/env.py:34-323](), [jumanji/environments/routing/maze/types.py]()

## State and Observation Structure

The Maze environment uses a structured state representation with the following components:

| Component | Type | Description |
|-----------|------|-------------|
| `agent_position` | Position(row, col) | Current 2D position of the agent |
| `target_position` | Position(row, col) | 2D position of the target |
| `walls` | Boolean array | Grid with `True` for walls and `False` for empty cells |
| `action_mask` | Boolean array | Mask of valid actions (4 directions) |
| `step_count` | Integer | Current step number in episode |
| `key` | PRNGKey | Random key for stochasticity (only in state) |

The observation contains the same information as the state except for the random key. This gives the agent complete information about the environment.

Sources: [jumanji/environments/routing/maze/env.py:34-67](), [jumanji/environments/routing/maze/env.py:123-159]()

## Action Space

The Maze environment has a discrete action space with 4 possible movements:

```mermaid
graph TD
    A["Agent Position"] --> |"Action 0 (Up)"| B["Move Up"]
    A --> |"Action 1 (Right)"| C["Move Right"]
    A --> |"Action 2 (Down)"| D["Move Down"]
    A --> |"Action 3 (Left)"| E["Move Left"]
    
    B --> F["Invalid Move (Wall)"] 
    B --> G["Valid Move (Empty)"]
    C --> F
    C --> G
    D --> F
    D --> G
    E --> F
    E --> G
    
    F --> |"No Movement"| A
    G --> |"Position Update"| H["New Agent Position"]
```

If an action would move the agent into a wall or outside the maze boundaries, the action is considered invalid and the agent doesn't move (no-op).

Sources: [jumanji/environments/routing/maze/env.py:162-168](), [jumanji/environments/routing/maze/env.py:195-227](), [jumanji/environments/routing/maze/constants.py]()

## Maze Generation

The environment supports two types of maze generation:

1. **RandomGenerator** - Creates a randomly generated maze of configurable size
2. **ToyGenerator** - Generates a fixed 5x5 toy maze for testing and demonstration

The generation process ensures that the maze is solvable, with at least one valid path from the agent's starting position to the target position.

```mermaid
graph TD
    A["Maze Creation"] --> B["Choose Generator"]
    B --> C["ToyGenerator"]
    B --> D["RandomGenerator"]
    
    C --> E["Fixed 5x5 Maze"]
    D --> F["Generate Walls with\nmaze_generation.generate_maze()"]
    F --> G["Place Agent and Target\nin Non-Wall Positions"]
    
    E --> H["Create State"]
    G --> H
    
    H --> I["Compute Action Mask"]
    I --> J["Return Initial State"]
```

Sources: [jumanji/environments/routing/maze/generator.py:24-118](), [jumanji/environments/routing/maze/env.py:84-106](), [jumanji/environments/routing/maze/env.py:170-193]()

## Environment Dynamics

### Reset

When the environment is reset:

1. A new maze instance is generated using the specified generator
2. The agent and target positions are initialized
3. The action mask is computed based on valid moves
4. A timestep with the initial observation is returned

Sources: [jumanji/environments/routing/maze/env.py:170-193]()

### Step

The step function updates the environment based on the agent's action:

1. If the action is invalid (leads to a wall), the agent doesn't move
2. Otherwise, the agent's position is updated according to the action
3. A new action mask is computed for the new position
4. The reward is computed (1 if target reached, 0 otherwise)
5. The episode termination is checked
6. A new timestep with updated observation is returned

```mermaid
flowchart TD
    A["step(state, action)"] --> B{"Is action valid?"}
    B -->|"No"| C["No Movement (No-op)"]
    B -->|"Yes"| D["Update Agent Position"]
    C --> E["Compute New Action Mask"]
    D --> E
    E --> F["Check Termination Conditions"]
    F --> G["Compute Reward"]
    G --> H["Return New State and Timestep"]
    
    subgraph "Termination Conditions"
        I["Target Reached"] 
        J["No Actions Available"]
        K["Time Limit Exceeded"]
    end
    
    F --> I
    F --> J
    F --> K
```

Sources: [jumanji/environments/routing/maze/env.py:195-263]()

### Termination Conditions

The episode terminates when any of the following conditions are met:

1. The agent reaches the target position (success)
2. The agent has no valid actions available (dead end)
3. The time limit is exceeded (default is num_rows * num_cols steps)

Sources: [jumanji/environments/routing/maze/env.py:246-253]()

## Visualization

The Maze environment includes visualization capabilities through the `MazeEnvViewer` class:

```mermaid
graph TD
    A["MazeEnvViewer"] --> B["render(state)"]
    A --> C["animate(states, interval, save_path)"]
    
    B --> D["_overlay_agent_and_target(state)"]
    D --> E["Convert state to visual representation"]
    E --> F["Display or return RGB array"]
    
    C --> G["Convert each state to visual representation"]
    G --> H["Create animation"]
    H --> I["Display or save animation"]
```

The visualization displays:
- Empty cells as white
- Walls as black
- The agent as green
- The target as red

Sources: [jumanji/environments/routing/maze/viewer.py:29-92](), [jumanji/environments/commons/maze_utils/maze_rendering.py:31-118](), [jumanji/environments/routing/maze/env.py:295-320]()

## Example Usage

Here's a basic example of how to use the Maze environment:

```python
from jumanji.environments import Maze
import jax
import jax.numpy as jnp

# Create the environment
env = Maze()  # Default is 10x10 random maze

# Reset the environment
key = jax.random.PRNGKey(0)
state, timestep = jax.jit(env.reset)(key)

# Render the initial state
env.render(state)

# Take a random action
action = env.action_spec.generate_value()
state, timestep = jax.jit(env.step)(state, action)

# Render the updated state
env.render(state)

# Run an episode with random actions
states = [state]
while not timestep.last():
    # Random valid action
    valid_actions = jnp.where(state.action_mask)[0]
    key, action_key = jax.random.split(key)
    action_idx = jax.random.choice(action_key, valid_actions)
    
    # Step the environment
    state, timestep = jax.jit(env.step)(state, action_idx)
    states.append(state)

# Create an animation of the episode
env.animate(states, interval=200, save_path="maze_episode.gif")
```

Sources: [jumanji/environments/routing/maze/env.py:69-78]()

## Implementation Details

The Maze environment is implemented using JAX for efficient computation and compatibility with Jumanji's ecosystem. The environment is fully compatible with JAX transformations like `jit`, `vmap`, and `grad`.

The action mask computation is an important part of the implementation. It ensures that only valid actions are considered by checking for boundary conditions and walls:

```mermaid
flowchart LR
    A["_compute_action_mask()"] --> B["For each direction (Up, Right, Down, Left)"]
    B --> C["Check move validity:"]
    C --> D["Within grid boundaries"]
    C --> E["Not moving into a wall"]
    D --> F["Generate boolean mask"]
    E --> F
    F --> G["Return action_mask"]
```

Sources: [jumanji/environments/routing/maze/env.py:265-283]()

---

# Page: Connector Environment

# Connector Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/environments/connector.md](docs/environments/connector.md)
- [jumanji/environments/routing/connector/env.py](jumanji/environments/routing/connector/env.py)
- [jumanji/environments/routing/connector/env_test.py](jumanji/environments/routing/connector/env_test.py)
- [jumanji/environments/routing/connector/reward.py](jumanji/environments/routing/connector/reward.py)
- [jumanji/environments/routing/connector/reward_test.py](jumanji/environments/routing/connector/reward_test.py)
- [jumanji/environments/routing/connector/utils.py](jumanji/environments/routing/connector/utils.py)
- [jumanji/environments/routing/connector/utils_test.py](jumanji/environments/routing/connector/utils_test.py)
- [jumanji/training/configs/env/connector.yaml](jumanji/training/configs/env/connector.yaml)

</details>



The Connector Environment is a gridworld problem where multiple pairs of points (representing sets) must be connected without overlapping paths. Each agent must find a path from its starting position to its target position. As agents move, they leave behind impassable trails, requiring strategic planning to avoid blocking other agents. The environment terminates when all agents either successfully connect to their targets or become blocked with no valid moves available.

## Environment Overview

```mermaid
graph TD
    subgraph "Environment Structure"
        A["Connector Environment"] --> B["State"]
        A --> C["Observation"]
        A --> D["Actions"]
        A --> E["Rewards"]
        
        B --> B1["Grid"]
        B --> B2["Agents"]
        B --> B3["Step Count"]
        
        C --> C1["Grid Representation"]
        C --> C2["Action Mask"]
        C --> C3["Step Count"]
        
        B2 --> B2a["Position"]
        B2 --> B2b["Target"]
        B2 --> B2c["Path"]
        B2 --> B2d["Connected Status"]
        
        D --> D1["No-Op"]
        D --> D2["Up"]
        D --> D3["Right"]
        D --> D4["Down"]
        D --> D5["Left"]
        
        E --> E1["Connected Reward"]
        E --> E2["Timestep Penalty"]
    end
```

Sources: 
- [jumanji/environments/routing/connector/env.py:50-97]()
- [jumanji/environments/routing/connector/reward.py:45-74]()

## State Representation

The Connector environment's state consists of:

1. **Grid**: A 2D integer array representing the game board
2. **Agents**: Collection of agents, each with:
   - ID: Unique identifier
   - Start: Initial position
   - Target: Goal position
   - Position: Current position
   - Connected: Boolean indicating if the agent has reached its target
3. **Step Count**: Current step in the episode

### Grid Encoding Scheme

Each agent has three components on the grid, encoded using a specific numbering system:

| Component | Encoding Pattern | Examples |
|-----------|------------------|----------|
| Position  | 2 + (3 × agent_id) | Agent 0: 2, Agent 1: 5, Agent 2: 8... |
| Target    | 3 + (3 × agent_id) | Agent 0: 3, Agent 1: 6, Agent 2: 9... |
| Path      | 1 + (3 × agent_id) | Agent 0: 1, Agent 1: 4, Agent 2: 7... |

An empty cell is represented by 0.

```mermaid
graph TD
    subgraph "Grid Encoding"
        A[["Example 6x6 Grid"]]
        
        subgraph "Agent 0"
            B0["Position (2)"]
            C0["Target (3)"]
            D0["Path (1)"]
        end
        
        subgraph "Agent 1"
            B1["Position (5)"]
            C1["Target (6)"]
            D1["Path (4)"]
        end
        
        subgraph "Agent 2"
            B2["Position (8)"]
            C2["Target (9)"]
            D2["Path (7)"]
        end
        
        A --- B0
        A --- C0
        A --- D0
        A --- B1
        A --- C1
        A --- D1
        A --- B2
        A --- C2
        A --- D2
    end
```

Sources:
- [jumanji/environments/routing/connector/utils.py:30-42]()
- [jumanji/environments/routing/connector/env.py:317-353]()
- [docs/environments/connector.md:32-61]()

## Observation Space

The observation provided by the environment consists of:

1. **Grid**: A 2D array of shape `(grid_size, grid_size)` containing the encoded grid state.
2. **Action Mask**: Boolean array of shape `(num_agents, 5)` indicating which actions are valid for each agent.
3. **Step Count**: Integer representing the current episode step.

The observation is defined in the `observation_spec` method of the Connector class:

```mermaid
classDiagram
    class Observation {
        +grid: BoundedArray(shape=(grid_size, grid_size), dtype=int32)
        +action_mask: BoundedArray(shape=(num_agents, 5), dtype=bool)
        +step_count: BoundedArray(shape=(), dtype=int32)
    }
    
    class Grid {
        +Empty cells: 0
        +Agent paths: 1, 4, 7, ...
        +Agent positions: 2, 5, 8, ...
        +Agent targets: 3, 6, 9, ...
    }
    
    Observation --> Grid
```

Sources:
- [jumanji/environments/routing/connector/env.py:317-353]()
- [docs/environments/connector.md:16-61]()

## Action Space

The action space is a `MultiDiscreteArray` of shape `(num_agents,)` with each agent selecting from 5 possible actions:

| Action ID | Direction |
|-----------|-----------|
| 0         | No Operation |
| 1         | Up |
| 2         | Right |
| 3         | Down |
| 4         | Left |

The environment provides an action mask in the observation to indicate valid actions for each agent.

Sources:
- [jumanji/environments/routing/connector/env.py:355-369]()
- [docs/environments/connector.md:63-67]()

## Environment Dynamics

```mermaid
sequenceDiagram
    participant User as "User/Agent"
    participant Env as "Connector Environment"
    participant State as "Environment State"
    
    User->>Env: reset(key)
    Env->>State: _generator(key)
    State->>Env: state
    Env->>User: state, timestep
    
    loop Until Terminal
        User->>Env: step(state, action)
        Env->>State: _step_agents(state, action)
        Note over Env,State: Update positions and handle collisions
        State->>Env: new state
        Env->>Env: _reward_fn(state, action, new_state)
        Env->>Env: Check if all agents connected or blocked
        Env->>User: new_state, timestep
    end
```

Sources:
- [jumanji/environments/routing/connector/env.py:127-195]()

### Agent Movement and Collision Handling

When the environment steps, each agent attempts to move according to its action:

1. Each agent's movement is processed through `_step_agent`, checking if the move is valid
2. Potential collisions are handled by `_step_agents`, which:
   - Moves all agents simultaneously
   - Checks for collisions (two agents attempting to occupy the same cell)
   - Creates correction masks to resolve collisions
   - Returns the updated agents and grid

When a collision occurs, the agent with the higher ID remains in its previous position, and the agent with the lower ID gets to move to its new position.

```mermaid
flowchart TD
    A["step(state, action)"] --> B["_step_agents(state, action)"]
    B --> C["Apply all agent moves simultaneously"]
    C --> D["Check for collisions"]
    D --> E["Create correction masks"]
    E --> F["Update agents and grid"]
    F --> G["Return new state"]
    
    H["_step_agent(agent, grid, action)"] --> I["Calculate new position"]
    I --> J{"Is position valid?"}
    J -- "Yes" --> K["Update agent position"]
    J -- "No" --> L["Keep agent in current position"]
```

Sources:
- [jumanji/environments/routing/connector/env.py:197-232]()
- [jumanji/environments/routing/connector/env.py:233-252]()
- [jumanji/environments/routing/connector/utils.py:85-101]()

### Valid Position Checking

The environment determines if a position is valid for an agent to move to based on three criteria:

1. The position is within the grid bounds
2. The cell is either empty or is the agent's target
3. The agent is not already connected to its target

Sources:
- [jumanji/environments/routing/connector/utils.py:103-124]()

## Reward Function

The Connector environment uses a dense reward function by default:

1. **Connection Reward**: +1.0 for each agent that connects to its target on the current step
2. **Timestep Penalty**: -0.03 at each timestep for agents that have not yet connected

The reward is provided as an array of shape `(num_agents,)`, giving each agent its individual reward.

```mermaid
flowchart TD
    A["DenseRewardFn.__call__(state, action, next_state)"] 
    --> B{"Check which agents connected\nthis step"}
    B --> C["Calculate connected_rewards: +1.0 for each\nnewly connected agent"]
    B --> D["Calculate timestep_rewards: -0.03 for each\nnot connected agent"]
    C --> E["Return connected_rewards + timestep_rewards"]
    D --> E
```

Sources:
- [jumanji/environments/routing/connector/reward.py:45-74]()
- [docs/environments/connector.md:69-73]()

## Episode Termination

An episode terminates when:

1. All agents have either connected to their targets or become blocked with no valid moves
2. The time limit is reached (default: 50 steps)

The environment provides a discount factor of 0 for terminated agents and rewards are not provided after termination.

Sources:
- [jumanji/environments/routing/connector/env.py:178-193]()
- [jumanji/environments/routing/connector/env.py:127-147]()

## Usage Example

```python
from jumanji.environments import Connector
import jax

# Create the environment
env = Connector()  # Defaults to 10x10 grid with 10 agents

# Reset the environment
key = jax.random.PRNGKey(0)
state, timestep = jax.jit(env.reset)(key)

# Render the initial state
env.render(state)

# Take a step
action = env.action_spec.generate_value()  # Random action
state, timestep = jax.jit(env.step)(state, action)

# Render the new state
env.render(state)

# Check if episode is done
is_done = timestep.step_type == StepType.LAST

# Access individual components
grid = timestep.observation.grid
action_mask = timestep.observation.action_mask
reward = timestep.reward
```

Sources:
- [jumanji/environments/routing/connector/env.py:87-96]()

## Environment Configuration

The Connector environment can be configured with the following parameters:

- **generator**: Controls how environments are generated (defaults to `RandomWalkGenerator` with grid_size=10 and num_agents=10)
- **reward_fn**: Reward function to use (defaults to `DenseRewardFn`)
- **time_limit**: Maximum steps per episode (defaults to 50)
- **viewer**: Visualization component for rendering (defaults to `ConnectorViewer`)

Sources:
- [jumanji/environments/routing/connector/env.py:99-126]()
- [jumanji/training/configs/env/connector.yaml:1-29]()

---

# Page: Cleaner Environment

# Cleaner Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/environments/cleaner.md](docs/environments/cleaner.md)
- [jumanji/environments/commons/maze_utils/maze_generation.py](jumanji/environments/commons/maze_utils/maze_generation.py)
- [jumanji/environments/commons/maze_utils/maze_generation_test.py](jumanji/environments/commons/maze_utils/maze_generation_test.py)
- [jumanji/environments/routing/cleaner/env.py](jumanji/environments/routing/cleaner/env.py)
- [jumanji/environments/routing/cleaner/env_test.py](jumanji/environments/routing/cleaner/env_test.py)
- [jumanji/environments/routing/cleaner/generator.py](jumanji/environments/routing/cleaner/generator.py)
- [jumanji/environments/routing/cleaner/generator_test.py](jumanji/environments/routing/cleaner/generator_test.py)
- [jumanji/environments/routing/cleaner/types.py](jumanji/environments/routing/cleaner/types.py)

</details>



The Cleaner Environment is a multi-agent, cooperative environment where agents must clean all the dirty tiles in a maze-like room with complex barriers. This document provides a technical overview of the Cleaner environment implementation in the Jumanji framework, covering its architecture, state representation, action space, reward system, and usage patterns.

![Cleaner Environment](../env_anim/cleaner.gif)

## Overview

In the Cleaner environment, multiple agents navigate a grid-based maze with the objective of cleaning as many dirty tiles as possible within a given time budget. The environment starts with most tiles dirty (except the agents' starting position), and agents clean tiles by moving onto them. The maze contains walls that restrict agent movement.

Key features:
- Multi-agent cooperative task
- Randomly generated mazes using a recursive division method
- Shared global reward
- Action masking for valid moves
- Episode termination on invalid actions

Sources: [jumanji/environments/routing/cleaner/env.py:34-113](), [docs/environments/cleaner.md:1-15]()

## Environment Architecture

```mermaid
classDiagram
    class Environment {
        reset(key)
        step(state, action)
        observation_spec()
        action_spec()
        render(state)
    }

    class Cleaner {
        -generator: Generator
        -num_agents: int
        -num_rows: int
        -num_cols: int
        -time_limit: int
        -penalty_per_timestep: float
        +reset(key)
        +step(state, action)
        +render(state)
        +animate(states, interval, save_path)
        -_compute_reward()
        -_compute_action_mask()
        -_update_agents_locations()
        -_clean_tiles_containing_agents()
        -_should_terminate()
    }

    class Generator {
        <<abstract>>
        +num_rows: int
        +num_cols: int
        +num_agents: int
        +__call__(key): State
    }

    class RandomGenerator {
        +__call__(key): State
    }

    class State {
        +grid: Array
        +agents_locations: Array
        +action_mask: Array
        +step_count: int32
        +key: PRNGKey
    }

    class Observation {
        +grid: Array
        +agents_locations: Array
        +action_mask: Array
        +step_count: int32
    }

    class CleanerViewer {
        +render(state)
        +animate(states, interval, save_path)
    }

    Environment <|-- Cleaner
    Generator <|-- RandomGenerator
    Cleaner --> Generator: uses
    Cleaner --> CleanerViewer: uses
    Cleaner ..> State: manipulates
    Cleaner ..> Observation: returns
```

Sources: [jumanji/environments/routing/cleaner/env.py:34-381](), [jumanji/environments/routing/cleaner/generator.py:25-95](), [jumanji/environments/routing/cleaner/types.py:26-61]()

## State Representation

The Cleaner environment uses two main types to represent its state:

1. **State**: The complete internal state of the environment
2. **Observation**: What is exposed to the agent for decision making

```mermaid
flowchart LR
    subgraph "State"
        State["State"]
        Grid["grid: Array(num_rows, num_cols)"]
        AgentLocs["agents_locations: Array(num_agents, 2)"]
        ActionMask["action_mask: Array(num_agents, 4)"]
        StepCount["step_count: int32"]
        Key["key: PRNGKey"]
    end
    
    subgraph "Observation"
        Obs["Observation"]
        ObsGrid["grid: Array(num_rows, num_cols)"]
        ObsAgentLocs["agents_locations: Array(num_agents, 2)"]
        ObsActionMask["action_mask: Array(num_agents, 4)"]
        ObsStepCount["step_count: int32"]
    end
    
    subgraph "Grid Values"
        GridVals["Grid Cell Values"]
        DIRTY["DIRTY = 0"]
        CLEAN["CLEAN = 1"]
        WALL["WALL = 2"]
    end

    State -->|"_observation_from_state()"| Obs
    Grid --> ObsGrid
    AgentLocs --> ObsAgentLocs
    ActionMask --> ObsActionMask
    StepCount --> ObsStepCount
    GridVals -.-> Grid
```

### State Components

- **grid**: A 2D array of shape `(num_rows, num_cols)` representing the maze:
  - `0` (DIRTY): Dirty tiles that need to be cleaned
  - `1` (CLEAN): Already cleaned tiles
  - `2` (WALL): Wall tiles that block movement

- **agents_locations**: Array of shape `(num_agents, 2)` containing the (y, x) coordinates of each agent

- **action_mask**: Boolean array of shape `(num_agents, 4)` indicating which actions are valid for each agent
  - The four actions correspond to up, right, down, left
  - An action is invalid if it would move the agent into a wall or outside the grid

- **step_count**: Counter tracking the current step in the episode

- **key**: Random number generator key for reproducibility (only in State, not in Observation)

Sources: [jumanji/environments/routing/cleaner/types.py:26-61](), [jumanji/environments/routing/cleaner/env.py:322-328]()

## Action Space

The action space is a `MultiDiscreteArray` containing integer values in `[0, 1, 2, 3]` for each agent:

| Action | Direction |
|--------|-----------|
| 0      | Up        |
| 1      | Right     |
| 2      | Down      |
| 3      | Left      |

Each agent selects one action per time step. The action mask provided in the observation indicates which actions are valid for each agent at the current time step.

Sources: [jumanji/environments/routing/cleaner/env.py:153-164](), [docs/environments/cleaner.md:35-46]()

## Step Dynamics

During each step of the environment:

1. The validity of each agent's action is checked against the action mask
2. Agent locations are updated based on valid actions
3. Any tiles containing agents are cleaned
4. Reward is computed based on newly cleaned tiles
5. The action mask is updated for the new state
6. Termination conditions are checked

```mermaid
flowchart TB
    Start["step(state, action)"]
    ValidateAction["_is_action_valid(action, state.action_mask)"]
    UpdateLocations["_update_agents_locations(state.agents_locations, action, is_action_valid)"]
    CleanTiles["_clean_tiles_containing_agents(state.grid, agents_locations)"]
    CreateState["Create new State with updated fields"]
    ComputeReward["_compute_reward(prev_state, state)"]
    CreateObs["_observation_from_state(state)"]
    CheckTerminate["_should_terminate(state, is_action_valid)"]
    ReturnTimeStep["Return state and timestep"]
    
    Start --> ValidateAction
    ValidateAction --> UpdateLocations
    UpdateLocations --> CleanTiles
    CleanTiles --> CreateState
    CreateState --> ComputeReward
    CreateState --> CreateObs
    CreateState --> CheckTerminate
    ComputeReward --> ReturnTimeStep
    CreateObs --> ReturnTimeStep
    CheckTerminate --> ReturnTimeStep
```

Sources: [jumanji/environments/routing/cleaner/env.py:195-253]()

## Reward System

The reward is global and shared among all agents. It consists of:

1. +1 for each tile that was cleaned in the current step
2. A configurable penalty per time step (default: -0.5)

The reward function implementation:
```python
def _compute_reward(self, prev_state: State, state: State) -> chex.Array:
    """Compute the reward by counting the number of tiles which changed from previous state."""
    return jnp.sum(prev_state.grid != state.grid, dtype=float) - self.penalty_per_timestep
```

Since the only grid tiles that can change are dirty tiles becoming clean, this counts the number of newly cleaned tiles.

Sources: [jumanji/environments/routing/cleaner/env.py:290-296](), [docs/environments/cleaner.md:48-51]()

## Termination Conditions

An episode terminates when any of the following conditions are met:

1. An invalid action is selected by any agent
2. All dirty tiles have been cleaned
3. The maximum number of steps (`time_limit`) is reached

The termination check is implemented in the `_should_terminate` method:

```mermaid
flowchart TB
    Start["_should_terminate(state, valid_actions)"]
    CheckValidActions["Check if all actions are valid"]
    CheckDirtyTiles["Check if there are dirty tiles left"]
    CheckTimeLimit["Check if time limit is reached"]
    Combine["Combine conditions with OR"]
    Return["Return boolean result"]
    
    Start --> CheckValidActions
    Start --> CheckDirtyTiles
    Start --> CheckTimeLimit
    CheckValidActions -->|"~valid_actions.all()"| Combine
    CheckDirtyTiles -->|"~(state.grid == DIRTY).any()"| Combine
    CheckTimeLimit -->|"state.step_count >= time_limit"| Combine
    Combine --> Return
```

Sources: [jumanji/environments/routing/cleaner/env.py:358-371](), [docs/environments/cleaner.md:39-46]()

## Maze Generation

The Cleaner environment generates random mazes using the recursive division method implemented in the `RandomGenerator` class.

The generation process:

1. Start with an empty grid (all dirty cells)
2. Generate a maze structure using recursive division (placing walls)
3. Set the agents' starting positions at the top-left corner
4. Clean the top-left tile

```mermaid
flowchart TB
    Start["RandomGenerator.__call__(key)"]
    SplitKey["Split random key"]
    GenerateMaze["maze_generation.generate_maze(num_cols, num_rows, key)"]
    AdaptValues["_adapt_values(maze) - Convert to DIRTY/WALL"]
    SetAgentsLocations["Set agents at (0,0)"]
    CleanFirstTile["Clean tile at (0,0)"]
    CreateState["Create and return State"]
    
    Start --> SplitKey
    SplitKey --> GenerateMaze
    GenerateMaze --> AdaptValues
    AdaptValues --> SetAgentsLocations
    SetAgentsLocations --> CleanFirstTile
    CleanFirstTile --> CreateState
    
    subgraph "Recursive Division Method"
        RecStart["generate_maze()"]
        CreateEmpty["Create empty maze"]
        CreateStack["Create chambers stack (initially whole maze)"]
        WhileLoop["While chambers remain:"]
        PopChamber["Pop chamber from stack"]
        SplitChamber["Split chamber with wall (horizontal/vertical)"]
        CreatePassage["Create passage in wall"]
        PushSubchambers["Push subchambers to stack"]
        
        RecStart --> CreateEmpty
        RecStart --> CreateStack
        CreateStack --> WhileLoop
        WhileLoop --> PopChamber
        PopChamber --> SplitChamber
        SplitChamber --> CreatePassage
        CreatePassage --> PushSubchambers
        PushSubchambers --> WhileLoop
    end
```

Sources: [jumanji/environments/routing/cleaner/generator.py:50-95](), [jumanji/environments/commons/maze_utils/maze_generation.py:15-220]()

## Usage Example

Here's a basic example of how to use the Cleaner environment:

```python
from jumanji.environments import Cleaner
import jax

# Create the environment
env = Cleaner()  # Default: 10x10 grid with 3 agents

# Initialize the environment
key = jax.random.PRNGKey(0)
state, timestep = jax.jit(env.reset)(key)

# Render the initial state
env.render(state)

# Take a random action
action = env.action_spec.generate_value()
state, timestep = jax.jit(env.step)(state, action)

# Render the new state
env.render(state)
```

The environment can be customized with parameters:
- `generator`: Custom generator for maze creation (default: `RandomGenerator` with 10x10 grid, 3 agents)
- `time_limit`: Maximum number of steps (default: num_rows * num_cols)
- `penalty_per_timestep`: Penalty applied each step (default: 0.5)
- `viewer`: Custom viewer for rendering (default: `CleanerViewer` with "human" mode)

Sources: [jumanji/environments/routing/cleaner/env.py:72-81](), [jumanji/environments/routing/cleaner/env.py:84-112]()

## Visualization

The Cleaner environment provides two visualization methods:

1. `render(state)`: Renders a single state
2. `animate(states, interval, save_path)`: Creates an animation from a sequence of states

The visualization shows:
- Walls as black cells
- Dirty tiles as green cells
- Clean tiles as white cells
- Agents as red markers

When rendered, the environment passes the state to the `CleanerViewer` which handles the actual visualization.

Sources: [jumanji/environments/routing/cleaner/env.py:255-280]()

## Registered Versions

The Cleaner environment is registered with the Jumanji registry and can be instantiated using:

```python
import jumanji
env = jumanji.make("Cleaner-v0")
```

Registered versions:
- `Cleaner-v0`: A room of size 10x10 with 3 agents

Sources: [docs/environments/cleaner.md:54-55]()

---

# Page: Multi-CVRP and TSP Environments

# Multi-CVRP and TSP Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [jumanji/environments/logic/minesweeper/env_test.py](jumanji/environments/logic/minesweeper/env_test.py)
- [jumanji/environments/routing/connector/generator_test.py](jumanji/environments/routing/connector/generator_test.py)
- [jumanji/environments/routing/cvrp/img/city_map.jpeg](jumanji/environments/routing/cvrp/img/city_map.jpeg)
- [jumanji/environments/routing/cvrp/viewer.py](jumanji/environments/routing/cvrp/viewer.py)
- [jumanji/environments/routing/maze/env_test.py](jumanji/environments/routing/maze/env_test.py)
- [jumanji/environments/routing/multi_cvrp/env_test.py](jumanji/environments/routing/multi_cvrp/env_test.py)
- [jumanji/environments/routing/multi_cvrp/img/city_map.jpeg](jumanji/environments/routing/multi_cvrp/img/city_map.jpeg)
- [jumanji/environments/routing/multi_cvrp/utils_test.py](jumanji/environments/routing/multi_cvrp/utils_test.py)
- [jumanji/environments/routing/multi_cvrp/viewer.py](jumanji/environments/routing/multi_cvrp/viewer.py)
- [jumanji/environments/routing/multi_cvrp/viewer_test.py](jumanji/environments/routing/multi_cvrp/viewer_test.py)
- [jumanji/environments/routing/robot_warehouse/env_test.py](jumanji/environments/routing/robot_warehouse/env_test.py)
- [jumanji/environments/routing/tsp/env_test.py](jumanji/environments/routing/tsp/env_test.py)
- [jumanji/environments/routing/tsp/img/city_map.jpeg](jumanji/environments/routing/tsp/img/city_map.jpeg)
- [jumanji/environments/routing/tsp/viewer.py](jumanji/environments/routing/tsp/viewer.py)
- [jumanji/training/networks/multi_cvrp/actor_critic.py](jumanji/training/networks/multi_cvrp/actor_critic.py)

</details>



This page documents the Multi-Capacitated Vehicle Routing Problem (Multi-CVRP) and Traveling Salesperson Problem (TSP) environments in Jumanji. These environments are part of the routing environments category and provide reinforcement learning frameworks for solving classic combinatorial optimization problems. For information about other routing environments like Maze, Connector, and Cleaner, see [Routing Environments](#3.3).

## 1. Overview

The Multi-CVRP and TSP environments implement two fundamental problems in operations research and logistics:

- **TSP (Traveling Salesperson Problem)**: Find the shortest possible route that visits all cities exactly once and returns to the origin.
- **Multi-CVRP (Multiple Capacitated Vehicle Routing Problem)**: Find optimal routes for multiple vehicles with limited capacity to serve customers with specific demands while minimizing total distance traveled.

```mermaid
graph TD
    subgraph "Jumanji Routing Environments"
        A["Routing Environments"] --> B["TSP"]
        A --> C["Multi-CVRP"]
        A --> D["Other Routing Environments"]
    end

    subgraph "TSP Components"
        B --> B1["State"]
        B --> B2["Observation"]
        B --> B3["Actions/Rewards"]
        B --> B4["TSPViewer"]
        
        B1 --> B11["Coordinates"]
        B1 --> B12["Visited Mask"]
        B1 --> B13["Trajectory"]
    end

    subgraph "Multi-CVRP Components"
        C --> C1["State"]
        C --> C2["Observation"]
        C --> C3["Actions/Rewards"]
        C --> C4["MultiCVRPViewer"]
        
        C1 --> C11["Vehicles"]
        C1 --> C12["Nodes"]
        C1 --> C13["Time Windows"]
        C1 --> C14["Order"]
    end
```

Sources:
- [jumanji/environments/routing/tsp/env_test.py:1-284]()
- [jumanji/environments/routing/multi_cvrp/env_test.py:1-268]()

## 2. Problem Definitions

### 2.1 TSP (Traveling Salesperson Problem)

The TSP is defined as:
- A set of cities with (x, y) coordinates
- The agent starts at a random city and must visit all cities exactly once
- The goal is to minimize the total distance traveled

The environment offers two reward formulations:
- **Dense rewards**: Negative distance reward at each step
- **Sparse rewards**: Zero reward during the tour, with total negative distance as a final reward

### 2.2 Multi-CVRP (Multiple Capacitated Vehicle Routing Problem)

The Multi-CVRP is defined as:
- A depot and multiple customer nodes with (x, y) coordinates
- Customer nodes have demands that must be satisfied
- Multiple vehicles with limited capacity starting at the depot
- Each customer must be visited by exactly one vehicle
- Vehicles must return to the depot when their capacity is exhausted
- Time windows for each node with penalties for early/late arrivals
- The goal is to minimize the total distance traveled and time penalties

```mermaid
graph LR
    subgraph "TSP Problem"
        A1["Start City"] --> A2["City 1"] 
        A2 --> A3["City 2"]
        A3 --> A4["City 3"]
        A4 --> A5["..."]
        A5 --> A6["Last City"]
        A6 --> A1
    end

    subgraph "Multi-CVRP Problem"
        B1["Depot"] --> B2["Customer 1\nDemand: D1"] 
        B2 --> B3["Customer 2\nDemand: D2"]
        B3 --> B1
        
        B1 --> B4["Customer 3\nDemand: D3"]
        B4 --> B5["Customer 4\nDemand: D4"]
        B5 --> B1
    end
```

Sources:
- [jumanji/environments/routing/tsp/env_test.py:30-142]()
- [jumanji/environments/routing/multi_cvrp/env_test.py:30-187]()
- [jumanji/environments/routing/multi_cvrp/utils_test.py:27-105]()

## 3. Environment Structure

### 3.1 TSP Environment

The TSP environment implements the classic Traveling Salesperson Problem with the following structure:

| Component | Description |
|-----------|-------------|
| **State** | Tracks city coordinates, current position, visited mask, trajectory, and number of visited cities |
| **Observation** | Provides city coordinates and an action mask indicating unvisited cities |
| **Action** | Integer representing the next city to visit |
| **Reward** | Either dense (distance-based) or sparse (final tour length) |
| **Terminal Condition** | All cities visited or invalid action (revisiting a city) |

### 3.2 Multi-CVRP Environment

The Multi-CVRP environment extends the routing problem to multiple vehicles with capacity constraints:

| Component | Description |
|-----------|-------------|
| **State** | Contains vehicles (positions, capacities, times, distances), nodes (coordinates, demands), time windows, coefficients for penalties, and order/step tracking |
| **Observation** | Provides node information, vehicle positions, and action masks |
| **Action** | Array of integers representing the next customer to visit for each vehicle |
| **Reward** | Based on distance traveled and time window penalties |
| **Terminal Condition** | All customer demands satisfied or invalid action |

```mermaid
classDiagram
    class TSPState {
        +coordinates: Array[num_cities, 2]
        +position: Integer
        +visited_mask: Array[num_cities]
        +trajectory: Array[num_cities]
        +num_visited: Integer
    }
    
    class MultiCVRPState {
        +vehicles: VehicleInfo
        +nodes: NodeInfo
        +windows: TimeWindowInfo
        +coeffs: CoefficientInfo
        +order: Array[num_vehicles, max_steps]
        +step_count: Integer
        +key: PRNGKey
    }
    
    class VehicleInfo {
        +positions: Array[num_vehicles]
        +capacities: Array[num_vehicles]
        +local_times: Array[num_vehicles]
        +distances: Array[num_vehicles]
    }
    
    class NodeInfo {
        +coordinates: Array[num_nodes, 2]
        +demands: Array[num_nodes]
    }
    
    class TimeWindowInfo {
        +start: Array[num_nodes]
        +end: Array[num_nodes]
    }
    
    MultiCVRPState *-- VehicleInfo
    MultiCVRPState *-- NodeInfo
    MultiCVRPState *-- TimeWindowInfo
```

Sources:
- [jumanji/environments/routing/tsp/env_test.py:30-109]()
- [jumanji/environments/routing/multi_cvrp/env_test.py:30-134]()

## 4. State and Observation Spaces

### 4.1 TSP State and Observation

The TSP state includes:
- `coordinates`: Array of (x, y) coordinates for each city
- `position`: Current position of the agent (-1 at the start)
- `visited_mask`: Binary mask indicating which cities have been visited
- `trajectory`: Array tracking the order of visited cities
- `num_visited`: Counter for the number of visited cities

The TSP observation includes:
- City coordinates
- Action mask indicating valid (unvisited) cities

### 4.2 Multi-CVRP State and Observation

The Multi-CVRP state is more complex, including:
- **Vehicles**:
  - `positions`: Current node indices for each vehicle
  - `capacities`: Remaining capacity for each vehicle
  - `local_times`: Current time for each vehicle
  - `distances`: Total distance traveled by each vehicle
- **Nodes**:
  - `coordinates`: Array of (x, y) coordinates for depot and customers
  - `demands`: Demand quantity for each node (0 for depot)
- **Time Windows**:
  - `start`: Earliest arrival time for each node
  - `end`: Latest arrival time for each node
- **Coefficients**:
  - `early`: Penalty coefficients for arriving too early
  - `late`: Penalty coefficients for arriving too late
- **Tracking**:
  - `order`: Matrix of node indices visited by each vehicle
  - `step_count`: Current step counter

The Multi-CVRP observation includes:
- Node coordinates and demands
- Vehicle positions
- Action mask indicating valid destinations for each vehicle

```mermaid
graph TD
    subgraph "TSP State Transitions"
        TS1["Initial State\nNo cities visited"] -->|"Select city i"| TS2["Visit city i\nMark as visited"]
        TS2 -->|"Select unvisited city j"| TS3["Visit city j\nMark as visited"]
        TS3 -->|"Continue until all visited"| TS4["Terminal State\nAll cities visited"]
        TS2 -->|"Select already visited city"| TSX["Terminal State\nInvalid action"]
    end

    subgraph "Multi-CVRP State Transitions"
        MC1["Initial State\nAll vehicles at depot"] -->|"Select customers"| MC2["Vehicles visit customers\nUpdate capacities & times"]
        MC2 -->|"Select new customers"| MC3["Continue routing"]
        MC2 -->|"Return to depot"| MC4["Refill capacity\nContinue or terminate"]
        MC2 -->|"Select invalid destination"| MCX["Terminal State\nInvalid action"]
        MC3 -->|"All demands satisfied"| MCT["Terminal State\nComplete solution"]
    end
```

Sources:
- [jumanji/environments/routing/tsp/env_test.py:30-109]()
- [jumanji/environments/routing/multi_cvrp/env_test.py:30-134]()
- [jumanji/environments/routing/multi_cvrp/constants.py]() (inferred from test files)

## 5. Action Spaces and Dynamics

### 5.1 TSP Action Space and Dynamics

The TSP environment has a discrete action space representing the next city to visit:
- Actions are integers in range [0, num_cities - 1]
- Valid actions are cities that haven't been visited yet
- The action mask in the observation indicates valid actions
- Taking an invalid action (visiting an already visited city) terminates the episode with a large penalty

### 5.2 Multi-CVRP Action Space and Dynamics

The Multi-CVRP environment has a multi-discrete action space:
- Each vehicle selects a destination node (customer or depot)
- Actions are integers in range [0, num_customers]
- Valid actions depend on vehicle capacity and customer demands
- The action mask indicates valid destinations for each vehicle
- Vehicles must return to the depot (index 0) when capacity is insufficient
- Time windows introduce additional constraints

```mermaid
flowchart LR
    subgraph "TSP Action Dynamics"
        TA1["Select next city"] --> TA2["Update position"]
        TA2 --> TA3["Update visited mask"]
        TA3 --> TA4["Update trajectory"]
        TA4 --> TA5["Compute reward"]
    end

    subgraph "Multi-CVRP Action Dynamics"
        MA1["Select destinations\nfor each vehicle"] --> MA2["Update positions"]
        MA2 --> MA3["Update capacities"]
        MA3 --> MA4["Update local times"]
        MA4 --> MA5["Compute distance penalties"]
        MA5 --> MA6["Compute time window penalties"]
        MA6 --> MA7["Update order and step count"]
    end
```

Sources:
- [jumanji/environments/routing/tsp/env_test.py:85-126]()
- [jumanji/environments/routing/multi_cvrp/env_test.py:135-187]()

## 6. Reward Functions

### 6.1 TSP Reward Functions

The TSP environment supports two reward formulations:

1. **Dense Reward**:
   - After each step, the reward is the negative Euclidean distance between the previous and current city
   - Invalid actions result in a large negative reward (penalty)
   - Total reward is the negative of the total tour length

2. **Sparse Reward**:
   - Zero reward for each step during the tour
   - At the end of the episode, a single reward is given as the negative of the total tour length
   - Invalid actions still result in a large negative reward (penalty)

### 6.2 Multi-CVRP Reward Function

The Multi-CVRP reward function combines multiple components:
- Distance penalties: Negative Euclidean distance traveled by all vehicles
- Time window penalties:
  - Early arrival penalty: `early_coef * (window_start - arrival_time)` when arriving before the time window
  - Late arrival penalty: `late_coef * (arrival_time - window_end)` when arriving after the time window
- The goal is to minimize the total penalties

```mermaid
graph LR
    subgraph "TSP Dense Reward"
        DR1["Step t"] -->|"Select city i"| DR2["Step t+1"]
        DR2 -->|"Reward = -distance(t,t+1)"| DR3["Step t+2"]
    end

    subgraph "TSP Sparse Reward"
        SR1["Step t"] -->|"Select city i\nReward = 0"| SR2["Step t+1"]
        SR2 -->|"Select city j\nReward = 0"| SR3["..."]
        SR3 -->|"Complete tour"| SR4["Terminal\nReward = -total_distance"]
    end

    subgraph "Multi-CVRP Reward"
        MR1["Vehicle states"] --> MR2["Compute distance penalties"]
        MR1 --> MR3["Compute time window penalties"]
        MR2 --> MR4["Total reward"]
        MR3 --> MR4
    end
```

Sources:
- [jumanji/environments/routing/tsp/env_test.py:143-284]()
- [jumanji/environments/routing/multi_cvrp/env_test.py:188-246]()
- [jumanji/environments/routing/multi_cvrp/utils_test.py:27-56]()

## 7. Visualization

Both environments provide visualization capabilities through dedicated viewer classes:

### 7.1 TSP Visualization

The `TSPViewer` class visualizes the TSP environment:
- Renders cities as nodes on a map
- Draws the current tour path with arrows indicating direction
- Supports rendering individual states and creating animations of solution trajectories
- Uses a city map background image for context

### 7.2 Multi-CVRP Visualization

The `MultiCVRPViewer` class visualizes the Multi-CVRP environment:
- Renders the depot as a rectangle and customers as circles
- Uses different colors to distinguish routes for each vehicle
- Draws routes with arrows showing direction
- Groups routes that start and end at the depot
- Supports animations showing the solution process

```mermaid
flowchart TD
    subgraph "TSP Visualization"
        TV1["TSPViewer"] --> TV2["render()"]
        TV1 --> TV3["animate()"]
        TV2 --> TV4["Display current state\nwith city nodes and tour"]
        TV3 --> TV5["Create animation of\nsolution trajectory"]
    end

    subgraph "Multi-CVRP Visualization"
        MV1["MultiCVRPViewer"] --> MV2["render()"]
        MV1 --> MV3["animate()"]
        MV2 --> MV4["Display current state with\ndepot, customers, and vehicle routes"]
        MV3 --> MV5["Create animation of\nsolution process"]
    end
```

Sources:
- [jumanji/environments/routing/tsp/viewer.py:1-170]()
- [jumanji/environments/routing/multi_cvrp/viewer.py:1-261]()

## 8. Implementation Details

### 8.1 TSP Implementation

The TSP environment has these key implementation details:
- JAX-based implementation for efficient processing
- State represented as a dataclass with arrays for trajectory tracking
- Two reward variants (dense and sparse) with identical interfaces
- Support for automatic masking of invalid actions
- Euclidean distance calculation for reward computation

### 8.2 Multi-CVRP Implementation

The Multi-CVRP environment has additional complexity:
- Support for problem generation with customizable parameters
- Time window constraints with early/late penalties
- Vehicle capacity tracking and constraints
- Distance calculation between consecutive nodes
- Support for different numbers of vehicles and customers
- Problem generation utilities for creating random instances

```mermaid
classDiagram
    class Environment {
        +reset(key: PRNGKey)
        +step(state, action)
        +observation_spec()
        +action_spec()
    }
    
    class TSP {
        -num_cities: int
        -sparse_reward: bool
        +reset(key)
        +step(state, action)
    }
    
    class MultiCVRP {
        -num_vehicles: int
        -num_customers: int
        -max_capacity: float
        -map_max: int
        +reset(key)
        +step(state, action)
        -_update_state(state, action)
        -_state_to_observation(state)
        -_state_to_timestep(state, reward, done)
    }
    
    Environment <|-- TSP
    Environment <|-- MultiCVRP
```

Sources:
- [jumanji/environments/routing/tsp/env_test.py:1-284]()
- [jumanji/environments/routing/multi_cvrp/env_test.py:1-268]()
- [jumanji/environments/routing/multi_cvrp/utils_test.py:1-106]()

## 9. Usage Examples

### 9.1 Basic TSP Environment Usage

The TSP environment can be used as follows:

```python
import jax
import jumanji

# Create the environment
env = jumanji.make("TSP-v1", num_cities=20, sparse_reward=False)

# Reset the environment
key = jax.random.PRNGKey(0)
state, timestep = env.reset(key)

# Take steps in the environment
action = jnp.argmax(timestep.observation.action_mask)  # Greedy selection
state, timestep = env.step(state, action)

# Visualize the current state
env.render(state)
```

### 9.2 Basic Multi-CVRP Environment Usage

The Multi-CVRP environment can be used as follows:

```python
import jax
import jumanji

# Create the environment
env = jumanji.make("MultiCVRP-v1", num_vehicles=2, num_customers=10)

# Reset the environment
key = jax.random.PRNGKey(0)
state, timestep = env.reset(key)

# Sample actions based on action masks
def select_actions(key, observation):
    subkeys = jax.random.split(key, env._num_vehicles)
    return jax.vmap(lambda k, mask: jax.random.choice(
        k, jnp.arange(len(mask)), p=mask))(subkeys, observation.action_mask)

# Take steps in the environment
key, subkey = jax.random.split(key)
actions = select_actions(subkey, timestep.observation)
state, timestep = env.step(state, actions)

# Visualize the current state
env.render(state)
```

Sources:
- [jumanji/environments/routing/tsp/env_test.py:196-234]()
- [jumanji/environments/routing/multi_cvrp/env_test.py:248-264]()

## 10. Integration with Training

Both environments are designed to work with reinforcement learning algorithms and can be used with Jumanji's training framework. The Multi-CVRP environment has specialized actor-critic networks available in the `jumanji/training/networks/multi_cvrp/` directory.

Key integration points:
- Both environments follow the standard Jumanji interface
- They provide properly shaped observation and action spaces
- They include action masking to enforce constraints
- They have meaningful reward functions aligned with the optimization objectives

For more information about the training system, see [Training Loop and Agents](#4.1).

Sources:
- [jumanji/training/networks/multi_cvrp/actor_critic.py:1-41]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jumanji/__init__.py](jumanji/__init__.py)
- [jumanji/environments/__init__.py](jumanji/environments/__init__.py)
- [jumanji/environments/routing/lbf/viewer.py](jumanji/environments/routing/lbf/viewer.py)
- [jumanji/training/configs/config.yaml](jumanji/training/configs/config.yaml)
- [jumanji/training/evaluator.py](jumanji/training/evaluator.py)
- [jumanji/training/loggers.py](jumanji/training/loggers.py)
- [jumanji/training/networks/__init__.py](jumanji/training/networks/__init__.py)
- [jumanji/training/networks/connector/actor_critic.py](jumanji/training/networks/connector/actor_critic.py)
- [jumanji/training/setup_train.py](jumanji/training/setup_train.py)
- [jumanji/training/train.py](jumanji/training/train.py)
- [jumanji/training/utils.py](jumanji/training/utils.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

The Training System in Jumanji provides a comprehensive infrastructure for training and evaluating reinforcement learning agents on Jumanji environments. It includes components for agent setup, environment configuration, logging, evaluation, and neural network architectures tailored for specific environment categories.

This document covers how the training system is structured, how to configure and use it, and explains the key components that make up the training pipeline.

Sources: [jumanji/training/setup_train.py:1-498](), [jumanji/training/train.py:1-116]()

## Architecture Overview

The Training System is built with a modular design that allows for flexible configuration of training experiments. It's optimized for JAX-based environments and leverages parallelization to scale across multiple devices.

```mermaid
flowchart TD
    A["Configuration (OmegaConf)"] --> B["Training Setup"]
    B --> C["Environment Setup"]
    B --> D["Agent Setup"]
    B --> E["Logger Setup"] 
    B --> F["Evaluator Setup"]
    B --> G["Training State Setup"]
    
    C --> H["Training Loop"]
    D --> H
    E --> H
    F --> H
    G --> H
    
    D --> D1["A2C Agent"]
    D --> D2["Random Agent"]
    
    D1 --> N["Networks"]
    D2 --> RP["Random Policies"]
    
    N --> N1["Actor Network"]
    N --> N2["Critic Network"]
    
    H --> H1["Learner Steps"]
    H --> H2["Evaluation"]
    H --> H3["Logging"]
    
    E --> E1["TensorboardLogger"]
    E --> E2["NeptuneLogger"]
    E --> E3["TerminalLogger"]
    
    F --> F1["Stochastic Evaluator"]
    F --> F2["Greedy Evaluator"]
```

Sources: [jumanji/training/setup_train.py:40-161](), [jumanji/training/train.py:38-67]()

## Setup Process

The training system is initialized through a series of setup functions defined in `setup_train.py`. These functions create and configure all necessary components for training.

```mermaid
sequenceDiagram
    participant Config as "Configuration"
    participant Setup as "Setup Functions"
    participant Env as "Environment"
    participant Agent as "Agent"
    participant Logger as "Logger"
    participant Evaluator as "Evaluator"
    participant State as "Training State"
    
    Config->>Setup: Hydra Config
    Setup->>Env: setup_env(cfg)
    Note over Env: Wrapped with VmapAutoResetWrapper
    
    Setup->>Agent: setup_agent(cfg, env)
    Note over Agent: A2C or Random Agent
    
    Setup->>Logger: setup_logger(cfg)
    Note over Logger: Tensorboard, Neptune or Terminal
    
    Setup->>Evaluator: setup_evaluators(cfg, agent)
    Note over Evaluator: Stochastic and Greedy evaluators
    
    Setup->>State: setup_training_state(env, agent, key)
    Note over State: Initialized params and environment state
    
    State-->>Setup: TrainingState object
    Env-->>Setup: Environment object
    Agent-->>Setup: Agent object
    Logger-->>Setup: Logger object
    Evaluator-->>Setup: Evaluator objects
```

Sources: [jumanji/training/setup_train.py:69-498]()

### Environment Setup

The environment setup process creates a Jumanji environment instance and applies appropriate wrappers:

```python
def setup_env(cfg: DictConfig) -> Environment:
    env = _make_raw_env(cfg)
    env = VmapAutoResetWrapper(env)
    return env
```

For multi-agent environments like Level-Based Foraging, Connector, or Search and Rescue, a `MultiToSingleWrapper` is applied to convert them to single-agent environments before vectorization.

Sources: [jumanji/training/setup_train.py:92-103]()

### Agent Setup

The agent setup process creates either a Random or A2C agent based on configuration:

```mermaid
flowchart TD
    A["setup_agent(cfg, env)"] -->|"cfg.agent == random"| B["RandomAgent"]
    A -->|"cfg.agent == a2c"| C["A2CAgent"]
    
    B --> D["_setup_random_policy(cfg, env)"]
    C --> E["_setup_actor_critic_networks(cfg, env)"]
    
    D --> D1["Environment-specific random policy"]
    E --> E1["Environment-specific actor-critic networks"]
    
    E --> F["optax.adam optimizer"]
    
    E1 --> G["Actor Network"]
    E1 --> H["Critic Network"]
```

The system provides environment-specific network architectures and random policies for all supported environments.

Sources: [jumanji/training/setup_train.py:106-134](), [jumanji/training/setup_train.py:137-217](), [jumanji/training/setup_train.py:220-438]()

### Logger Setup

The logger setup creates one of three supported logger types:

1. **TensorboardLogger** - Logs metrics to Tensorboard
2. **NeptuneLogger** - Logs metrics to the Neptune.ai platform
3. **TerminalLogger** - Logs metrics to the terminal

The logger system also supports checkpointing when configured.

Sources: [jumanji/training/setup_train.py:69-89](), [jumanji/training/loggers.py:32-247]()

### Training State Setup

The training state setup initializes the state required for training, including:
- Parameter state (agent parameters)
- Acting state (environment state, timestep, PRNGKey)
- Vectorization across devices

```python
def setup_training_state(env: Environment, agent: Agent, key: chex.PRNGKey) -> TrainingState:
    # Initialize params
    params_state = agent.init_params(params_key)
    
    # Initialize environment states
    env_state, timestep = jax.pmap(env.reset, axis_name="devices")(reset_keys_per_worker)
    
    # Initialize acting state
    acting_state = ActingState(
        state=env_state,
        timestep=timestep,
        key=acting_key_per_worker_device,
        episode_count=jnp.zeros(num_local_devices, float),
        env_step_count=jnp.zeros(num_local_devices, float),
    )
    
    # Build training state
    training_state = TrainingState(
        params_state=jax.device_put_replicated(params_state, jax.local_devices()),
        acting_state=acting_state,
    )
    return training_state
```

Sources: [jumanji/training/setup_train.py:458-498]()

## Network Architectures

The training system provides tailored neural network architectures for each supported environment. These are defined in the `jumanji/training/networks` directory.

```mermaid
flowchart TD
    A["make_actor_critic_networks_*"] --> B["ActorCriticNetworks"]
    B --> C["policy_network: FeedForwardNetwork"]
    B --> D["value_network: FeedForwardNetwork"] 
    B --> E["parametric_action_distribution"]
    
    C --> F["Haiku Transform"]
    D --> G["Haiku Transform"]
    
    F --> H["init_fn"]
    F --> I["apply_fn"]
    
    G --> J["init_fn"] 
    G --> K["apply_fn"]
    
    E --> L["Categorical"]
    E --> M["MultiCategorical"]
    E --> N["Gaussian"]
```

For each environment, specialized network architectures are provided that handle the unique observation and action spaces:

| Environment Type | Network Features |
|------------------|------------------|
| Grid-based (Snake, Maze, etc.) | Convolutional networks |
| Combinatorial (TSP, CVRP, etc.) | Transformer-based architectures |
| Puzzle games (Rubik's Cube, Sudoku) | Custom architectures |
| Multi-agent (Connector, LBF) | Specialized encodings and attention mechanisms |

Sources: [jumanji/training/networks/__init__.py:16-111](), [jumanji/training/networks/connector/actor_critic.py:40-252]()

## Training Loop

The training loop manages the iterative process of training the agent, evaluating performance, and logging results.

```mermaid
flowchart TD
    A["train.py main loop"] --> B["Evaluation Phase"]
    A --> C["Training Phase"]
    
    B --> B1["Stochastic Evaluation"]
    B --> B2["Greedy Evaluation"]
    
    B1 --> D["Log Results"]
    B2 --> D
    
    C --> C1["epoch_fn (pmapped)"]
    C1 --> C2["agent.run_epoch (scan)"]
    C2 --> C3["Multiple learner steps"]
    
    C3 --> E["Log Results"]
    
    F["Timer"] --> B
    F --> C
```

The training loop is structured around epochs, with each epoch consisting of:
1. Evaluation phase (stochastic and greedy policies)
2. Training phase (multiple learner steps)
3. Logging of metrics

The loop is optimized for JAX using `pmap` for device parallelism and `scan` for efficient looping.

Sources: [jumanji/training/train.py:38-113]()

## Configuration System

The training system uses Hydra for configuration management, allowing flexible configuration of all components:

```mermaid
flowchart TD
    A["config.yaml"] --> B["Environment Configs"]
    A --> C["Agent Selection"]
    A --> D["Logger Config"]
    
    B --> B1["Environment-specific configs"]
    B1 --> B2["Network configs"]
    B1 --> B3["Training configs"]
    B1 --> B4["Evaluation configs"]
    
    C --> C1["random"]
    C --> C2["a2c"]
    
    D --> D1["Logger type"]
    D --> D2["Checkpoint settings"]
```

The main configuration defines:
- Environment selection and parameters
- Agent type (random or a2c)
- Logging configuration
- Training hyperparameters

Sources: [jumanji/training/configs/config.yaml:1-13](), [pyproject.toml:1-114]()

## Evaluation System

The evaluation system measures agent performance during training using both stochastic and greedy policies.

```mermaid
flowchart TD
    A["Evaluator"] --> B["eval_env: Environment"]
    A --> C["agent: Agent"]
    A --> D["total_batch_size: int"]
    A --> E["stochastic: bool"]
    
    A --> F["run_evaluation()"]
    F --> G["generate_evaluations (pmapped)"]
    G --> H["_generate_evaluations"]
    H --> I["_eval_one_episode (vmapped)"]
    
    I --> J["episode_return"]
    I --> K["episode_length"]
    I --> L["environment-specific metrics"]
```

The Evaluator runs multiple environment episodes in parallel and collects performance metrics:
- Episode return (cumulative reward)
- Episode length
- Environment-specific success metrics

Sources: [jumanji/training/evaluator.py:30-157]()

## Logging System

The logging system tracks and records metrics throughout the training process.

```mermaid
flowchart TD
    A["Logger (Abstract Base Class)"] --> B["write()"]
    A --> C["close()"]
    A --> D["upload_checkpoint()"]
    
    A --> E["NoOpLogger"]
    A --> F["TerminalLogger"]
    A --> G["ListLogger"]
    A --> H["TensorboardLogger"]
    A --> I["NeptuneLogger"]
    
    F --> F1["Print to console"]
    H --> H1["Write to TensorBoard files"]
    I --> I1["Upload to Neptune.ai"]
    
    H --> J["Checkpoint saving"]
    I --> J
```

Each logger type provides different capabilities:
- **TerminalLogger**: Simple text output to the console
- **TensorboardLogger**: Visualization through TensorBoard
- **NeptuneLogger**: Remote experiment tracking with Neptune.ai

Sources: [jumanji/training/loggers.py:32-247]()

## Usage Example

To run training with the default configuration:

```bash
python -m jumanji.training.train
```

To customize configuration:

```bash
python -m jumanji.training.train env=snake agent=a2c logger.type=tensorboard
```

The training system provides a range of pre-defined configurations for different environments in the `jumanji/training/configs` directory.

Sources: [jumanji/training/train.py:39-115](), [jumanji/training/configs/config.yaml:1-13]()

---

# Page: Training Loop and Agents

# Training Loop and Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jumanji/__init__.py](jumanji/__init__.py)
- [jumanji/environments/__init__.py](jumanji/environments/__init__.py)
- [jumanji/environments/routing/lbf/viewer.py](jumanji/environments/routing/lbf/viewer.py)
- [jumanji/training/configs/config.yaml](jumanji/training/configs/config.yaml)
- [jumanji/training/evaluator.py](jumanji/training/evaluator.py)
- [jumanji/training/loggers.py](jumanji/training/loggers.py)
- [jumanji/training/networks/__init__.py](jumanji/training/networks/__init__.py)
- [jumanji/training/networks/connector/actor_critic.py](jumanji/training/networks/connector/actor_critic.py)
- [jumanji/training/setup_train.py](jumanji/training/setup_train.py)
- [jumanji/training/train.py](jumanji/training/train.py)
- [jumanji/training/utils.py](jumanji/training/utils.py)
- [pyproject.toml](pyproject.toml)

</details>



This document explains Jumanji's training infrastructure, focusing on the training loop and agent implementations. It covers how training is structured, the types of agents available, and how they integrate with environments to enable reinforcement learning experiments. For details about specific neural network architectures used, see [Actor-Critic Networks](#4.2), and for information on monitoring training progress, see [Logging and Evaluation](#4.3).

## Training Process Overview

The Jumanji training system offers a complete pipeline for reinforcement learning experiments with JAX. It includes components for environment setup, agent configuration, training loops, evaluation, and logging.

```mermaid
flowchart TD
    A["Training Configuration (config.yaml)"] --> B["setup_train.py"]
    B --> C["Environment Setup"]
    B --> D["Agent Setup"]
    B --> E["Logger Setup"]
    B --> F["Evaluator Setup"]
    B --> G["Training State Setup"]
    
    C --> H["train.py (Main Loop)"]
    D --> H
    E --> H
    F --> H
    G --> H
    
    H --> I["Training Loop"]
    I --> J["Evaluation Phase"]
    I --> K["Learning Phase"]
    I --> L["Logging Phase"]
    
    M["Environment Networks"] --> D
    
    E --> O["TensorboardLogger"]
    E --> P["NeptuneLogger"]
    E --> Q["TerminalLogger"]
    
    R["A2C Agent"] --> D
    S["Random Agent"] --> D
```

Sources: [jumanji/training/train.py](), [jumanji/training/setup_train.py](), [jumanji/training/loggers.py]()

## Training State Structure

The training system maintains a state that includes all essential information for the training process. This state is comprised of:

```mermaid
classDiagram
    class TrainingState {
        +params_state: ParamsState
        +acting_state: ActingState
    }
    
    class ParamsState {
        +params: AgentParameters
        +optimizer_state: OptimizerState
    }
    
    class ActingState {
        +state: EnvironmentState
        +timestep: TimeStep
        +key: PRNGKey
        +episode_count: float
        +env_step_count: float
    }
    
    TrainingState --> ParamsState: contains
    TrainingState --> ActingState: contains
```

The `TrainingState` is initialized by the `setup_training_state` function which:
1. Initializes agent parameters
2. Sets up environment states across multiple devices
3. Creates the acting state with random keys for each device
4. Places the components on the appropriate devices for parallel training

Sources: [jumanji/training/setup_train.py:458-498]()

## Agent Types and Interface

Jumanji provides two agent implementations: a random agent for baselines and an A2C (Advantage Actor-Critic) agent for learning. Both implement a common interface.

```mermaid
classDiagram
    class Agent {
        +env: Environment
        +n_steps: int
        +total_batch_size: int
        +init_params(key): ParamsState
        +run_epoch(state): Tuple[TrainingState, Metrics]
        +make_policy(params, stochastic): Policy
    }
    
    class RandomAgent {
        +random_policy: RandomPolicy
        +run_epoch(state): Tuple[TrainingState, Metrics]
    }
    
    class A2CAgent {
        +actor_critic_networks: ActorCriticNetworks
        +optimizer: optax.GradientTransformation
        +normalize_advantage: bool
        +discount_factor: float
        +bootstrapping_factor: float
        +l_pg: float
        +l_td: float
        +l_en: float
        +run_epoch(state): Tuple[TrainingState, Metrics]
    }
    
    Agent <|-- RandomAgent: implements
    Agent <|-- A2CAgent: implements
```

The agent setup is handled by the `setup_agent` function, which:
1. Creates the appropriate agent based on configuration
2. Initializes environment-specific networks or random policies
3. Configures agent hyperparameters

Sources: [jumanji/training/setup_train.py:106-134]()

### Random Agent

The `RandomAgent` provides a non-learning baseline that selects actions randomly according to each environment's action space. The appropriate random policy is created for each environment type through specialized factory functions.

Sources: [jumanji/training/setup_train.py:137-217]()

### A2C Agent

The `A2CAgent` implements the Advantage Actor-Critic algorithm with:
- Policy (actor) network for action selection
- Value (critic) network for state-value estimation
- Advantage estimation to reduce gradient variance
- Configurable hyperparameters for policy gradient, temporal difference, and entropy regularization

The agent uses environment-specific neural network architectures constructed via factory functions.

Sources: [jumanji/training/setup_train.py:220-438]()

## Training Loop Execution

The main training loop in `train.py` orchestrates the entire training process:

```mermaid
sequenceDiagram
    participant Config as "Configuration"
    participant Setup as "setup_train.py"
    participant Train as "train.py"
    participant Agent as "Agent"
    participant Evaluator as "Evaluator"
    participant Logger as "Logger"
    
    Config->>Setup: Load configuration
    Setup->>Train: Create env, agent, evaluators, logger
    
    loop For each epoch
        Train->>Evaluator: Run stochastic evaluation
        Evaluator->>Train: Return metrics
        Train->>Logger: Log stochastic evaluation metrics
        
        alt Not a random agent
            Train->>Evaluator: Run greedy evaluation
            Evaluator->>Train: Return metrics
            Train->>Logger: Log greedy evaluation metrics
        end
        
        Train->>Agent: Run training epoch
        Agent->>Train: Return updated state and metrics
        Train->>Logger: Log training metrics
    end
```

The loop structure is implemented in a JAX-efficient way:
1. The inner training loop is wrapped in a `jax.pmap` function for parallel execution
2. Environment interactions are vectorized across multiple devices
3. Evaluations run complete episodes with current policy parameters
4. Metrics are collected and logged for training and evaluation phases

Sources: [jumanji/training/train.py:40-115]()

## Environment Integration

Environments are prepared for training through a series of wrappers:

```mermaid
flowchart LR
    A["Raw Environment"] --> B["MultiToSingleWrapper"]
    B --> C["VmapAutoResetWrapper"]
    C --> D["Training-Ready Environment"]
    
    subgraph "Multi-agent to Single-agent (if needed)"
        B
    end
    
    subgraph "Vectorization and Auto-Reset"
        C
    end
```

The `setup_env` function:
1. Creates the base environment using `jumanji.make`
2. Applies `MultiToSingleWrapper` for multi-agent environments (LBF, Connector, Search and Rescue)
3. Applies `VmapAutoResetWrapper` to vectorize across batch dimensions and handle episode resets

Sources: [jumanji/training/setup_train.py:92-103]()

## Evaluation System

The evaluation system assesses agent performance periodically during training:

```mermaid
flowchart TD
    A["Evaluator"] --> B["_generate_evaluations"]
    B --> C["_eval_one_episode"]
    C --> D["Environment Interactions"]
    D --> E["Metric Calculation"]
    
    F["Agent Policy"] --> C
    
    subgraph "Per Batch Item"
        C
        D
        E
    end
    
    subgraph "Vectorized Across Batch"
        B
    end
```

Two evaluation modes are supported:
- **Stochastic evaluation**: Uses the agent's standard (exploratory) policy
- **Greedy evaluation**: Uses a deterministic policy that selects the highest-probability actions

The `Evaluator` class handles:
1. Running episodes to completion
2. Computing metrics like episode return and length
3. Aggregating metrics across the evaluation batch
4. Returning metrics for logging

Sources: [jumanji/training/evaluator.py:30-157]()

## Configuration System

Training is configured through YAML files using Hydra:

| Configuration Section | Purpose | Example Options |
|----------------------|---------|----------------|
| `env` | Environment selection and parameters | `snake`, `bin_pack`, `cleaner`, etc. |
| `agent` | Agent type selection | `random`, `a2c` |
| `env.a2c` | A2C algorithm parameters | `learning_rate`, `discount_factor` |
| `env.network` | Neural network parameters | `num_channels`, `transformer_num_heads` |
| `env.training` | Training loop parameters | `n_steps`, `total_batch_size` |
| `env.evaluation` | Evaluation parameters | `eval_total_batch_size` |
| `logger` | Logging configuration | `type`, `save_checkpoint` |

The configuration system allows for comprehensive customization of the training process for each environment.

Sources: [jumanji/training/configs/config.yaml]()

## Logging System

The logging system records metrics during training for analysis and visualization:

```mermaid
classDiagram
    class Logger {
        +write(data, label, env_steps)
        +close()
        +upload_checkpoint()
    }
    
    class TensorboardLogger {
        +writer: SummaryWriter
        +write(data, label, env_steps)
    }
    
    class NeptuneLogger {
        +run: NeptuneRun
        +write(data, label, env_steps)
    }
    
    class TerminalLogger {
        +write(data, label, env_steps)
    }
    
    Logger <|-- TensorboardLogger: extends
    Logger <|-- NeptuneLogger: extends
    Logger <|-- TerminalLogger: extends
```

The logging system:
1. Records metrics such as rewards, losses, and environment-specific statistics
2. Supports different output formats (console, TensorBoard, Neptune)
3. Handles checkpoint saving and uploading when configured
4. Ensures only loggable values are recorded (scalars, not arrays)

Sources: [jumanji/training/loggers.py:32-247]()

## Using the Training System

To run training with the Jumanji system:

1. Configure training parameters in a YAML file
2. Run the training script with appropriate configuration overrides:
   ```
   python -m jumanji.training.train env=snake agent=a2c
   ```
3. Monitor progress through the configured logger
4. Analyze results and tune hyperparameters as needed

The modular design allows for easy extension with new environments, agents, and logging systems.

Sources: [jumanji/training/train.py:39-115]()

---

# Page: Actor-Critic Networks

# Actor-Critic Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/environments/bin_pack.md](docs/environments/bin_pack.md)
- [docs/environments/tetris.md](docs/environments/tetris.md)
- [jumanji/environments/logic/graph_coloring/env.py](jumanji/environments/logic/graph_coloring/env.py)
- [jumanji/environments/logic/minesweeper/env_test.py](jumanji/environments/logic/minesweeper/env_test.py)
- [jumanji/environments/packing/bin_pack/env.py](jumanji/environments/packing/bin_pack/env.py)
- [jumanji/environments/routing/connector/generator_test.py](jumanji/environments/routing/connector/generator_test.py)
- [jumanji/environments/routing/maze/env_test.py](jumanji/environments/routing/maze/env_test.py)
- [jumanji/environments/routing/multi_cvrp/env_test.py](jumanji/environments/routing/multi_cvrp/env_test.py)
- [jumanji/environments/routing/multi_cvrp/utils_test.py](jumanji/environments/routing/multi_cvrp/utils_test.py)
- [jumanji/environments/routing/robot_warehouse/env_test.py](jumanji/environments/routing/robot_warehouse/env_test.py)
- [jumanji/environments/routing/tsp/env_test.py](jumanji/environments/routing/tsp/env_test.py)
- [jumanji/training/networks/graph_coloring/actor_critic.py](jumanji/training/networks/graph_coloring/actor_critic.py)
- [jumanji/training/networks/mmst/actor_critic.py](jumanji/training/networks/mmst/actor_critic.py)
- [jumanji/training/networks/multi_cvrp/actor_critic.py](jumanji/training/networks/multi_cvrp/actor_critic.py)
- [jumanji/training/networks/tsp/actor_critic.py](jumanji/training/networks/tsp/actor_critic.py)

</details>



This page documents the actor-critic neural network architectures used in Jumanji for various reinforcement learning environments. Actor-critic networks form the core of the policy-based agents that learn to solve the complex environments provided in Jumanji. For more information about the overall training system, see [Training System](#4).

## Core Architecture

The Jumanji library uses a modular design for actor-critic networks, with a common interface but environment-specific implementations. These networks form the brain of the agents that interact with Jumanji environments.

```mermaid
classDiagram
    class ActorCriticNetworks {
        +policy_network: FeedForwardNetwork
        +value_network: FeedForwardNetwork
        +parametric_action_distribution
    }
    
    class FeedForwardNetwork {
        +init
        +apply
    }
    
    class ParametricDistribution {
        +sample(key, params)
        +log_prob(params, actions)
        +entropy(params)
    }
    
    ActorCriticNetworks --> FeedForwardNetwork : policy_network
    ActorCriticNetworks --> FeedForwardNetwork : value_network
    ActorCriticNetworks --> ParametricDistribution : parametric_action_distribution
    
    class CategoricalParametricDistribution {
        +sample(key, params)
        +log_prob(params, actions)
        +entropy(params)
    }
    
    class MultiCategoricalParametricDistribution {
        +sample(key, params)
        +log_prob(params, actions)
        +entropy(params)
    }
    
    ParametricDistribution <|-- CategoricalParametricDistribution
    ParametricDistribution <|-- MultiCategoricalParametricDistribution
```

Sources:
- jumanji/training/networks/tsp/actor_critic.py
- jumanji/training/networks/graph_coloring/actor_critic.py
- jumanji/training/networks/multi_cvrp/actor_critic.py
- jumanji/training/networks/mmst/actor_critic.py

Each `ActorCriticNetworks` instance consists of:

1. **Policy Network**: A neural network that maps observations to action logits.
2. **Value Network**: A neural network that estimates the expected return from the current state.
3. **Parametric Action Distribution**: A component that defines how to sample actions and calculate probabilities.

## Environment-Specific Implementations

Jumanji provides specialized actor-critic network implementations for each environment category. Each implementation follows a similar pattern but is tailored to the specific observation and action space of the environment.

```mermaid
flowchart TD
    A["make_actor_critic_networks_X()"] --> B["Environment object"]
    A --> C["Network hyperparameters"]
    A --> D["ActorCriticNetworks instance"]
    
    D --> E["policy_network"]
    D --> F["value_network"]
    D --> G["parametric_action_distribution"]
    
    E --> H["XTorso network"]
    F --> H
    
    H --> I["TransformerBlock layers"]
    I --> J["MultiHeadAttention"]
    I --> K["Feed-forward MLP"]
    
    E --> L["Policy head MLP"]
    F --> M["Value head MLP"]
    
    G --> N["CategoricalParametricDistribution"]
    G --> O["MultiCategoricalParametricDistribution"]
```

Sources:
- jumanji/training/networks/tsp/actor_critic.py
- jumanji/training/networks/graph_coloring/actor_critic.py
- jumanji/training/networks/multi_cvrp/actor_critic.py
- jumanji/training/networks/mmst/actor_critic.py

### Common Network Architecture

Most environment-specific implementations follow this architecture:

1. A "Torso" module processes observations using transformer architectures
2. The policy network uses the torso's output to generate action logits
3. The value network uses the torso's output to estimate state values

For example, a typical network implementation looks like:

```mermaid
flowchart TB
    subgraph "XTorso class"
        A["Observation"] --> B["Feature embedding"]
        B --> C["Self-attention layers"]
        C --> D["Cross-attention layers"]
        D --> E["Final embeddings"]
    end
    
    subgraph "Actor Network"
        E --> F["MLP layer(s)"]
        F --> G["Action logits"]
        G --> H["Mask invalid actions"]
    end
    
    subgraph "Critic Network"
        E --> I["Global pooling"]
        I --> J["MLP layer(s)"]
        J --> K["Value estimate"]
    end
```

Sources:
- jumanji/training/networks/tsp/actor_critic.py
- jumanji/training/networks/graph_coloring/actor_critic.py
- jumanji/training/networks/multi_cvrp/actor_critic.py
- jumanji/training/networks/mmst/actor_critic.py

## Network Building Functions

Each environment category has a dedicated function to create its actor-critic networks:

| Environment | Function | Parameter Distribution |
|-------------|----------|------------------------|
| TSP | `make_actor_critic_networks_tsp` | Categorical |
| Graph Coloring | `make_actor_critic_networks_graph_coloring` | Categorical |
| Multi-CVRP | `make_actor_critic_networks_multicvrp` | MultiCategorical |
| MMST | `make_actor_critic_networks_mmst` | MultiCategorical |

These functions take the environment instance and network hyperparameters as input and return an `ActorCriticNetworks` instance.

Sources:
- jumanji/training/networks/tsp/actor_critic.py
- jumanji/training/networks/graph_coloring/actor_critic.py
- jumanji/training/networks/multi_cvrp/actor_critic.py
- jumanji/training/networks/mmst/actor_critic.py

## Transformer-Based Architecture

All actor-critic implementations in Jumanji use transformer-based architectures for processing observations. This allows the networks to handle the complex structure of environment states.

```mermaid
classDiagram
    class TransformerBlock {
        +num_heads
        +key_size
        +mlp_units
        +model_size
        +__call__(query, key, value, mask)
    }
    
    class MultiHeadAttention {
        +num_heads
        +key_size
        +model_size
        +__call__(query, key, value, mask)
    }
    
    class MLP {
        +units
        +__call__(x)
    }
    
    TransformerBlock --> MultiHeadAttention
    TransformerBlock --> MLP
    
    class TSPTorso {
        +transformer_num_blocks
        +transformer_num_heads
        +transformer_key_size
        +transformer_mlp_units
        +model_size
        +__call__(coordinates, mask)
    }
    
    class GraphColoringTorso {
        +num_transformer_layers
        +transformer_num_heads
        +transformer_key_size
        +transformer_mlp_units
        +model_size
        +__call__(observation)
    }
    
    class MultiCVRPTorso {
        +num_vehicles
        +num_customers
        +num_layers_vehicles
        +num_layers_customers
        +transformer_num_heads
        +transformer_key_size
        +transformer_mlp_units
        +model_size
        +__call__(observation)
    }
    
    class MMSTTorso {
        +num_transformer_layers
        +transformer_num_heads
        +transformer_key_size
        +transformer_mlp_units
        +model_size
        +__call__(observation)
    }
    
    TSPTorso --> TransformerBlock
    GraphColoringTorso --> TransformerBlock
    MultiCVRPTorso --> TransformerBlock
    MMSTTorso --> TransformerBlock
```

Sources:
- jumanji/training/networks/tsp/actor_critic.py
- jumanji/training/networks/graph_coloring/actor_critic.py
- jumanji/training/networks/multi_cvrp/actor_critic.py
- jumanji/training/networks/mmst/actor_critic.py
- jumanji/training/networks/transformer_block.py

## Environment-Specific Network Examples

### TSP (Traveling Salesman Problem)

The TSP actor-critic network processes city coordinates using a transformer architecture:

1. The `TSPTorso` class embeds city coordinates and applies self-attention blocks.
2. The actor network generates action logits using cross-attention between the current city, initial city, and city embeddings.
3. The critic network estimates values based on a similar cross-attention mechanism.

Key implementation details:
- Creates a query from the current city, initial city, and optionally the mean of all cities
- Uses masked self-attention to focus only on unvisited cities
- Returns logits that are masked to prevent selecting already visited cities

Sources:
- jumanji/training/networks/tsp/actor_critic.py

### Graph Coloring

The Graph Coloring actor-critic network processes the graph adjacency matrix, color assignments, and the current node being colored:

1. The `GraphColoringTorso` class creates embeddings for nodes and colors.
2. Self-attention and cross-attention layers process the relationships between nodes and colors.
3. The actor network generates logits for selecting a color for the current node.
4. The critic network estimates the expected return from the current state.

Key components:
- Attention masks based on the adjacency matrix
- Cross-attention between nodes and colors
- Focus on the current node for action selection

Sources:
- jumanji/training/networks/graph_coloring/actor_critic.py

### Multi-CVRP (Capacitated Vehicle Routing Problem)

The Multi-CVRP actor-critic network processes information about vehicles, customers, demands, and time windows:

1. The `MultiCVRPTorso` class processes vehicle and customer information separately.
2. Cross-attention layers model the relationships between vehicles and customers.
3. The actor network generates logits for assigning customers to vehicles.
4. The critic network estimates the expected return based on the combined embeddings.

Key features:
- Separate encoders for vehicles and customers
- Cross-attention between vehicles and customers
- Special handling for the depot node

Sources:
- jumanji/training/networks/multi_cvrp/actor_critic.py

### MMST (Multi-agent Maximum Spanning Tree)

The MMST actor-critic network processes graph information and agent positions:

1. The `MMSTTorso` class embeds node types and agent positions.
2. Self-attention layers process the structure of the graph.
3. Cross-attention layers model the relationships between agents and nodes.
4. The actor network generates action logits for each agent.
5. The critic network estimates the expected return based on all embeddings.

Key components:
- Node and agent embeddings
- Self-attention on nodes and agents
- Cross-attention between agents and nodes

Sources:
- jumanji/training/networks/mmst/actor_critic.py

## Usage Examples

Actor-critic networks are typically used within a reinforcement learning training loop. For each environment, the corresponding actor-critic network is created and then used to generate actions and estimate values.

```python
# Example usage (pseudocode)
env = jumanji.make("TSP-v0")
networks = make_actor_critic_networks_tsp(
    tsp=env,
    transformer_num_blocks=3,
    transformer_num_heads=8,
    transformer_key_size=16,
    transformer_mlp_units=[64, 64],
    mean_cities_in_query=True,
)

# In the training loop
logits = networks.policy_network.apply(params, observation)
actions = networks.parametric_action_distribution.sample(key, logits)
values = networks.value_network.apply(params, observation)
```

For more details on the training loop, see [Training Loop and Agents](#4.1).

---

# Page: Logging and Evaluation

# Logging and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jumanji/training/evaluator.py](jumanji/training/evaluator.py)
- [jumanji/training/loggers.py](jumanji/training/loggers.py)
- [jumanji/training/networks/connector/actor_critic.py](jumanji/training/networks/connector/actor_critic.py)
- [jumanji/training/train.py](jumanji/training/train.py)
- [jumanji/training/utils.py](jumanji/training/utils.py)

</details>



This document covers the logging and evaluation infrastructure in the Jumanji framework. These systems are responsible for tracking metrics during training, saving model checkpoints, and evaluating agent performance in reinforcement learning environments. For information about the training loop or agent implementations that use these systems, see [Training Loop and Agents](#4.1).

## Logger System Architecture

Jumanji implements a flexible logging system with multiple backend options. All loggers derive from a common abstract base class.

```mermaid
classDiagram
    class Logger {
        +__init__(save_checkpoint, checkpoint_file_name)
        +write(data, label, env_steps)
        +close()
        +upload_checkpoint()
        +is_loggable(value)
        +__enter__()
        +__exit__()
        -_save_and_upload_checkpoint()
        -_get_variables()
    }
    
    class NoOpLogger {
        +__init__()
        +write(data, label, env_steps)
    }
    
    class TerminalLogger {
        +__init__(name, save_checkpoint)
        +write(data, label, env_steps)
        -_format_values(data)
    }
    
    class ListLogger {
        +__init__(save_checkpoint)
        +history
        +write(data, label, env_steps)
    }
    
    class TensorboardLogger {
        +__init__(name, save_checkpoint)
        +writer
        +write(data, label, env_steps)
        +close()
    }
    
    class NeptuneLogger {
        +__init__(name, project, cfg, save_checkpoint)
        +run
        +write(data, label, env_steps)
        +close()
        +upload_checkpoint()
    }
    
    Logger <|-- NoOpLogger
    Logger <|-- TerminalLogger
    Logger <|-- ListLogger
    Logger <|-- TensorboardLogger
    Logger <|-- NeptuneLogger
```

Sources: [jumanji/training/loggers.py:32-108](), [jumanji/training/loggers.py:111-125](), [jumanji/training/loggers.py:128-155](), [jumanji/training/loggers.py:158-174](), [jumanji/training/loggers.py:176-206](), [jumanji/training/loggers.py:209-247]()

### Base Logger Class

The abstract `Logger` class provides a unified interface for all logging implementations. It acts as a context manager, handling setup and teardown operations, including checkpoint saving.

Key methods include:
- `write()`: Records metrics data during training or evaluation
- `is_loggable()`: Determines if a value can be logged (supports scalars and 0-dim arrays)
- `close()`: Performs cleanup when logging is complete
- `upload_checkpoint()`: Handles checkpoint uploads (implemented by specific loggers)

Sources: [jumanji/training/loggers.py:32-108]()

### Logger Implementations

Jumanji provides several concrete logger implementations:

| Logger | Description | Key Features |
|--------|-------------|--------------|
| `NoOpLogger` | A dummy logger that does nothing | Used in multi-node training where only the master node logs |
| `TerminalLogger` | Formats and prints metrics to the console | Human-readable output with configurable formatting |
| `ListLogger` | Stores metrics history in memory as lists | Useful for post-processing or analysis |
| `TensorboardLogger` | Logs metrics to TensorBoard | Enables visualization of training progress |
| `NeptuneLogger` | Integrates with Neptune.ai platform | Experiment tracking with remote storage |

Sources: [jumanji/training/loggers.py:111-125](), [jumanji/training/loggers.py:128-155](), [jumanji/training/loggers.py:158-174](), [jumanji/training/loggers.py:176-206](), [jumanji/training/loggers.py:209-247]()

## Evaluation System

The evaluation system centers around the `Evaluator` class, which handles running trained agents in environments to measure their performance.

```mermaid
flowchart TD
    A["Evaluator"] --> B["_eval_one_episode()"]
    A --> C["_generate_evaluations()"]
    A --> D["run_evaluation()"]
    
    subgraph "Key Components"
        B --- B1["Policy execution"]
        B --- B2["Metric collection"]
        C --- C1["Vectorized evaluation"]
        C --- C2["Parallel device execution"]
        D --- D1["Creates evaluation keys"]
        D --- D2["Executes evaluations"]
    end
    
    E["Environment"] --> A
    F["Agent"] --> A
    G["JAX transformations"] --> A
    G1["jax.pmap"] --> G
    G2["jax.vmap"] --> G
```

Sources: [jumanji/training/evaluator.py:30-157]()

### Evaluator Architecture

The `Evaluator` class leverages JAX's transformation capabilities for efficient parallel evaluation:

1. **Initialization**: Sets up the evaluation environment, agent, and batch size configuration
2. **Episode Evaluation**: `_eval_one_episode()` executes a single episode with the agent's policy
3. **Batch Evaluation**: `_generate_evaluations()` uses `jax.vmap` to vectorize evaluation
4. **Device Parallelism**: `run_evaluation()` uses `jax.pmap` to execute across devices

Sources: [jumanji/training/evaluator.py:33-58](), [jumanji/training/evaluator.py:60-121](), [jumanji/training/evaluator.py:123-145](), [jumanji/training/evaluator.py:147-157]()

### Metrics Collection

Standard metrics collected during evaluation include:
- `episode_return`: Total reward accumulated during an episode
- `episode_length`: Number of steps taken in an episode
- Environment-specific metrics from `timestep.extras`

These metrics are averaged across the evaluation batch and returned to the training loop.

Sources: [jumanji/training/evaluator.py:114-121]()

## Integration in Training Loop

The training loop integrates both logging and evaluation into a complete workflow:

```mermaid
sequenceDiagram
    participant TrainingLoop as "Training Loop (train.py)"
    participant Evaluator as "Evaluator"
    participant Agent as "Agent"
    participant Logger as "Logger"
    
    Note over TrainingLoop: For each epoch
    
    TrainingLoop->>Evaluator: run_evaluation(stochastic)
    Evaluator->>TrainingLoop: stochastic_metrics
    TrainingLoop->>Logger: write(stochastic_metrics, "eval_stochastic")
    
    TrainingLoop->>Evaluator: run_evaluation(greedy)
    Evaluator->>TrainingLoop: greedy_metrics
    TrainingLoop->>Logger: write(greedy_metrics, "eval_greedy")
    
    TrainingLoop->>Agent: epoch_fn(training_state)
    Agent->>TrainingLoop: updated_state, training_metrics
    TrainingLoop->>Logger: write(training_metrics, "train")
```

Sources: [jumanji/training/train.py:70-111]()

In each training epoch, the system:

1. Performs stochastic evaluation (with exploration)
2. Logs stochastic evaluation metrics
3. Performs greedy evaluation (deterministic policy)
4. Logs greedy evaluation metrics
5. Executes a training epoch
6. Logs training metrics

This provides consistent tracking of both training progress and agent performance.

## Creating Custom Loggers

To implement a custom logger, extend the `Logger` base class and implement at minimum the `write` method:

```python
class CustomLogger(Logger):
    def __init__(self, save_checkpoint=False):
        super().__init__(save_checkpoint=save_checkpoint)
        # Custom initialization
        
    def write(self, data, label=None, env_steps=None):
        # Custom logging logic
        
    def close(self):
        # Cleanup resources
```

## Example: Logger Usage in Training

The following demonstrates how loggers are integrated into the training process:

```python
# Setup logger based on configuration
logger = setup_logger(cfg)

# Use as context manager to handle setup/teardown
with logger:
    for i in range(num_epochs):
        # Run evaluation
        metrics = evaluator.run_evaluation(training_state, eval_key)
        
        # Log evaluation results
        logger.write(
            data=utils.first_from_device(metrics),
            label="eval",
            env_steps=env_steps
        )
        
        # Run training
        training_state, metrics = agent.run_epoch(training_state)
        
        # Log training results
        logger.write(
            data=utils.first_from_device(metrics),
            label="train",
            env_steps=env_steps
        )
```

Sources: [jumanji/training/train.py:70-111](), [jumanji/training/utils.py:23-25]()

## Common Metrics

The following table shows common metrics collected during evaluation and training:

| Metric | Description | Source |
|--------|-------------|--------|
| `episode_return` | Total reward accumulated in an episode | Evaluator |
| `episode_length` | Number of steps in an episode | Evaluator |
| `policy_loss` | Policy gradient loss | Agent |
| `value_loss` | Value function loss | Agent |
| `entropy_loss` | Entropy regularization loss | Agent |
| `total_loss` | Combined loss value | Agent |
| `avg_reward` | Average reward per step | Agent |
| `avg_discount` | Average discount factor | Agent |

These metrics provide insights into both the agent's learning progress and its performance in the environment.

---

# Page: Development and Deployment

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs_deploy.yml](.github/workflows/docs_deploy.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [jumanji/version.py](jumanji/version.py)
- [requirements/requirements-dev.txt](requirements/requirements-dev.txt)

</details>



This document provides information about the development process, package structure, and deployment mechanisms for the Jumanji codebase. It covers version management, development environment setup, and the CI/CD pipelines used for package and documentation deployment. For more detailed information on specific aspects, see:

- [Package Structure](#5.1)
- [Documentation System](#5.2)
- [Testing and Quality Assurance](#5.3)

## Version Management

Jumanji follows semantic versioning principles. The version is maintained in a dedicated file:

```python
__version__ = "1.1.0"
```

This version string is used throughout the codebase and in the deployment process to ensure consistency across documentation, package metadata, and releases.

Sources: [jumanji/version.py:15-15]()

## Development Environment Setup

### Development Dependencies

Jumanji uses a comprehensive set of development tools for testing, documentation generation, code quality assurance, and deployment. These dependencies are specified in the requirements-dev.txt file:

| Category | Tools |
|----------|-------|
| Testing | pytest, pytest-cov, pytest-mock, pytest-parallel, pytest-xdist |
| Documentation | mkdocs, mkdocs-material, mkdocstrings, mkdocs-mermaid2-plugin |
| Code Quality | mypy, pre-commit, coverage |
| Other | livereload, pymdown-extensions, testfixtures |

### Development Tools Architecture

**Jumanji Development Tooling Structure**

```mermaid
graph TD
    A["Development Environment"] --> B["Testing Tools"]
    A --> C["Documentation Tools"]
    A --> D["Code Quality Tools"]
    
    B --> B1["pytest"]
    B --> B2["pytest-cov"]
    B --> B3["pytest-parallel"]
    B --> B4["pytest-xdist"]
    
    C --> C1["mkdocs"]
    C --> C2["mkdocs-material"]
    C --> C3["mkdocstrings[python]"]
    C --> C4["mkdocs-mermaid2-plugin"]
    
    D --> D1["mypy"]
    D --> D2["pre-commit"]
    D --> D3["coverage"]
```

Sources: [requirements/requirements-dev.txt:1-22]()

## Continuous Integration and Deployment

Jumanji uses GitHub Actions for automated deployment of both the package to PyPI and the documentation to GitHub Pages.

### Package Deployment Workflow

When a new release is published on GitHub, the release workflow automatically builds and publishes the package to PyPI.

**PyPI Release Process**

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant GH as "GitHub"
    participant WF as "release.yml workflow"
    participant PYPI as "PyPI"
    
    DEV->>GH: "Create Release"
    GH->>WF: "Trigger workflow"
    Note over WF: "Runs on ubuntu-latest"
    WF->>WF: "actions/checkout@v4"
    WF->>WF: "actions/setup-python@v5"
    WF->>WF: "pip install --upgrade pip hatch twine"
    WF->>WF: "hatch build"
    WF->>PYPI: "twine upload dist/*"
    Note over PYPI: "Package published"
```

The key components of the release workflow include:
- Triggered by the publication of a GitHub release
- Uses `hatch` to build the package
- Uses `twine` to upload to PyPI
- Authentication via PyPI token stored in GitHub Secrets

Sources: [.github/workflows/release.yml:1-28]()

### Documentation Deployment Workflow

The documentation is automatically deployed to GitHub Pages whenever changes are pushed to the main branch.

**Documentation Deployment Process**

```mermaid
flowchart TD
    A["Push to main branch"] --> B["docs_deploy.yml workflow"]
    B --> C["python:3.12.6 container"]
    C --> D["Install dependencies"]
    D --> E["Checkout repository"]
    E --> F["Install package with dev dependencies"]
    F --> G["Configure Git trust directories"]
    G --> H["Build docs with mkdocs"]
    H --> I["Deploy to GitHub Pages"]
    
    D --> |"apt-get install rsync"| D1
    F --> |"pip install .[dev]"| F1
    H --> |"mkdocs build --verbose --site-dir docs_public"| H1
    I --> |"JamesIves/github-pages-deploy-action@v4"| I1
```

The documentation workflow:
1. Runs on push to the main branch
2. Uses a Python 3.12.6 container
3. Installs the package with development dependencies
4. Configures Git security settings
5. Builds documentation using MkDocs
6. Deploys to GitHub Pages using a dedicated action

Sources: [.github/workflows/docs_deploy.yml:1-36]()

## Development and Deployment Lifecycle

The following diagram illustrates the complete development and deployment lifecycle for Jumanji:

**Jumanji Development Lifecycle**

```mermaid
flowchart TD
    A["Local Development"] --> B["Feature Branch"]
    B --> C["Testing & Quality Checks"]
    C --> D["Pull Request"]
    D --> E["Code Review"]
    E --> F["Merge to main"]
    
    F --> G["Documentation Deployment"]
    F --> H["Version Update"]
    H --> I["GitHub Release"]
    I --> J["PyPI Deployment"]
    
    C --> |"pytest"| C1
    C --> |"mypy"| C2
    C --> |"pre-commit"| C3
    
    G --> |"docs_deploy.yml"| G1
    J --> |"release.yml"| J1
    
    H --> |"Update version.py"| H1
```

This diagram shows how code flows from development through testing, review, and eventual deployment to both PyPI (for the package) and GitHub Pages (for documentation).

Sources: [jumanji/version.py:15-15](), [.github/workflows/release.yml:1-28](), [.github/workflows/docs_deploy.yml:1-36]()

## Project Structure and Organization

The Jumanji project follows a modular organization that separates core components, environments, training systems, and supporting utilities.

**Jumanji Repository Structure**

```mermaid
graph TD
    A["Jumanji Repository"] --> B["Source Code (jumanji/)"]
    A --> C["Documentation (docs/)"]
    A --> D["CI/CD (.github/)"]
    A --> E["Configuration Files"]
    
    B --> B1["Core Environment Framework"]
    B --> B2["Environment Categories"]
    B --> B3["Training System"]
    B --> B4["Wrappers"]
    B --> B5["version.py"]
    
    D --> D1["Workflows"]
    D1 --> D1a["release.yml"]
    D1 --> D1b["docs_deploy.yml"]
    
    E --> E1["requirements/"]
    E --> E2["pyproject.toml"]
    E --> E3["mkdocs.yml"]
```

The key directories and files include:
- `jumanji/`: Main package code
- `docs/`: Documentation source files
- `.github/workflows/`: CI/CD workflow definitions
- `requirements/`: Dependency specifications
- Configuration files: `pyproject.toml`, `mkdocs.yml`

Sources: [jumanji/version.py:15-15](), [.github/workflows/release.yml:1-28](), [.github/workflows/docs_deploy.yml:1-36](), [requirements/requirements-dev.txt:1-22]()

## Package Distribution Process

The package distribution process starts with a version update and culminates in a PyPI release. This process ensures that users can easily install Jumanji using pip.

**Package Release and Distribution Process**

```mermaid
graph LR
    A["Update version.py"] --> B["Create GitHub Release"]
    B --> C["Trigger release.yml workflow"]
    C --> D["Build package with hatch"]
    D --> E["Upload to PyPI with twine"]
    E --> F["Available for pip install"]
    
    A --> |"__version__ = '1.1.0'"| A1
    D --> |"Creates dist/ directory"| D1
    E --> |"Uses PYPI_TOKEN"| E1
    F --> |"pip install jumanji"| F1
```

The package is built using `hatch` and uploaded to PyPI using `twine`. Authentication is handled through a PyPI token stored in GitHub Secrets.

Sources: [jumanji/version.py:15-15](), [.github/workflows/release.yml:1-28]()

## Summary

Jumanji's development and deployment infrastructure focuses on automation and quality assurance. The key components are:

1. Semantic versioning tracked in a dedicated file
2. Comprehensive development dependencies for testing, documentation, and code quality
3. Automated package deployment to PyPI via GitHub Actions
4. Automated documentation deployment to GitHub Pages
5. Structured development workflow with quality checks at multiple stages

This infrastructure ensures consistent releases, up-to-date documentation, and maintains code quality standards.

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs_deploy.yml](.github/workflows/docs_deploy.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [MANIFEST.in](MANIFEST.in)
- [jumanji/environments/routing/cvrp/img/city_map.jpeg](jumanji/environments/routing/cvrp/img/city_map.jpeg)
- [jumanji/environments/routing/cvrp/viewer.py](jumanji/environments/routing/cvrp/viewer.py)
- [jumanji/environments/routing/multi_cvrp/img/city_map.jpeg](jumanji/environments/routing/multi_cvrp/img/city_map.jpeg)
- [jumanji/environments/routing/multi_cvrp/viewer.py](jumanji/environments/routing/multi_cvrp/viewer.py)
- [jumanji/environments/routing/multi_cvrp/viewer_test.py](jumanji/environments/routing/multi_cvrp/viewer_test.py)
- [jumanji/environments/routing/tsp/img/city_map.jpeg](jumanji/environments/routing/tsp/img/city_map.jpeg)
- [jumanji/environments/routing/tsp/viewer.py](jumanji/environments/routing/tsp/viewer.py)
- [jumanji/version.py](jumanji/version.py)
- [requirements/requirements-dev.txt](requirements/requirements-dev.txt)

</details>



This document details how the Jumanji reinforcement learning environment framework is organized at the package level. It explains the directory structure, module organization, and package distribution mechanisms. For information about the core architecture and abstractions, see [Core Architecture](#2).

## High-level Directory Organization

The Jumanji package follows a modular structure that clearly separates environments, wrappers, training components, and utility functions.

```mermaid
graph TD
    A["jumanji/"] --> B["environments/"]
    A --> C["wrappers/"]
    A --> D["training/"]
    A --> E["types.py"]
    A --> F["viewer.py"]
    A --> G["utils.py"]
    A --> H["version.py"]
    A --> I["__init__.py"]
    
    B --> B1["logic/"]
    B --> B2["packing/"]
    B --> B3["routing/"]
    B --> B4["swarms/"]
    
    C --> C1["base.py"]
    C --> C2["dm_env.py"]
    C --> C3["gym.py"]
    C --> C4["multi_to_single.py"]
    C --> C5["vmap.py"]
    
    D --> D1["networks/"]
    D --> D2["agents/"]
    D --> D3["loggers/"]
    D --> D4["evaluators/"]
```

Sources: `jumanji/version.py`, `jumanji/environments/routing/multi_cvrp/viewer.py`, `jumanji/environments/routing/cvrp/viewer.py`, `jumanji/environments/routing/tsp/viewer.py`

### Key Components

| Component | Description |
|-----------|-------------|
| **environments/** | Contains all environment implementations, organized by category |
| **wrappers/** | Contains adapters for other frameworks (Gym, dm_env) and utility wrappers |
| **training/** | Contains components for training agents on Jumanji environments |
| **types.py** | Core type definitions used throughout the package |
| **viewer.py** | Base visualization classes for environment rendering |
| **utils.py** | Utility functions shared across the codebase |
| **version.py** | Contains the package version information |

### Environment Categories

Jumanji environments are organized into four distinct categories:

| Category | Description | Examples |
|----------|-------------|----------|
| **logic/** | Puzzle-solving environments | Game2048, RubiksCube, Sudoku |
| **packing/** | Resource allocation problems | BinPack, FlatPack, Tetris |
| **routing/** | Pathfinding and routing problems | CVRP, Maze, TSP |
| **swarms/** | Multi-agent coordination environments | (Various swarm environments) |

## Environment Module Structure

Each environment in Jumanji follows a standardized module structure that promotes consistency and reusability:

```mermaid
graph TD
    A["environment_name/"] --> B["env.py"]
    A --> C["types.py"]
    A --> D["generator.py"]
    A --> E["reward.py"]
    A --> F["viewer.py"]
    A --> G["img/"]
    A --> H["__init__.py"]
    A --> I["*_test.py files"]
```

Sources: `jumanji/environments/routing/multi_cvrp/viewer_test.py`, `jumanji/environments/routing/cvrp/img/city_map.jpeg`, `jumanji/environments/routing/multi_cvrp/img/city_map.jpeg`

### File Roles in Environment Modules

| File | Purpose |
|------|---------|
| **env.py** | Main environment class implementing the Environment interface |
| **types.py** | State and observation data structures |
| **generator.py** | Functions to generate initial states and problem instances |
| **reward.py** | Reward functions for the environment |
| **viewer.py** | Visualization class for rendering the environment |
| **img/** | Directory containing images for visualization |
| **__init__.py** | Exports public API and registers environment |
| **\*_test.py** | Test files for the corresponding modules |

The environment modules use this consistent structure to make the codebase more navigable and easier to maintain. For example, all viewer classes inherit from `MatplotlibViewer` and implement similar interfaces:

```python
class MultiCVRPViewer(MatplotlibViewer[State]):
    # Constants for visualization
    NODE_COLOUR = "black"
    COLORMAP_NAME = "hsv"
    
    def __init__(self, name, num_vehicles, num_customers, map_max, render_mode="human"):
        # Initialize the viewer
        
    def render(self, state, save_path=None):
        # Render current state
        
    def animate(self, states, interval=200, save_path=None):
        # Create animation from sequence of states
```

## Package and Distribution Mechanism

Jumanji uses modern Python packaging tools for distribution through PyPI.

```mermaid
graph TD
    A["GitHub Release"] --> B["GitHub Actions Workflow"]
    B --> C["Setup Python Environment"]
    C --> D["Install build tools"]
    D --> E["Build package with hatch"]
    E --> F["Upload to PyPI with twine"]
```

Sources: `.github/workflows/release.yml`, `MANIFEST.in`

### Package Artifacts Management

The `MANIFEST.in` file controls which files are included in the distributed package:

```
include LICENSE
include requirements/*
recursive-include * *.npy
recursive-include jumanji *.png
recursive-include jumanji *.jpeg

# remove the test specific files
recursive-exclude * *_test.py
recursive-exclude * conftest.py
```

This ensures that only necessary files are included in the package distribution, excluding test files and other development resources.

### Version Management

The package version is maintained in a single location:

```python
__version__ = "1.1.0"
```

Sources: `jumanji/version.py`

## Development Infrastructure

For development purposes, Jumanji employs several tools to ensure code quality and facilitate contributions.

### Development Dependencies

The development dependencies are specified in `requirements-dev.txt`:

```
coverage
livereload
mkdocs==1.6.1
mkdocs-git-revision-date-plugin==0.3.2
mkdocs-include-markdown-plugin==7.1.1
mkdocs-material==9.5.45
mkdocs-mermaid2-plugin==1.1.0
# ...additional dependencies
pytest==7.0.1
pytest-cov
pytest-mock
pytest-parallel
pytest-xdist
```

Sources: `requirements/requirements-dev.txt`

### Documentation System

Documentation is built using MkDocs and deployed automatically through GitHub Actions:

```mermaid
graph TD
    A["Push to main branch"] --> B["GitHub Actions Workflow"]
    B --> C["Setup Python 3.12.6"]
    C --> D["Install dependencies"]
    D --> E["Install Jumanji with dev extras"]
    E --> F["Build docs with MkDocs"]
    F --> G["Deploy to GitHub Pages"]
```

Sources: `.github/workflows/docs_deploy.yml`

### Testing Framework

Tests are placed alongside the code they test with filenames ending in `_test.py`. For example, `viewer_test.py` contains tests like:

```python
def test_render(multicvrp_env: MultiCVRP) -> None:
    """Test that viewer works and the frame is saved."""
    key = jax.random.PRNGKey(0)
    reset_fn = jax.jit(multicvrp_env.reset)
    # Test functionality...

def test_animation(multicvrp_env: MultiCVRP) -> None:
    """Test the viewer's animation function."""
    # Test animation rendering...
```

Sources: `jumanji/environments/routing/multi_cvrp/viewer_test.py`

## Core Architecture Integration

The package structure is designed to support the core architecture of Jumanji, connecting code organization with functional components:

```mermaid
classDiagram
    class Environment {
        +reset(key: PRNGKey)
        +step(state, action)
        +observation_spec()
        +action_spec()
        +render(state)
    }

    class Wrapper {
        -env: Environment
        +unwrapped()
    }

    class State {
        +Various state fields
    }

    class TimeStep {
        +step_type
        +reward
        +discount
        +observation
    }

    Environment -- State: operates on
    Environment -- TimeStep: returns
    Environment <|-- Wrapper: extends
    
    class EnvironmentRegistry {
        +register(id, env_class, **kwargs)
        +make(id, **kwargs)
    }
    
    EnvironmentRegistry --> Environment: creates
```

Sources: `jumanji/environments/routing/multi_cvrp/viewer.py`, `jumanji/environments/routing/cvrp/viewer.py`, `jumanji/environments/routing/tsp/viewer.py`

The package structure directly supports this architecture by:

1. Organizing environments into logical categories
2. Providing wrappers that maintain the same interface
3. Separating environment logic from visualization concerns
4. Enabling extensions and customizations through a modular approach

## Summary

The Jumanji package is organized in a modular, hierarchical structure that clearly separates concerns:

1. **Environments** are categorized by domain and follow a consistent internal structure
2. **Wrappers** provide adapters to other frameworks and additional functionality
3. **Training utilities** support reinforcement learning experiments
4. **Core modules** define common interfaces and utilities

This structure facilitates navigation, maintenance, and extension of the codebase, making it easier for developers to contribute and users to understand the framework.

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mkdocs.yml](mkdocs.yml)
- [requirements/requirements-train.txt](requirements/requirements-train.txt)

</details>



This document describes the documentation system used by Jumanji, including its structure, generation process, and customization options. The Jumanji project uses MkDocs with the Material theme as its primary documentation framework, enhanced with various plugins to generate comprehensive and user-friendly documentation from source code and Markdown files.

For information about the overall package structure, see [Package Structure](#5.1). For details about testing and quality assurance, refer to [Testing and Quality Assurance](#5.3).

## Documentation Framework Overview

Jumanji uses MkDocs, a fast and simple static site generator designed for building project documentation from Markdown files. The documentation is enhanced with the Material for MkDocs theme, providing a modern, responsive, and customizable documentation site.

```mermaid
flowchart TD
    A["Documentation Sources"] --> |"Build Process"| B["MkDocs"]
    A --> C["Markdown Files (.md)"]
    A --> D["Python Source Files (.py)"]
    A --> E["Jupyter Notebooks (.ipynb)"]
    A --> F["Configuration (mkdocs.yml)"]
    
    B --> |"Generate"| G["Static HTML Site"]
    
    H["MkDocs Plugins"] --> B
    I["Markdown Extensions"] --> B
    J["Material Theme"] --> B
    
    H --> H1["mkdocstrings"]
    H --> H2["mermaid2"]
    H --> H3["autorefs"]
    H --> H4["mknotebooks"]
    H --> H5["git-revision-date"]
```

Sources: [mkdocs.yml:1-179]()

## Site Configuration

The site configuration is defined in the `mkdocs.yml` file at the root of the repository. This file specifies all aspects of the documentation site, including:

- Site metadata (name, description, author)
- Repository information
- Navigation structure
- Theme configuration
- Plugins and extensions

The documentation is built into the `public` directory and is hosted on GitHub Pages at [https://instadeepai.github.io/jumanji/](https://instadeepai.github.io/jumanji/).

Sources: [mkdocs.yml:1-16]()

## Navigation Structure

The documentation is organized into logical sections to make it easy for users to find information. The main sections include:

1. **Home**: Introduction to Jumanji
2. **Environments**: Documentation for all environment categories
   - Logic environments (Game2048, GraphColoring, etc.)
   - Packing environments (BinPack, FlatPack, etc.)
   - Routing environments (Cleaner, Connector, etc.)
   - Swarms environments (SearchAndRescue)
3. **User Guides**: Practical guides for using Jumanji
4. **API Reference**: Detailed API documentation

```mermaid
graph TD
    A["Jumanji Documentation"] --> B["Home"]
    A --> C["Environments"]
    A --> D["User Guides"]
    A --> E["API Reference"]
    
    C --> C1["Logic"]
    C --> C2["Packing"]
    C --> C3["Routing"]
    C --> C4["Swarms"]
    
    D --> D1["Advanced Usage"]
    D --> D2["Registration"]
    D --> D3["Training"]
    D --> D4["Wrapper"]
    
    E --> E1["Environments Base"]
    E --> E2["Environment Types"]
    E --> E3["Wrappers"]
    E --> E4["Types"]
    
    C1 --> C1a["Game2048"]
    C1 --> C1b["GraphColoring"]
    C1 --> C1c["..."]
    
    C2 --> C2a["BinPack"]
    C2 --> C2b["FlatPack"]
    C2 --> C2c["..."]
```

Sources: [mkdocs.yml:16-85]()

## Theme and Appearance

Jumanji's documentation uses the Material for MkDocs theme with several customizations:

- Both light and dark mode support with custom color schemes
- InstaDeep logo as the site logo and favicon
- Navigation features:
  - Sticky navigation tabs
  - Section grouping
  - Integrated table of contents
  - Top navigation bar
- Search features:
  - Result highlighting
  - Search suggestions
  - Search result sharing

Sources: [mkdocs.yml:87-122]()

## Documentation Generation

### Automatic API Documentation

One of the key features of Jumanji's documentation system is the automatic generation of API documentation from Python docstrings using the `mkdocstrings` plugin. This ensures that the API documentation is always in sync with the codebase.

```mermaid
sequenceDiagram
    participant "Source Code" as SC
    participant "mkdocstrings Plugin" as MDP
    participant "MkDocs" as MK
    participant "Generated Docs" as GD
    
    SC->>MDP: Extract docstrings
    MDP->>MDP: Process docstrings
    Note over MDP: Parse Google-style docstrings
    MDP->>MK: Provide processed content
    MK->>GD: Generate HTML pages
```

The `mkdocstrings` plugin is configured with the following options:

- Uses Google docstring style
- Merges `__init__` docstrings into class documentation
- Hides source code in the documentation
- Includes signatures with annotations
- Shows members in source order

Sources: [mkdocs.yml:156-176]()

### Markdown Extensions

The documentation system uses several Markdown extensions to enhance the content:

- **Code highlighting**: Syntax highlighting with line numbers using `pymdownx.highlight`
- **Admonitions**: Add notes, warnings, and other callouts using `admonition` and `pymdownx.details`
- **Diagrams**: Create diagrams with Mermaid using `pymdownx.superfences` and `mermaid2`
- **Tables of Contents**: Automatically generate TOCs with `toc`
- **Definition Lists**: Support for definition lists with `def_list`
- **Path Conversion**: Handle relative paths correctly with `pymdownx.pathconverter`

Sources: [mkdocs.yml:123-147]()

## MkDocs Plugins

Jumanji's documentation system uses several MkDocs plugins to extend its functionality:

| Plugin | Purpose |
|--------|---------|
| `search` | Enables site search functionality |
| `autorefs` | Automatic reference resolution between pages |
| `git-revision-date` | Shows last modification date from Git history |
| `include-markdown` | Allows including content from other Markdown files |
| `mknotebooks` | Renders Jupyter notebooks as documentation pages |
| `mermaid2` | Enables Mermaid diagrams for visualizations |
| `mkdocstrings` | Generates API documentation from docstrings |

Sources: [mkdocs.yml:148-176]()

## Documentation Workflow

The documentation generation process follows these steps:

```mermaid
flowchart LR
    A["Edit Source Code/Docs"] --> B["Local Build (mkdocs serve)"]
    B --> C["Review Changes"]
    C --> D["Commit and Push"]
    D --> E["CI/CD Pipeline"]
    E --> F["Deploy to GitHub Pages"]
    
    G["Add/Edit Docstrings"] --> A
    H["Create Markdown Files"] --> A
    I["Update mkdocs.yml"] --> A
    
    subgraph "Local Development"
        A
        B
        C
    end
    
    subgraph "Deployment"
        D
        E
        F
    end
```

During local development, developers can run `mkdocs serve` to preview the documentation changes in real-time before committing. The CI/CD pipeline automatically builds and deploys the documentation to GitHub Pages when changes are pushed to the main branch.

Sources: [mkdocs.yml:11-15]()

## Environment Documentation Pattern

Each environment in Jumanji follows a consistent documentation pattern, with both a user-friendly documentation page (under "Environments") and a detailed API reference page (under "API Reference"). This dual approach allows both high-level understanding and detailed API information.

```mermaid
graph TD
    A["Environment (e.g., Snake)"] --> B["User Documentation"]
    A --> C["API Reference"]
    
    B --> B1["Overview"]
    B --> B2["State Space"]
    B --> B3["Action Space"]
    B --> B4["Reward Function"]
    B --> B5["Visualizations"]
    
    C --> C1["Class Reference"]
    C --> C2["Method Documentation"]
    C --> C3["Types and Constants"]
    C --> C4["Initialization Parameters"]
```

Sources: [mkdocs.yml:19-83]()

## Custom Styling

The documentation site includes custom CSS for additional styling beyond what the Material theme provides. These styles are defined in `_static/custom.css` and are included in the documentation build.

Sources: [mkdocs.yml:178-179]()

## Integration with Training System

The documentation system is designed to work alongside Jumanji's training system. Training dependencies are managed separately in `requirements-train.txt`, but the documentation includes comprehensive guides on how to use the training functionality.

Sources: [requirements/requirements-train.txt:1-9]()

## Conclusion

Jumanji's documentation system provides a comprehensive and maintainable way to document the library's functionality. By leveraging MkDocs, the Material theme, and various plugins, it creates both user-friendly guides and detailed API references automatically generated from source code. This approach ensures that documentation stays in sync with the codebase while providing a great user experience for developers working with Jumanji.

---

# Page: Testing and Quality Assurance

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [docs/img/cov-badge.svg](docs/img/cov-badge.svg)
- [docs/img/cov-style.svg](docs/img/cov-style.svg)
- [docs/img/license-badge.svg](docs/img/license-badge.svg)
- [docs/img/mypy-badge.svg](docs/img/mypy-badge.svg)
- [docs/img/pypi-badge.svg](docs/img/pypi-badge.svg)
- [docs/img/python-badge.svg](docs/img/python-badge.svg)

</details>



This document outlines the testing frameworks, code quality tools, and quality assurance processes used in the Jumanji codebase. These systems ensure that Jumanji maintains high standards of code quality, type safety, and test coverage. For information about the documentation system, see [Documentation System](#5.2). For details about package structure, see [Package Structure](#5.1).

## Overview of Quality Assurance in Jumanji

Jumanji implements a comprehensive testing and quality assurance system that encompasses unit testing, integration testing, static type checking, code style enforcement, and automated verification through continuous integration. The project maintains high standards with 98% test coverage and strict type checking.

```mermaid
flowchart TD
    A["Testing & QA System"]
    B["Automated Testing"]
    C["Static Analysis"]
    D["Code Style & Formatting"]
    E["CI/CD Integration"]
    F["Bug Management"]
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    
    B --> B1["Unit Tests"]
    B --> B2["Integration Tests"]
    B --> B3["Coverage Tracking (98%)"]
    
    C --> C1["Type Checking (mypy)"]
    C --> C2["Linting"]
    
    D --> D1["Black Formatter"]
    D --> D2["Import Sorting"]
    
    E --> E1["GitHub Actions"]
    E --> E2["Quality Gates"]
    
    F --> F1["Issue Templates"]
    F --> F2["Automated Triage"]
```

Sources: docs/img/mypy-badge.svg, docs/img/cov-badge.svg, docs/img/cov-style.svg

## Testing Framework

Jumanji employs a thorough testing approach to ensure code correctness, prevent regressions, and maintain high code quality.

### Testing Structure and Organization

Tests in Jumanji are organized to match the package structure, making it easy to locate tests for specific components. Each test file corresponds to a module in the main codebase, with test functions that verify the behavior of individual functions and classes.

```mermaid
classDiagram
    class TestStructure {
        Unit Tests
        Integration Tests
        Parameterized Tests
    }
    
    class TestModules {
        test_environments.py
        test_wrappers.py
        test_training.py
        test_utils.py
    }
    
    class TestUtils {
        assert_tree_equal()
        check_env_specs()
        create_mock_env()
    }
    
    class TestingFrameworks {
        pytest
        numpy.testing
        jax.numpy.testing
    }
    
    TestStructure --> TestModules : "organized as"
    TestModules --> TestUtils : "utilizes"
    TestModules --> TestingFrameworks : "based on"
```

Sources: docs/img/cov-badge.svg

### Test Coverage

Jumanji maintains an impressive 98% test coverage across the codebase, as indicated by the coverage badge. This high coverage ensures that most code paths are exercised by tests, reducing the likelihood of undetected bugs.

Test coverage is tracked using a coverage measurement tool that integrates with the test suite to collect execution data during test runs.

### Test Types

The testing suite includes several types of tests:

| Test Type | Purpose | Examples |
|-----------|---------|----------|
| Unit Tests | Test individual functions and classes | Environment state transitions, wrapper behavior |
| Integration Tests | Test interaction between components | Environment with wrappers, training with environments |
| Parameterized Tests | Test with multiple input variations | Different environment configurations, various state shapes |
| Property-based Tests | Verify properties hold for random inputs | State/action space validation |

## Static Analysis and Type Checking

Jumanji uses static analysis tools to catch errors before they appear at runtime.

### Type Checking with mypy

As indicated by the mypy badge, Jumanji enforces static type checking using mypy. This helps catch type-related errors early in the development process and improves code readability.

```mermaid
flowchart TD
    A["Static Type System"]
    B["Type Annotations"]
    C["mypy Checker"]
    D["Type Issues Detection"]
    E["CI Integration"]
    
    A --> B
    B --> C
    C --> D
    C --> E
    
    B --> B1["Function Signatures"]
    B --> B2["Class Attributes"]
    B --> B3["Return Types"]
    B --> B4["Protocol Definitions"]
    
    D --> D1["Type Mismatch"]
    D --> D2["Undefined Attributes"]
    D --> D3["Optional Values Handling"]
```

Sources: docs/img/mypy-badge.svg

### Linting and Code Analysis

Jumanji integrates linting tools to enforce code quality standards beyond what the compiler or interpreter would catch. These tools check for potential bugs, anti-patterns, and adherence to conventions.

## Code Style and Formatting

Consistent code style is maintained through automated formatting tools.

### Black Code Formatter

Jumanji uses the Black code formatter as shown by the code style badge. Black automatically formats code according to a consistent style, eliminating debates about formatting and ensuring a uniform codebase.

```mermaid
flowchart LR
    A["Developer Writes Code"] --> B["pre-commit Hook"]
    B --> C["Black Formatter"]
    C --> D["Import Sorter"]
    D --> E["Linter"]
    E --> F["Code Ready for Commit"]
    
    C --> C1["Format Python Files"]
    D --> D1["Sort Imports"]
    E --> E1["Check Style Issues"]
```

Sources: docs/img/cov-style.svg

### Style Guidelines

Beyond automated formatting, Jumanji follows best practices for code organization and documentation:

1. Descriptive function and variable names
2. Comprehensive docstrings in Google style format
3. Consistent module structure
4. Clear separation of concerns

## Continuous Integration and Deployment

Jumanji implements continuous integration to automate testing and quality assurance on each code change.

### GitHub Actions Workflow

The CI pipeline uses GitHub Actions to run tests, check code quality, and verify that all quality standards are met before code can be merged.

```mermaid
flowchart TD
    A["Pull Request Created"] --> B["GitHub Actions Triggered"]
    B --> C["Run Test Suite"]
    B --> D["Check Code Coverage"]
    B --> E["Run Static Analysis"]
    B --> F["Check Formatting"]
    
    C --> G["All Checks Pass?"]
    D --> G
    E --> G
    F --> G
    
    G -- "Yes" --> H["Ready for Review"]
    G -- "No" --> I["Fix Issues"]
    I --> A
    
    C --> C1["Unit Tests"]
    C --> C2["Integration Tests"]
    
    E --> E1["mypy Type Checking"]
    E --> E2["Linting"]
```

### Quality Gates

Before code can be merged into the main branch, it must pass through several quality gates:

| Quality Gate | Tool | Criteria |
|--------------|------|----------|
| Test Passing | pytest | All tests must pass |
| Code Coverage | Coverage tool | Coverage must not decrease from 98% |
| Type Checking | mypy | No type errors allowed |
| Code Style | Black | Code must be correctly formatted |

## Bug Tracking and Issue Management

Jumanji uses GitHub Issues for bug tracking and issue management, with structured templates to ensure comprehensive bug reports.

### Bug Report Template

The repository includes a detailed bug report template that guides users to provide essential information for troubleshooting:

1. Bug description
2. Steps to reproduce
3. Expected vs. actual behavior
4. Jumanji version information
5. System environment details
6. Suggestions for fixes (optional)

```mermaid
sequenceDiagram
    participant User
    participant Issue as "GitHub Issue"
    participant Developer
    participant CI as "CI System"
    participant Repo as "Repository"
    
    User->>Issue: Create bug report
    Note over Issue: Use bug template
    Issue->>Developer: Notification
    Developer->>Issue: Triage and assign
    Developer->>Repo: Create fix branch
    Developer->>Repo: Commit changes
    Repo->>CI: Trigger tests
    CI->>Repo: Report results
    Developer->>Repo: Create pull request
    Repo->>Issue: Link PR to issue
    Developer->>Issue: Request review
    Issue->>User: Fix notification
```

Sources: .github/ISSUE_TEMPLATE/bug-report.yml

### Issue Prioritization

Bug reports and feature requests are prioritized based on:

1. Severity of the issue
2. Number of users affected
3. Alignment with project roadmap
4. Complexity of implementation

## Best Practices for Contributors

When contributing to Jumanji, developers should follow these quality-related practices:

1. Write tests for all new features and bug fixes
2. Ensure type annotations are added to functions and classes
3. Run the test suite locally before submitting changes
4. Format code with Black before committing
5. Address all mypy type checking issues
6. Follow the existing code organization patterns

By adhering to these testing and quality assurance practices, Jumanji maintains a robust, reliable, and maintainable codebase that can be confidently extended and improved.

---

# Page: Examples and Usage

# Examples and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/load_checkpoints.ipynb](examples/load_checkpoints.ipynb)
- [jumanji/training/configs/env/cleaner.yaml](jumanji/training/configs/env/cleaner.yaml)
- [jumanji/training/configs/env/game_2048.yaml](jumanji/training/configs/env/game_2048.yaml)
- [jumanji/training/configs/env/job_shop.yaml](jumanji/training/configs/env/job_shop.yaml)
- [jumanji/training/configs/env/maze.yaml](jumanji/training/configs/env/maze.yaml)
- [jumanji/training/configs/env/rubiks_cube.yaml](jumanji/training/configs/env/rubiks_cube.yaml)
- [jumanji/training/configs/env/snake.yaml](jumanji/training/configs/env/snake.yaml)
- [jumanji/training/configs/env/sudoku.yaml](jumanji/training/configs/env/sudoku.yaml)
- [jumanji/training/configs/env/tetris.yaml](jumanji/training/configs/env/tetris.yaml)

</details>



This page provides a comprehensive guide to using the Jumanji library, from basic environment interactions to advanced training and evaluation workflows. It demonstrates how to leverage Jumanji's JAX-based implementation for efficient reinforcement learning research and applications. For technical details about the core architecture, refer to [Core Architecture](#2).

## Basic Usage

Getting started with Jumanji is straightforward. The library follows a familiar API inspired by both OpenAI Gym and DeepMind Environment interfaces.

```mermaid
flowchart TD
    A["User Code"] -->|"import jumanji"| B["jumanji Package"]
    A -->|"jumanji.make('Snake-v1')"| C["Environment Registry"]
    C -->|"Returns"| D["Environment Instance"]
    A -->|"jax.random.PRNGKey(0)"| E["PRNG Key"]
    A -->|"env.reset(key)"| F["Environment Reset"]
    F -->|"Returns"| G["state, timestep Tuple"]
    A -->|"env.render(state)"| H["Visualization"]
    A -->|"env.action_spec.generate_value()"| I["Action Generation"]
    A -->|"env.step(state, action)"| J["Environment Step"]
    J -->|"Returns"| K["Next state, timestep"]
```

Sources: [README.md:162-186]()

Here's a basic example of how to interact with a Jumanji environment:

1. Import necessary packages and create an environment:
   ```python
   import jax
   import jumanji
   
   # Instantiate a Jumanji environment
   env = jumanji.make('Snake-v1')
   ```

2. Reset the environment to get the initial state:
   ```python
   key = jax.random.PRNGKey(0)
   state, timestep = jax.jit(env.reset)(key)
   ```

3. Visualize the environment state:
   ```python
   env.render(state)
   ```

4. Take actions in the environment:
   ```python
   action = env.action_spec.generate_value()  # Dummy action
   state, timestep = jax.jit(env.step)(state, action)
   ```

Note that Jumanji environments use two key components:
- `state`: The internal state of the environment (not directly observed by the agent)
- `timestep`: A structure containing observation, reward, discount, and other information accessible to the agent

Sources: [README.md:162-186]()

## Advanced Usage with JAX

Jumanji leverages JAX's powerful features for efficient environment execution, including just-in-time (JIT) compilation, vectorization, and parallelization.

```mermaid
flowchart LR
    A["Environment API"] --> B["JAX Integration"]
    B --> C1["jax.jit: Compilation"]
    B --> C2["jax.vmap: Vectorization"]
    B --> C3["jax.pmap: Parallelization"]
    
    C1 --> D["Faster Execution"]
    C2 --> E["Batched Environments"]
    C3 --> F["Multi-device Execution"]
    
    subgraph "user_code"
    G["vmap(jitted_reset)"]
    H["vmap(jitted_step)"]
    end
    
    C1 -.-> G
    C2 -.-> G
    C1 -.-> H
    C2 -.-> H
```

JIT-compilation can significantly speed up environment execution:

```python
# JIT-compile environment functions
reset_fn = jax.jit(env.reset)
step_fn = jax.jit(env.step)

# Use compiled functions
state, timestep = reset_fn(key)
state, timestep = step_fn(state, action)
```

Vectorization allows running multiple environments in parallel:

```python
# Create a batch of random keys
batch_size = 32
keys = jax.random.split(key, batch_size)

# Vectorize reset and step functions
batch_reset = jax.vmap(jax.jit(env.reset))
batch_step = jax.vmap(jax.jit(env.step))

# Reset multiple environments at once
states, timesteps = batch_reset(keys)

# Take steps in all environments simultaneously
batch_actions = jax.vmap(env.action_spec.generate_value)(jax.random.split(key, batch_size))
states, timesteps = batch_step(states, batch_actions)
```

Sources: [README.md:192-199]()

## Training System

Jumanji provides a training system to demonstrate how to implement reinforcement learning algorithms for the environments. The primary example agents are:

1. Random agent - for baseline performance
2. A2C (Advantage Actor-Critic) agent - a simple but effective policy gradient method

```mermaid
flowchart TD
    A["Training Entry Point"] -->|"hydra.compose()"| B["Configuration Loading"]
    B -->|"setup_env(cfg)"| C["Environment Setup"]
    B -->|"setup_agent(cfg, env)"| D["Agent Setup"]
    B -->|"setup_logger(cfg)"| E["Logger Setup"]
    
    C --> F["Training Loop"]
    D --> F
    E --> F
    
    F -->|"Agent-Environment<br>Interaction"| G["Policy Updates"]
    F -->|"evaluation.py"| H["Periodic Evaluation"]
    F -->|"checkpointing"| I["Model Saving"]
    
    subgraph "jumanji/training/"
    J["setup_train.py"]
    K["train.py"]
    L["agents/"]
    M["networks/"]
    end
    
    B -.-> J
    F -.-> K
    D -.-> L
    D -.-> M
```

Sources: [README.md:210-228](), [examples/load_checkpoints.ipynb:97-110]()

### Configuring Training

Training runs are configured using YAML files in the `jumanji/training/configs/` directory:

1. Base configuration: `config.yaml`
2. Environment-specific configurations: `env/{environment_name}.yaml`

Example configuration for the Snake environment:

```yaml
name: snake
registered_version: Snake-v1

network:
    num_channels: 32
    policy_layers: [64, 64]
    value_layers: [128, 128]

training:
    num_epochs: 200
    num_learner_steps_per_epoch: 500
    n_steps: 20
    total_batch_size: 128

evaluation:
    eval_total_batch_size: 1024
    greedy_eval_total_batch_size: 1024

a2c:
    normalize_advantage: False
    discount_factor: 0.997
    bootstrapping_factor: 0.95
    l_pg: 1.0
    l_td: 1.0
    l_en: 0.01
    learning_rate: 3e-4
```

Sources: [jumanji/training/configs/env/snake.yaml:1-27]()

### Running Training

To run training with the provided configurations:

```python
from hydra import compose, initialize
from jumanji.training.setup_train import setup_env, setup_agent, setup_logger, setup_evaluator
from jumanji.training.train import train

# Load configuration
with initialize(version_base=None, config_path="configs"):
    cfg = compose(config_name="config.yaml", overrides=["env=snake", "agent=a2c"])

# Set up components
env = setup_env(cfg)
agent = setup_agent(cfg, env)
logger = setup_logger(cfg)
evaluator = setup_evaluator(cfg, env, agent)

# Run training
train(cfg, env, agent, logger, evaluator)
```

Sources: [examples/load_checkpoints.ipynb:186-199]()

## Using Pre-trained Models

Jumanji provides pre-trained models on the Hugging Face Hub. These models can be downloaded and used for evaluation or as a starting point for further training.

```mermaid
sequenceDiagram
    participant User as User Code
    participant HF as Hugging Face Hub
    participant Env as Jumanji Environment
    participant Agent as Policy Function
    
    User->>HF: hf_hub_download(REPO_ID, FILENAME)
    HF->>User: Return model checkpoint file
    User->>User: pickle.load(checkpoint)
    User->>User: Extract params from training_state
    User->>Env: setup_env(cfg)
    User->>Agent: setup_agent(cfg, env)
    User->>Agent: agent.make_policy(params)
    
    loop Evaluation
        User->>Env: env.reset(key)
        Env->>User: state, timestep
        loop Episode
            User->>Agent: policy(observation, key)
            Agent->>User: action
            User->>Env: env.step(state, action)
            Env->>User: next_state, next_timestep
        end
    end
```

Sources: [examples/load_checkpoints.ipynb:221-286]()

### Loading Checkpoints

The following example demonstrates how to load a pre-trained model from the Hugging Face Hub:

```python
import pickle
import jax
from huggingface_hub import hf_hub_download
from hydra import compose, initialize

from jumanji.training.setup_train import setup_env, setup_agent
from jumanji.training.utils import first_from_device

# Choose environment and agent
env_name = "snake"
agent_type = "a2c"

# Load configuration
with initialize(version_base=None, config_path="configs"):
    cfg = compose(config_name="config.yaml", overrides=[f"env={env_name}", f"agent={agent_type}"])

# Download checkpoint from Hugging Face
REPO_ID = f"InstaDeepAI/jumanji-benchmark-a2c-{cfg.env.registered_version}"
FILENAME = f"{cfg.env.registered_version}_training_state"
model_checkpoint = hf_hub_download(repo_id=REPO_ID, filename=FILENAME)

# Load the checkpoint
with open(model_checkpoint, "rb") as f:
    training_state = pickle.load(f)

# Extract parameters and create policy
params = first_from_device(training_state.params_state.params)
env = setup_env(cfg).unwrapped
agent = setup_agent(cfg, env)
policy = jax.jit(agent.make_policy(params.actor, stochastic=False))
```

Sources: [examples/load_checkpoints.ipynb:221-248]()

### Running Evaluation

After loading a checkpoint, you can evaluate the model by running episodes with the trained policy:

```python
# Set up environment functions
reset_fn = jax.jit(env.reset)
step_fn = jax.jit(env.step)

# Initialize
key = jax.random.PRNGKey(0)
key, reset_key = jax.random.split(key)
state, timestep = reset_fn(reset_key)

# Run an episode
states = [state]  # Store states for visualization
while not timestep.last():
    key, action_key = jax.random.split(key)
    # Prepare observation for the policy (add batch dimension)
    observation = jax.tree_util.tree_map(lambda x: x[None], timestep.observation)
    # Get action from policy
    action, _ = policy(observation, action_key)
    # Take a step in the environment
    state, timestep = step_fn(state, action.squeeze(axis=0))
    states.append(state)
```

Sources: [examples/load_checkpoints.ipynb:261-285]()

## Available Environments and Configurations

Jumanji provides a diverse range of environments across different categories:

| Category | Environments |
|----------|--------------|
| Logic    | Game2048, GraphColoring, Minesweeper, RubiksCube, SlidingTilePuzzle, Sudoku |
| Packing  | BinPack, FlatPack, JobShop, Knapsack, Tetris |
| Routing  | Cleaner, Connector, CVRP, MultiCVRP, Maze, RobotWarehouse, Snake, TSP, MMST, PacMan, Sokoban, LevelBasedForaging |
| Swarms   | SearchAndRescue |

Each environment has specialized network architectures and training configurations available in the `jumanji/training/configs/env/` directory:

```python
# Example configurations for different environments
configurations = {
    "Game2048": {
        "network": {"num_channels": 32, "policy_layers": [128, 128], "value_layers": [256, 256]},
        "training": {"num_epochs": 100, "n_steps": 50}
    },
    "RubiksCube": {
        "network": {"cube_embed_dim": 4, "dense_layer_dims": [256, 256]},
        "training": {"num_epochs": 1000, "n_steps": 10}
    },
    "Snake": {
        "network": {"num_channels": 32, "policy_layers": [64, 64]},
        "training": {"num_epochs": 200, "n_steps": 20}
    },
    "Tetris": {
        "network": {"conv_num_channels": 64, "tetromino_layers": [16, 16]},
        "training": {"num_epochs": 500, "n_steps": 30}
    }
}
```

Sources: [jumanji/training/configs/env/game_2048.yaml:1-27](), [jumanji/training/configs/env/rubiks_cube.yaml:1-27](), [jumanji/training/configs/env/snake.yaml:1-27](), [jumanji/training/configs/env/tetris.yaml:1-27](), [README.md:97-127]()

## Summary

Jumanji provides a flexible, efficient framework for reinforcement learning research with JAX-based environments. This page has covered:

1. Basic usage for interacting with Jumanji environments
2. Advanced usage leveraging JAX's capabilities
3. Training system for implementing RL algorithms
4. Using pre-trained models from Hugging Face
5. Available environments and configurations

The combination of JAX's performance optimizations with Jumanji's well-designed environment API makes it an excellent tool for both research and application development in reinforcement learning.

For more detailed information about specific environments, refer to [Environments](#3) and its subpages.

---

# Page: Basic Usage Guide

# Basic Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jumanji/__init__.py](jumanji/__init__.py)
- [jumanji/environments/__init__.py](jumanji/environments/__init__.py)
- [jumanji/environments/routing/lbf/viewer.py](jumanji/environments/routing/lbf/viewer.py)
- [jumanji/training/configs/config.yaml](jumanji/training/configs/config.yaml)
- [jumanji/training/networks/__init__.py](jumanji/training/networks/__init__.py)
- [jumanji/training/setup_train.py](jumanji/training/setup_train.py)
- [pyproject.toml](pyproject.toml)

</details>



This guide provides step-by-step instructions for getting started with Jumanji environments. It covers environment creation, basic interaction patterns, rendering, and how to leverage JAX features in Jumanji. For information about training custom reinforcement learning agents, see [Training Custom Agents](#6.2), and for using pre-trained models, refer to [Using Pre-trained Models](#6.3).

## Environment Creation

The first step in using Jumanji is to create an environment. Jumanji provides a registry system similar to OpenAI Gym for environment creation.

```python
import jax
import jumanji

# Create an environment using the registry
env = jumanji.make('Snake-v1')
```

The `jumanji.make()` function takes the name of a registered environment as an argument. The environment name consists of the environment name and a version suffix (e.g., `Snake-v1`). The version ensures reproducibility across different Jumanji releases.

Sources: [jumanji/__init__.py:23-24](), [README.md:168-169]()

### Available Environments

Jumanji provides a diverse range of environments across different categories:

| Category | Environments |
|----------|-------------|
| Logic | Game2048, GraphColoring, Minesweeper, RubiksCube, SlidingTilePuzzle, Sudoku |
| Packing | BinPack, FlatPack, JobShop, Knapsack, Tetris |
| Routing | Cleaner, Connector, CVRP, Maze, MMST, MultiCVRP, PacMan, RobotWarehouse, Snake, Sokoban, TSP |
| Swarms | SearchAndRescue, LevelBasedForaging |

Each environment has specific configurations registered with version numbers (e.g., `Snake-v1`, `BinPack-v2`, etc.).

Sources: [jumanji/__init__.py:30-151](), [README.md:97-127]()

## Basic Environment Interaction

Once you've created an environment, you can interact with it using the standard reset-step loop. This pattern should be familiar to users of other RL libraries.

```mermaid
flowchart LR
    A["Environment Creation
    env = jumanji.make(...)"] --> B["Reset Environment
    state, timestep = env.reset(key)"]
    B --> C["Select Action
    action = ..."]
    C --> D["Step Environment
    state, timestep = env.step(state, action)"]
    D --> E["Is Terminal?"]
    E -- "No" --> C
    E -- "Yes" --> B
```
Sources: [README.md:172-181]()

### Resetting the Environment

To start an interaction with the environment, you first need to reset it:

```python
# Generate a random key for resetting the environment
key = jax.random.PRNGKey(0)
# Reset the environment (with JIT compilation for performance)
state, timestep = jax.jit(env.reset)(key)
```

The `reset` method returns two key elements:
- `state`: The internal state of the environment
- `timestep`: A structure containing information about the current time step

Sources: [README.md:172-174]()

### Understanding State and TimeStep

The `state` and `timestep` variables are fundamental to Jumanji's API:

- **State**: Contains all internal information required for the environment simulation. This is not to be confused with the observation provided to the agent.
- **TimeStep**: A dataclass containing:
  - `step_type`: Indicates if the step is a FIRST, MID, or LAST step in an episode
  - `reward`: The reward signal
  - `discount`: The discount factor
  - `observation`: The actual observation provided to the agent
  - `extras`: Additional information that is neither part of the agent's observation nor the environment's internal state

```mermaid
classDiagram
    class Environment {
        +reset(key)
        +step(state, action)
        +observation_spec()
        +action_spec()
        +render(state)
    }
    
    class State {
        +Environment-specific internal state
    }
    
    class TimeStep {
        +step_type
        +reward
        +discount
        +observation
        +extras
    }
    
    Environment --> State: returns
    Environment --> TimeStep: returns
```

Sources: [README.md:183-190]()

### Taking Steps in the Environment

After resetting the environment, you can interact with it by taking steps:

```python
# Get an action (this is a dummy example, in practice you would use a policy)
action = env.action_spec.generate_value()

# Take a step in the environment (with JIT compilation for performance)
state, timestep = jax.jit(env.step)(state, action)
```

The `step` method takes the current state and an action, then returns the new state and timestep. The action must adhere to the specifications defined by the environment's `action_spec`.

Sources: [README.md:179-180]()

### Understanding Specifications

Each environment provides specifications for its observations and actions:

```python
# Get the observation specification
obs_spec = env.observation_spec()

# Get the action specification
action_spec = env.action_spec()

# Generate a random action according to the spec
random_action = action_spec.generate_value()
```

The specifications provide information about the shape, type, and valid ranges of observations and actions, which is useful for creating neural network architectures that are compatible with the environment.

Sources: [README.md:179]()

## Rendering and Visualization

Jumanji environments provide rendering capabilities to visualize the current state:

```python
# Render the environment state
env.render(state)
```

Most environments use Matplotlib for rendering. To visualize the environments in a notebook environment, you'll need a GUI backend like Tk.

Sources: [README.md:176](), [README.md:148-152]()

### Animation

Many Jumanji environments also provide animation capabilities to create GIFs or videos of entire episodes. An example of using the animation feature is shown in the LevelBasedForaging environment:

```python
# Collect states during an episode
states = []
state, timestep = env.reset(key)
states.append(state)

for _ in range(num_steps):
    action = policy(timestep.observation)
    state, timestep = env.step(state, action)
    states.append(state)

# Create an animation
viewer = env.viewer
animation = viewer.animate(states, interval=200, save_path="episode.gif")
```

Sources: [jumanji/environments/routing/lbf/viewer.py:78-119]()

## Leveraging JAX Features

One of the key advantages of Jumanji is its integration with JAX, enabling features like automatic vectorization/parallelization and JIT compilation.

### JIT Compilation

JIT (Just-In-Time) compilation can significantly improve performance by compiling functions ahead of time:

```python
# JIT-compile the reset and step functions
reset_fn = jax.jit(env.reset)
step_fn = jax.jit(env.step)

# Use the compiled functions
state, timestep = reset_fn(key)
state, timestep = step_fn(state, action)
```

### Vectorization

JAX's `vmap` can be used to vectorize environment operations for parallel simulation:

```python
# Create a batch of random keys
keys = jax.random.split(key, batch_size)

# Vectorize the reset function
vectorized_reset = jax.vmap(env.reset)

# Reset multiple environments in parallel
states, timesteps = vectorized_reset(keys)
```

Jumanji also provides built-in wrappers for vectorization, such as `VmapWrapper` and `VmapAutoResetWrapper`.

Sources: [README.md:195-198](), [jumanji/training/setup_train.py:102]()

## Using Environment Wrappers

Jumanji provides various wrappers to enhance environment functionality or adapt environments to different interfaces.

```mermaid
flowchart TD
    A["Base Environment"] --> B["MultiToSingleWrapper"]
    A --> C["VmapWrapper"]
    A --> D["AutoResetWrapper"]
    A --> E["Framework Adapters"]
    
    B --> F["Combines multiple agents into a single agent interface"]
    C --> G["Vectorizes the environment for parallel execution"]
    D --> H["Automatically resets the environment when terminal"]
    E --> I["JumanjiToDMEnvWrapper"]
    E --> J["JumanjiToGymWrapper"]
```

Sources: [jumanji/training/setup_train.py:96](), [README.md:87-91]()

### Framework Adapters

Jumanji environments can be adapted to popular RL frameworks:

```python
# DM-Env wrapper
from jumanji.wrappers import JumanjiToDMEnvWrapper
dm_env = JumanjiToDMEnvWrapper(env)

# Gym wrapper
from jumanji.wrappers import JumanjiToGymWrapper
gym_env = JumanjiToGymWrapper(env)
```

These wrappers enable Jumanji environments to be used with libraries like Acme, Stable Baselines3, RLlib, etc.

### Multi-to-Single Agent Wrapper

Some Jumanji environments are multi-agent by default. To convert them to a single-agent interface:

```python
from jumanji.wrappers import MultiToSingleWrapper
env = jumanji.make('Connector-v2')  # Multi-agent environment
single_agent_env = MultiToSingleWrapper(env)
```

This wrapper is useful when you want to use standard single-agent RL algorithms on multi-agent environments.

Sources: [jumanji/training/setup_train.py:94-97]()

### Vectorization Wrappers

For efficient parallel execution, Jumanji provides vectorization wrappers:

```python
from jumanji.wrappers import VmapAutoResetWrapper
env = jumanji.make('Snake-v1')
vectorized_env = VmapAutoResetWrapper(env)
```

The `VmapAutoResetWrapper` not only vectorizes the environment but also automatically resets environments that have reached a terminal state, allowing for efficient batch training.

Sources: [jumanji/training/setup_train.py:102]()

## Training Setup Example

To illustrate a complete setup for training, here's a simplified example based on Jumanji's training infrastructure:

```python
import jax
import jumanji
from jumanji.wrappers import VmapAutoResetWrapper

# Create and wrap the environment
env = jumanji.make('Snake-v1')
env = VmapAutoResetWrapper(env)

# Initialize keys
key = jax.random.PRNGKey(0)
keys = jax.random.split(key, batch_size)

# Reset environments in batch
states, timesteps = jax.vmap(env.reset)(keys)

# Training loop
for _ in range(num_steps):
    # Get actions from your policy
    actions = policy(timesteps.observation)
    
    # Step the environment
    states, timesteps = jax.vmap(env.step)(states, actions)
    
    # Update your policy (e.g., using A2C, PPO, etc.)
    update_policy(timesteps)
```

For more detailed training examples, refer to the training guide at [Training Custom Agents](#6.2).

Sources: [jumanji/training/setup_train.py:69-498]()

## Environment Registry

Jumanji maintains a registry of standard environments with specific configurations. The registered environments can be listed as follows:

```python
import jumanji
registered_envs = jumanji.registered_environments()
print(registered_envs)
```

Each registered environment has a unique ID with a version suffix (e.g., `Snake-v1`). When improvements or changes are made to environments that might impact learning results, the version number is incremented.

Sources: [README.md:200-208](), [jumanji/__init__.py:23-24]()

## Conclusion

This guide covered the basics of using Jumanji environments for reinforcement learning. You've learned how to create environments, interact with them using the reset-step loop, render and visualize states, leverage JAX features for performance, and use wrappers to extend functionality.

Jumanji's JAX-based design enables efficient experimentation with reinforcement learning algorithms on a diverse range of environments, from classic games to complex industrial optimization problems.

---

# Page: Training Custom Agents

# Training Custom Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jumanji/__init__.py](jumanji/__init__.py)
- [jumanji/environments/__init__.py](jumanji/environments/__init__.py)
- [jumanji/environments/routing/lbf/viewer.py](jumanji/environments/routing/lbf/viewer.py)
- [jumanji/training/configs/config.yaml](jumanji/training/configs/config.yaml)
- [jumanji/training/evaluator.py](jumanji/training/evaluator.py)
- [jumanji/training/loggers.py](jumanji/training/loggers.py)
- [jumanji/training/networks/__init__.py](jumanji/training/networks/__init__.py)
- [jumanji/training/networks/connector/actor_critic.py](jumanji/training/networks/connector/actor_critic.py)
- [jumanji/training/setup_train.py](jumanji/training/setup_train.py)
- [jumanji/training/train.py](jumanji/training/train.py)
- [jumanji/training/utils.py](jumanji/training/utils.py)
- [pyproject.toml](pyproject.toml)

</details>



This page provides a comprehensive guide to training reinforcement learning agents with Jumanji. It covers the process of configuring environments, setting up agents, designing neural network architectures, and executing the training process. For information about using pre-trained models, see [Using Pre-trained Models](#6.3).

## Overview of Training in Jumanji

Jumanji provides a complete training pipeline that leverages JAX for accelerated, scalable reinforcement learning. The training system supports different agent types and network architectures specifically designed for each environment category.

```mermaid
flowchart TD
    A["Training Configuration"] --> B["Environment Setup"]
    A --> C["Agent Setup"]
    A --> D["Logger Setup"]
    A --> E["Evaluator Setup"]
    
    B --> F["Training Loop"]
    C --> F
    D --> F
    E --> F
    
    C --> G["A2C Agent"]
    C --> H["Random Agent"]
    
    G --> I["Environment-specific\nNetworks"]
    
    F --> J["Training Process"]
    J --> K["Learning Steps"]
    J --> L["Evaluation"]
    J --> M["Logging"]
    J --> N["Checkpointing"]
```

Sources: [jumanji/training/setup_train.py:69-499](), [jumanji/training/train.py:1-116]()

## Setting Up the Training Environment

To train an agent, you first need to set up the environment. Jumanji provides a convenient way to create environments using the `make` function and then apply appropriate wrappers for training.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Setup as "Setup Functions"
    participant Env as "Environment"
    participant Wrappers as "Wrappers"
    participant Agent as "Agent"
    
    User->>Setup: setup_env(cfg)
    Setup->>Env: jumanji.make(cfg.env.registered_version)
    
    alt Multi-agent environment
        Setup->>Wrappers: MultiToSingleWrapper(env)
    end
    
    Setup->>Wrappers: VmapAutoResetWrapper(env)
    Wrappers->>User: Wrapped Environment
    
    User->>Setup: setup_agent(cfg, env)
    Setup->>Agent: Create Agent (A2C or Random)
    Agent->>User: Agent Instance
```

Sources: [jumanji/training/setup_train.py:92-104](), [jumanji/__init__.py:15-152]()

### Environment Registry

Jumanji includes a wide variety of registered environments that can be instantiated using the `make` function. These environments are divided into categories:

- Logic environments (e.g., Game2048, RubiksCube, Sudoku)
- Packing environments (e.g., BinPack, FlatPack, Tetris)
- Routing environments (e.g., Cleaner, Connector, Maze, Snake)
- Swarm environments (e.g., SearchAndRescue)

```python
# Example of creating an environment
import jumanji
env = jumanji.make("Snake-v1")
```

Sources: [jumanji/__init__.py:15-152](), [jumanji/environments/__init__.py:1-94]()

## Setting Up Agents

Jumanji supports two primary agent types:

1. **Random Agent**: A simple agent that samples random actions from the environment's action space
2. **A2C Agent**: An Advantage Actor-Critic agent that learns through policy gradient methods

The agent setup is handled by the `setup_agent` function, which configures the agent based on the environment and configuration settings.

```mermaid
classDiagram
    class Agent {
        +init_params(key)
        +run_epoch(training_state)
        +make_policy(policy_params, stochastic)
    }
    
    class RandomAgent {
        -random_policy
        +init_params(key)
        +run_epoch(training_state)
        +make_policy(policy_params, stochastic)
    }
    
    class A2CAgent {
        -actor_critic_networks
        -optimizer
        +init_params(key)
        +run_epoch(training_state)
        +make_policy(policy_params, stochastic)
    }
    
    Agent <|-- RandomAgent
    Agent <|-- A2CAgent
```

Sources: [jumanji/training/setup_train.py:106-134](), [jumanji/training/evaluator.py:30-157]()

### Configuring Agents

Agent configuration is defined in the configuration file, where you can specify:

- Agent type (`random` or `a2c`)
- Learning parameters for A2C agents (learning rate, discount factor, etc.)
- Network architecture parameters

Example configuration from `config.yaml`:

```yaml
agent: random  # [random, a2c]

env:
  a2c:
    learning_rate: 0.001
    discount_factor: 0.99
    normalize_advantage: true
    l_pg: 1.0
    l_td: 1.0
    l_en: 0.01
```

Sources: [jumanji/training/configs/config.yaml:1-13]()

## Network Architectures

For learning agents like A2C, Jumanji provides environment-specific network architectures tailored to the observation and action spaces of each environment. The `setup_actor_critic_neworks` function selects the appropriate network architecture based on the environment type.

```mermaid
flowchart TD
    A["setup_actor_critic_networks"] --> B{"Environment Type"}
    
    B -->|"bin_pack"| C["make_actor_critic_networks_bin_pack"]
    B -->|"snake"| D["make_actor_critic_networks_snake"]
    B -->|"tsp"| E["make_actor_critic_networks_tsp"]
    B -->|"..."| F["..."]
    
    C --> G["Actor-Critic Networks"]
    D --> G
    E --> G
    F --> G
    
    G --> H["Policy Network"]
    G --> I["Value Network"]
    G --> J["Parametric Action Distribution"]
```

Sources: [jumanji/training/setup_train.py:220-438](), [jumanji/training/networks/__init__.py:1-112]()

### Example: Connector Environment Networks

To illustrate how network architectures are designed for specific environments, here's a detailed look at the network architecture for the Connector environment:

```mermaid
flowchart TD
    A["make_actor_critic_networks_connector"] --> B["ConnectorTorso"]
    A --> C["Policy Network"]
    A --> D["Value Network"]
    
    B --> E["CNN Block"]
    B --> F["MLP Torso"]
    B --> G["Transformer Blocks"]
    
    E --> H["Feature Extraction"]
    F --> I["Feature Processing"]
    G --> J["Agent Interaction Modeling"]
    
    C --> K["Policy Head MLP"]
    D --> L["Value Head MLP"]
    
    K --> M["Action Logits"]
    L --> N["State Value"]
```

The network architecture for Connector includes:
- A CNN block to process the grid observation
- An MLP torso for feature processing
- Transformer blocks to model agent interactions
- Separate policy and value heads

Sources: [jumanji/training/networks/connector/actor_critic.py:1-253]()

## Logging and Evaluation

Jumanji provides several options for logging training progress and evaluating agent performance.

### Loggers

There are multiple logger types available:

- **TerminalLogger**: Logs output to the terminal
- **TensorboardLogger**: Logs to TensorBoard for visualization
- **NeptuneLogger**: Logs to Neptune.ai for remote tracking
- **NoOpLogger**: Does nothing (useful for distributed training)

```mermaid
classDiagram
    class Logger {
        +write(data, label, env_steps)
        +close()
        +upload_checkpoint()
    }
    
    class TerminalLogger {
        +write(data, label, env_steps)
    }
    
    class TensorboardLogger {
        +writer: SummaryWriter
        +write(data, label, env_steps)
    }
    
    class NeptuneLogger {
        +run: NeptuneRun
        +write(data, label, env_steps)
    }
    
    class NoOpLogger {
        +write(data, label, env_steps)
    }
    
    Logger <|-- TerminalLogger
    Logger <|-- TensorboardLogger
    Logger <|-- NeptuneLogger
    Logger <|-- NoOpLogger
```

Sources: [jumanji/training/loggers.py:1-248](), [jumanji/training/setup_train.py:69-89]()

### Evaluation

The `Evaluator` class is used to assess agent performance during training. It supports both stochastic and greedy evaluation modes:

- **Stochastic evaluation**: Actions are sampled from the policy distribution
- **Greedy evaluation**: Actions are selected deterministically by taking the argmax of the policy logits

Evaluators run multiple episodes and report metrics such as episode return and episode length.

Sources: [jumanji/training/evaluator.py:30-157](), [jumanji/training/setup_train.py:441-455]()

## Training Process

The complete training process is orchestrated by the `train.py` script, which:

1. Sets up the environment, agent, loggers, and evaluators
2. Initializes the training state
3. Runs the training loop for a specified number of epochs
4. Periodically evaluates the agent's performance
5. Logs training metrics and evaluation results

```mermaid
sequenceDiagram
    participant Main as "Main Training Loop"
    participant Eval as "Evaluator"
    participant Agent as "Agent"
    participant Logger as "Logger"
    
    Main->>Eval: run_evaluation(training_state, key)
    Eval->>Main: metrics
    Main->>Logger: write(metrics, "eval_stochastic", env_steps)
    
    opt Not a Random Agent
        Main->>Eval: run_evaluation(training_state, key)
        Eval->>Main: metrics
        Main->>Logger: write(metrics, "eval_greedy", env_steps)
    end
    
    Main->>Agent: epoch_fn(training_state)
    Agent->>Main: training_state, metrics
    Main->>Logger: write(metrics, "train", env_steps)
```

Sources: [jumanji/training/train.py:1-116]()

## Building a Custom Agent

To create your own custom agent, you need to implement the `Agent` interface with the following methods:

1. `init_params`: Initialize the agent's parameters
2. `run_epoch`: Run one training epoch
3. `make_policy`: Create a policy function from the agent's parameters

Your agent should be compatible with the training state structure used by Jumanji:

```python
TrainingState = Struct(
    params_state=ParamsState,  # Agent parameters and optimizer state
    acting_state=ActingState,  # Environment and acting state
)
```

## Example: Training a Custom A2C Agent on Snake

Here's a complete example workflow for training an A2C agent on the Snake environment:

1. **Create a configuration file**:
```yaml
defaults:
  - _self_
  - env: snake

agent: a2c

seed: 42

logger:
  type: tensorboard
  save_checkpoint: true
  name: a2c_snake

env:
  a2c:
    learning_rate: 0.0003
    discount_factor: 0.99
    normalize_advantage: true
    l_pg: 1.0
    l_td: 0.5
    l_en: 0.01
  
  network:
    num_channels: 64
    policy_layers: [64, 64]
    value_layers: [64, 64]
  
  training:
    n_steps: 20
    total_batch_size: 64
    num_learner_steps_per_epoch: 4
    num_epochs: 1000
  
  evaluation:
    eval_total_batch_size: 16
    greedy_eval_total_batch_size: 16
```

2. **Run the training script**:
```bash
python -m jumanji.training.train
```

3. **Monitor training progress** using the configured logger (TensorBoard in this example)

4. **Evaluate the trained agent** using the evaluation tools provided

## Summary

Training custom agents in Jumanji involves:

1. Selecting or registering an environment
2. Configuring the agent and network architecture
3. Setting up loggers and evaluators
4. Running the training process
5. Analyzing the results

The modular design of Jumanji's training system allows for experimentation with different agent types, network architectures, and training configurations to optimize performance on the diverse set of environments provided.

Sources: [jumanji/training/setup_train.py:1-499](), [jumanji/training/train.py:1-116]()

---

# Page: Using Pre-trained Models

# Using Pre-trained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/load_checkpoints.ipynb](examples/load_checkpoints.ipynb)
- [jumanji/training/configs/env/cleaner.yaml](jumanji/training/configs/env/cleaner.yaml)
- [jumanji/training/configs/env/game_2048.yaml](jumanji/training/configs/env/game_2048.yaml)
- [jumanji/training/configs/env/job_shop.yaml](jumanji/training/configs/env/job_shop.yaml)
- [jumanji/training/configs/env/maze.yaml](jumanji/training/configs/env/maze.yaml)
- [jumanji/training/configs/env/rubiks_cube.yaml](jumanji/training/configs/env/rubiks_cube.yaml)
- [jumanji/training/configs/env/snake.yaml](jumanji/training/configs/env/snake.yaml)
- [jumanji/training/configs/env/sudoku.yaml](jumanji/training/configs/env/sudoku.yaml)
- [jumanji/training/configs/env/tetris.yaml](jumanji/training/configs/env/tetris.yaml)

</details>



## Introduction

This document explains how to use pre-trained reinforcement learning models with Jumanji environments. Pre-trained models allow you to immediately leverage trained agents without having to train them yourself. This is particularly useful for benchmarking, demonstrations, and as starting points for further training. For information about training custom agents from scratch, see [Training Custom Agents](#6.2).

## Pre-trained Models Location

Jumanji provides pre-trained models for most of its environments through the Hugging Face Hub. These models have been trained using the A2C (Advantage Actor-Critic) algorithm and are ready to use with minimal setup.

```mermaid
flowchart LR
    A["HuggingFace Hub"] --> B["InstaDeepAI Organization"]
    B --> C["Jumanji Pre-trained Models"]
    C --> D["Environment-specific Models"]
    D --> E["BinPack-v2"]
    D --> F["Snake-v1"]
    D --> G["RubiksCube-partly-scrambled-v0"]
    D --> H["Game2048-v1"]
    D --> I["...and others"]
```

Sources: [examples/load_checkpoints.ipynb:222-224]()

## Loading Pre-trained Models

### Prerequisites

To use pre-trained models, you'll need:
- Jumanji installed with training dependencies (`pip install "jumanji[train]"`)
- The `huggingface_hub` package for downloading model checkpoints
- JAX for model inference

### Loading Process

The process for loading a pre-trained model involves:
1. Setting up the environment configuration
2. Downloading the checkpoint from Hugging Face
3. Loading the model parameters
4. Creating a policy function from the loaded parameters

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant HF as "Hugging Face Hub"
    participant Config as "Environment Config"
    participant Agent as "Agent Setup"
    participant Env as "Environment"
    
    User->>Config: "Load configuration (Hydra)"
    User->>HF: "Download checkpoint"
    HF-->>User: "Return training state file"
    User->>User: "Extract parameters"
    User->>Env: "setup_env()"
    User->>Agent: "setup_agent()"
    User->>User: "Create inference policy"
```

Sources: [examples/load_checkpoints.ipynb:135-248]()

### Code Example

Here's how to load a pre-trained model:

1. First, select the environment and agent type:

```python
env = "bin_pack"  # Choose from available environments
agent = "a2c"     # Currently only A2C models are available
```

2. Download the checkpoint from the Hugging Face Hub:

```python
REPO_ID = f"InstaDeepAI/jumanji-benchmark-a2c-{cfg.env.registered_version}"
FILENAME = f"{cfg.env.registered_version}_training_state"
model_checkpoint = hf_hub_download(repo_id=REPO_ID, filename=FILENAME)
```

3. Load the checkpoint and create the policy:

```python
with open(model_checkpoint, "rb") as f:
    training_state = pickle.load(f)
    
params = first_from_device(training_state.params_state.params)
env = setup_env(cfg).unwrapped
agent = setup_agent(cfg, env)
policy = jax.jit(agent.make_policy(params.actor, stochastic=False))
```

Sources: [examples/load_checkpoints.ipynb:135-248]()

## Running Inference with Pre-trained Models

Once you've loaded a pre-trained model, you can use it to run inference on the environment. This involves:

1. Resetting the environment to get an initial state
2. Repeatedly:
   - Using the policy to select actions based on observations
   - Stepping the environment with those actions
   - Collecting the resulting states

### Inference Process

```mermaid
flowchart TD
    A["Reset Environment"] --> B["Initial State + Timestep"]
    B --> C["Policy Predicts Action"]
    C --> D["Step Environment"]
    D --> E["New State + Timestep"]
    E --> F{"Is Terminal?"}
    F -->|"No"| C
    F -->|"Yes"| G["End Episode"]

    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
```

Sources: [examples/load_checkpoints.ipynb:267-285]()

### Code Example

Here's how to run a few episodes with a pre-trained model:

```python
NUM_EPISODES = 2

reset_fn = jax.jit(env.reset)
step_fn = jax.jit(env.step)
states = []
key = jax.random.PRNGKey(cfg.seed)

for episode in range(NUM_EPISODES):
    key, reset_key = jax.random.split(key)
    state, timestep = reset_fn(reset_key)
    states.append(state)
    while not timestep.last():
        key, action_key = jax.random.split(key)
        observation = jax.tree_util.tree_map(lambda x: x[None], timestep.observation)
        action, _ = policy(observation, action_key)
        state, timestep = step_fn(state, action.squeeze(axis=0))
        states.append(state)
```

Sources: [examples/load_checkpoints.ipynb:267-285]()

## Available Pre-trained Models

The following table lists the main environments with available pre-trained models:

| Environment | Version | Description | Network Architecture |
|-------------|---------|-------------|---------------------|
| BinPack | v2 | Bin packing optimization | Transformer-based with 2 layers |
| Game2048 | v1 | 2048 puzzle game | CNN with 32 channels + MLP |
| Snake | v1 | Classic snake game | CNN with 32 channels + separate policy/value networks |
| RubiksCube | partly-scrambled-v0 | 3D puzzle cube | Embedding + dense layers |
| Tetris | v0 | Tetris game | CNN + tetromino-specific layers |
| Sudoku | very-easy-v0 | Sudoku puzzle | Attention-based with 4 heads |
| Maze | v0 | Path finding | CNN with multiple channels |
| Cleaner | v0 | Grid cleaning task | CNN with 3 channels |
| JobShop | v0 | Job scheduling | Transformer-based architecture |

Sources: [jumanji/training/configs/env/tetris.yaml:1-26](), [jumanji/training/configs/env/rubiks_cube.yaml:1-26](), [jumanji/training/configs/env/game_2048.yaml:1-26](), [jumanji/training/configs/env/snake.yaml:1-26](), [jumanji/training/configs/env/sudoku.yaml:1-27](), [jumanji/training/configs/env/cleaner.yaml:1-26](), [jumanji/training/configs/env/maze.yaml:1-26](), [jumanji/training/configs/env/job_shop.yaml:1-29]()

## Model Architecture and Training Details

Each pre-trained model has been configured with a specific network architecture tailored to its environment. The configurations are stored in YAML files in the Jumanji repository.

```mermaid
classDiagram
    class AgentConfig {
        +normalize_advantage: bool
        +discount_factor: float
        +bootstrapping_factor: float
        +l_pg: float
        +l_td: float
        +l_en: float
        +learning_rate: float
    }
    
    class NetworkConfig {
        +architecture_specific_params
    }
    
    class TrainingConfig {
        +num_epochs: int
        +num_learner_steps_per_epoch: int
        +n_steps: int
        +total_batch_size: int
    }
    
    class EvaluationConfig {
        +eval_total_batch_size: int
        +greedy_eval_total_batch_size: int
    }
    
    class EnvironmentConfig {
        +name: string
        +registered_version: string
    }
    
    EnvironmentConfig -- NetworkConfig
    EnvironmentConfig -- TrainingConfig
    EnvironmentConfig -- EvaluationConfig
    EnvironmentConfig -- AgentConfig
```

Sources: [jumanji/training/configs/env/tetris.yaml:1-26](), [jumanji/training/configs/env/rubiks_cube.yaml:1-26](), [jumanji/training/configs/env/game_2048.yaml:1-26](), [jumanji/training/configs/env/snake.yaml:1-26](), [jumanji/training/configs/env/sudoku.yaml:1-27]()

### Example Configuration: Snake Environment

```yaml
name: snake
registered_version: Snake-v1

network:
    num_channels: 32
    policy_layers: [64, 64]
    value_layers: [128, 128]

training:
    num_epochs: 200
    num_learner_steps_per_epoch: 500
    n_steps: 20
    total_batch_size: 128

evaluation:
    eval_total_batch_size: 1024
    greedy_eval_total_batch_size: 1024

a2c:
    normalize_advantage: False
    discount_factor: 0.997
    bootstrapping_factor: 0.95
    l_pg: 1.0
    l_td: 1.0
    l_en: 0.01
    learning_rate: 3e-4
```

Sources: [jumanji/training/configs/env/snake.yaml:1-26]()

## Visualizing Model Performance

After running inference with a pre-trained model, you may want to visualize the performance. Jumanji environments provide rendering capabilities to display the state of the environment at each step.

The states collected during inference can be rendered to create an animation showing the model's decision-making process:

```python
# Assuming 'states' contains the states from running inference
# You can create an animation from these states using the environment's render method
frames = [env.render(state) for state in states]

# The frames can then be displayed as an animation using matplotlib or other visualization libraries
```

Sources: [examples/load_checkpoints.ipynb:292-307]()

## Best Practices and Tips

1. **Deterministic vs. Stochastic Policies**: By default, the loaded policy will be deterministic (greedy). If you want to introduce exploration, you can set `stochastic=True` when creating the policy:
   ```python
   policy = jax.jit(agent.make_policy(params.actor, stochastic=True))
   ```

2. **Batch Processing**: The pre-trained models are designed to work with batched inputs. When running inference for a single environment, you need to add a batch dimension to observations before passing them to the policy.

3. **JAX Acceleration**: Use JAX's JIT compilation for both the environment functions and the policy to achieve better performance:
   ```python
   reset_fn = jax.jit(env.reset)
   step_fn = jax.jit(env.step)
   policy = jax.jit(agent.make_policy(params.actor, stochastic=False))
   ```

4. **Different Environment Versions**: Make sure to use the correct environment version that matches the pre-trained model. The model checkpoint names include the environment version they were trained on.

Sources: [examples/load_checkpoints.ipynb:240-248](), [examples/load_checkpoints.ipynb:267-285]()

## Conclusion

Pre-trained models provide a convenient way to jumpstart your work with Jumanji environments, allowing you to focus on extending existing solutions rather than starting from scratch. The models available on the Hugging Face Hub represent solid baselines for a variety of environments and can serve as reference points for developing and benchmarking your own agents.

For further exploration, check out the example notebook in the Jumanji repository, which demonstrates the full workflow for loading and using pre-trained models.