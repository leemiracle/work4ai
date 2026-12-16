<!-- source: DeepWiki mcp.deepwiki.com · repo instadeepai/jumanji · page 3 Environments · fetched 2026-11-13 -->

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

