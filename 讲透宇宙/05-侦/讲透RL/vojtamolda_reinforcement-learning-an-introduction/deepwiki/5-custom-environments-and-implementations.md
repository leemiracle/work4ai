<!-- source: DeepWiki mcp.deepwiki.com · repo vojtamolda/reinforcement-learning-an-introduction · page 5 Custom Environments and Implementations · fetched 2026-12-07 -->

# Custom Environments and Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter07/walk.py](chapter07/walk.py)
- [chapter08/branch.py](chapter08/branch.py)
- [chapter08/maze.py](chapter08/maze.py)

</details>



This document covers the custom OpenAI Gym environments and specialized implementations created for the reinforcement learning exercises in this repository. These environments provide specific dynamics and scenarios required by the textbook exercises that are not available in standard Gym environments.

The custom environments implement classical RL problems including random walks, maze navigation, and branching state spaces. Each environment follows the standard Gym interface while providing unique dynamics tailored to specific learning objectives from Sutton & Barto's textbook.

For detailed documentation of individual environments, see [Environment Catalog](#5.1). For core algorithm implementations that work with these environments, see [Algorithm Implementations](#5.2).

## Environment Architecture Overview

The custom environments are built on the OpenAI Gym framework and follow a consistent architectural pattern. Each environment implements the core Gym interface methods while providing specialized dynamics for specific textbook exercises.

### Custom Environment Class Hierarchy

```mermaid
classDiagram
    class gym_Env {
        +action_space
        +observation_space
        +reward_range
        +step(action)
        +reset()
        +render()
        +seed()
    }
    
    class BranchingStatesEnv {
        +n: int
        +b: int
        +p_termination: float
        +transitions: ndarray
        +rewards: ndarray
        +probs: ndarray
        +branches(state, action)
        +step(action)
        +reset()
        +seed()
    }
    
    class ShortcutMazeEnv {
        +size: tuple
        +start: tuple
        +goal: tuple
        +shortcut_timestep: int
        +walls: list
        +actions: list
        +step(action)
        +reset()
        +render()
    }
    
    class RandomWalkEnv {
        +size: int
        +position: int
        +step(action)
        +reset()
        +render()
        +seed()
    }
    
    class MultiDiscreteObservationWrapper {
        +observation_space
        +observation(observation)
    }
    
    gym_Env <|-- BranchingStatesEnv
    gym_Env <|-- ShortcutMazeEnv
    gym_Env <|-- RandomWalkEnv
    gym_Env <|-- MultiDiscreteObservationWrapper
    ShortcutMazeEnv --o MultiDiscreteObservationWrapper
```

Sources: [chapter08/branch.py:6-76](), [chapter08/maze.py:9-124](), [chapter07/walk.py:5-54]()

## Environment Implementation Patterns

### Standard Gym Interface Implementation

All custom environments implement the standard Gym interface with consistent patterns for state management, action handling, and reward computation. The environments share common implementation approaches while providing unique dynamics.

```mermaid
flowchart TD
    step["step(action)"] --> validate["Validate Action"]
    validate --> dynamics["Apply Environment Dynamics"]
    dynamics --> collision["Check Constraints/Collisions"]
    collision --> reward["Calculate Reward"]
    reward --> terminal["Check Terminal State"]
    terminal --> return_state["Return (state, reward, done, info)"]
    
    reset["reset()"] --> init_state["Initialize State"]
    init_state --> return_init["Return Initial State"]
    
    seed["seed(seed)"] --> np_random["Set np_random"]
    np_random --> generate["Generate Environment Parameters"]
    
    render["render()"] --> display["Display Current State"]
```

Sources: [chapter08/branch.py:35-43](), [chapter08/maze.py:30-57](), [chapter07/walk.py:17-32]()

### State Space and Action Space Definitions

The environments use different state and action space configurations depending on their specific requirements:

| Environment | State Space | Action Space | Characteristics |
|-------------|-------------|--------------|-----------------|
| `BranchingStatesEnv` | `Discrete(n)` | `Discrete(2)` | Configurable branching factor |
| `ShortcutMazeEnv` | `MultiDiscrete(size)` | `Discrete(4)` | 2D grid navigation |
| `RandomWalkEnv` | `Discrete(size)` | `Discrete(1)` | 1D random walk |

Sources: [chapter08/branch.py:8-15](), [chapter08/maze.py:17-20](), [chapter07/walk.py:7-11]()

## Environment Registration and Integration

### Gym Registry Integration

Each environment is registered with the Gym environment registry to enable standard instantiation patterns. The registration includes environment-specific parameters and configuration options.

```mermaid
flowchart LR
    subgraph "Environment Registration"
        branch_reg["BranchingStates-v0<br/>n=1000, b=3"]
        maze_reg["ShortcutMaze-v0<br/>MultiDiscrete Wrapper"]
        walk_reg["RandomWalk-v0<br/>size=5"]
    end
    
    subgraph "Environment Classes"
        BranchingStatesEnv["BranchingStatesEnv"]
        ShortcutMazeEnv["ShortcutMazeEnv"]
        RandomWalkEnv["RandomWalkEnv"]
    end
    
    subgraph "Gym Registry"
        gym_register["gym.envs.registration.register"]
    end
    
    branch_reg --> BranchingStatesEnv
    maze_reg --> ShortcutMazeEnv
    walk_reg --> RandomWalkEnv
    
    BranchingStatesEnv --> gym_register
    ShortcutMazeEnv --> gym_register
    RandomWalkEnv --> gym_register
```

Sources: [chapter08/branch.py:71-76](), [chapter08/maze.py:121-124](), [chapter07/walk.py:49-54]()

## Specialized Environment Features

### Dynamic Environment Modification

Some environments support dynamic changes during execution. The `ShortcutMazeEnv` modifies its wall configuration at a specific timestep to demonstrate adaptation to environment changes.

```mermaid
sequenceDiagram
    participant Agent
    participant ShortcutMazeEnv
    participant Wall_State
    
    Agent->>ShortcutMazeEnv: step(action)
    ShortcutMazeEnv->>ShortcutMazeEnv: Check timestep
    alt timestep == shortcut_timestep
        ShortcutMazeEnv->>Wall_State: Remove wall
        Note over ShortcutMazeEnv: Opens shortcut path
    end
    ShortcutMazeEnv->>ShortcutMazeEnv: Process action
    ShortcutMazeEnv->>Agent: Return (state, reward, done, info)
```

Sources: [chapter08/maze.py:34-36]()

### Stochastic Dynamics and Branching

The `BranchingStatesEnv` implements complex stochastic dynamics with configurable branching factors and termination probabilities. It generates random transitions, rewards, and probabilities during seed initialization.

```mermaid
flowchart TD
    subgraph "BranchingStatesEnv Dynamics"
        seed_init["seed() Initialization"]
        seed_init --> gen_trans["Generate transitions[n,a,b+1]"]
        seed_init --> gen_rewards["Generate rewards[n,a,b+1]"]
        seed_init --> gen_probs["Generate probabilities[n,a,b+1]"]
        
        gen_trans --> set_terminal["Set terminal transitions"]
        gen_rewards --> set_reward_zero["Set terminal rewards to 0"]
        gen_probs --> set_prob_dist["Set probability distribution"]
        
        set_prob_dist --> p_term["p_termination -> index 0"]
        set_prob_dist --> p_branch["(1-p_termination)/b -> other indices"]
    end
    
    subgraph "Step Execution"
        step_action["step(action)"]
        step_action --> get_branches["branches(state, action)"]
        get_branches --> sample_outcome["np_random.choice(1+b, p=probs)"]
        sample_outcome --> return_result["Return sampled outcome"]
    end
```

Sources: [chapter08/branch.py:45-68](), [chapter08/branch.py:28-39]()

## Environment Wrappers and Utilities

### Observation Space Transformation

The `MultiDiscreteObservationWrapper` transforms multi-dimensional discrete observations into flat single-index observations, enabling compatibility with algorithms that expect simple discrete state spaces.

```mermaid
flowchart LR
    subgraph "Input"
        multi_obs["MultiDiscrete Observation<br/>(x, y) coordinates"]
    end
    
    subgraph "Wrapper Processing"
        wrapper["MultiDiscreteObservationWrapper"]
        ravel["np.ravel_multi_index()"]
    end
    
    subgraph "Output"
        flat_obs["Discrete Observation<br/>Single index"]
    end
    
    multi_obs --> wrapper
    wrapper --> ravel
    ravel --> flat_obs
```

Sources: [chapter08/maze.py:108-119]()

This wrapper pattern allows environments with complex observation spaces to be used with tabular RL algorithms that expect simple discrete state representations.

---

