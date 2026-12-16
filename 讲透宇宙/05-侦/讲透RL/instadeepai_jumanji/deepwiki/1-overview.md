<!-- source: DeepWiki mcp.deepwiki.com · repo instadeepai/jumanji · page 1 Overview · fetched 2026-11-13 -->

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

