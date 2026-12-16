<!-- source: DeepWiki mcp.deepwiki.com · repo MathFoundationRL/Book-Mathematical-Foundation-of-Reinforcement-Learning · page 4 Implementations · fetched 2026-11-13 -->

# Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Code for grid world/README.md](Code for grid world/README.md)
- [Code for grid world/matlab_version/figure_plot.m](Code for grid world/matlab_version/figure_plot.m)
- [Code for grid world/matlab_version/main_example.m](Code for grid world/matlab_version/main_example.m)
- [Code for grid world/python_version/src/grid_world.py](Code for grid world/python_version/src/grid_world.py)

</details>



This page provides an overview of the code implementations included in the Mathematical Foundation of Reinforcement Learning repository. These implementations serve as practical demonstrations of the theoretical concepts covered in the book and provide a platform for experimentation with reinforcement learning algorithms.

The implementations consist of a Grid World environment developed in both Python and MATLAB, which enables users to test various reinforcement learning algorithms in a simple, controlled setting. This page focuses on the high-level structure and common features of these implementations, while detailed information about each specific implementation can be found in their respective pages: [Grid World Environment](#4.1), [Python Implementation](#4.2), and [MATLAB Implementation](#4.3).

## Implementation Overview

The repository provides implementations that demonstrate the theoretical concepts of reinforcement learning in a concrete, executable form. These implementations allow users to understand the practical application of reinforcement learning concepts, test different algorithms, and visualize results.

**Code Entity to System Mapping**
```mermaid
graph TB
    subgraph "Implementation_Structure"
        GridWorldEnv["Grid World Environment"]
        
        subgraph "Python_Implementation"
            PyEnv["GridWorld (src/grid_world.py)"]
            PyExamples["example_grid_world.py"]
            PyArgs["arguments.py"]
        end
        
        subgraph "MATLAB_Implementation"
            MatlabMain["main_example.m"]
            MatlabFunctions["stochastic_policy / next_state_and_reward"]
            MatlabVis["figure_plot.m / drawPolicyArrow"]
        end
        
        GridWorldEnv --- PyEnv
        GridWorldEnv --- MatlabMain
    end
```

Sources: [Code for grid world/README.md:5-7](), [Code for grid world/README.md:92-94](), [Code for grid world/README.md:153-154](), [Code for grid world/README.md:161-164](), [Code for grid world/matlab_version/main_example.m:1-11]()

## Grid World Environment

The Grid World environment serves as the foundation for both implementations. It provides a simple 2D grid-based world where an agent can move in directions defined by the `action_space`. The environment includes:

- A customizable `env-size` [Code for grid world/python_version/src/grid_world.py:12-18]().
- `start-state` and `target-state` definitions [Code for grid world/python_version/src/grid_world.py:19-20]().
- `forbidden-states` (obstacles) [Code for grid world/python_version/src/grid_world.py:21-21]().
- Reward structure defined by `reward_target`, `reward_forbidden`, and `reward_step` [Code for grid world/python_version/src/grid_world.py:25-27]().
- Visualization capabilities including state values and policy arrows [Code for grid world/python_version/src/grid_world.py:140-160]().

For details, see [Grid World Environment](#4.1).

```mermaid
graph TD
    subgraph "Grid_World_Logic"
        State["States (x,y coordinates)"]
        Action["action_space (up, down, left, right, stay)"]
        Reward["reward_target / reward_forbidden / reward_step"]
        Transition["step(action) / next_state_and_reward"]
        Policy["policy_matrix (action probabilities)"]
        
        State --> Transition
        Action --> Transition
        Transition --> Reward
        State --> Policy
        Policy --> Action
    end
```

Sources: [Code for grid world/README.md:40-48](), [Code for grid world/README.md:55-66](), [Code for grid world/README.md:98-100](), [Code for grid world/matlab_version/main_example.m:72-91](), [Code for grid world/python_version/src/grid_world.py:47-62]()

## Implementation Components

Both implementations share similar components that reflect the fundamental elements of reinforcement learning. In the Python version, this is encapsulated in the `GridWorld` class, while the MATLAB version uses functional scripts like `next_state_and_reward`.

```mermaid
graph LR
    subgraph "Code_Interaction_Flow"
        Environment["GridWorld Instance / main_example.m"]
        Agent["Algorithm Logic (User Provided)"]
        Policy["policy_matrix / policy"]
        StateValues["add_state_values() / state_value"]
        Visualization["render() / figure_plot.m"]
        
        Environment --> Agent
        Agent -- "step(action) / next_state_and_reward" --> Environment
        Environment -- "reward / next_state" --> Agent
        Agent --> Policy
        Agent --> StateValues
        Environment --> Visualization
        StateValues --> Visualization
        Policy --> Visualization
    end
```

Sources: [Code for grid world/README.md:89-102](), [Code for grid world/README.md:130-132](), [Code for grid world/README.md:161-177](), [Code for grid world/matlab_version/main_example.m:60-69]()

## Execution Flow

The following sequence illustrates the typical interaction with the environment code, as seen in `example_grid_world.py` and `main_example.m`.

```mermaid
sequenceDiagram
    participant User
    participant Environment
    participant Visualization
    
    User->>Environment: env = GridWorld() / reset() / initialize params
    Environment->>User: return initial state
    loop For each step
        User->>User: action = np.random.choice(env.action_space) / stochastic_policy()
        User->>Environment: env.step(action) / next_state_and_reward()
        Environment->>User: next_state, reward, done
        User->>Visualization: env.render() / figure_plot()
    end
```

Sources: [Code for grid world/README.md:95-100](), [Code for grid world/README.md:140-141](), [Code for grid world/matlab_version/main_example.m:60-69]()

## Python Implementation Features

The Python implementation provides a flexible and object-oriented approach. For details, see [Python Implementation](#4.2).

| Feature | Description |
|---------|-------------|
| `GridWorld` Class | Encapsulates environment logic in `src/grid_world.py` [Code for grid world/python_version/src/grid_world.py:10-10](). |
| `arguments.py` | Centralized configuration for sizes, states, and rewards [Code for grid world/python_version/src/grid_world.py:8-27](). |
| `render()` | Interactive visualization using `matplotlib` and `patches` [Code for grid world/python_version/src/grid_world.py:97-137](). |
| `add_state_values()` | Method to overlay numerical state values on the grid [Code for grid world/python_version/src/grid_world.py:152-160](). |
| Coordinate System | Uses `(0,0)` as the origin following Python conventions [Code for grid world/README.md:75-76](). |

Sources: [Code for grid world/README.md:75-76](), [Code for grid world/README.md:92-94](), [Code for grid world/README.md:115-119](), [Code for grid world/README.md:130-132]()

## MATLAB Implementation Features

The MATLAB implementation offers a procedural approach with robust plotting. For details, see [MATLAB Implementation](#4.3).

| Feature | Description |
|---------|-------------|
| `main_example.m` | The primary entry point for execution [Code for grid world/matlab_version/main_example.m:1-3](). |
| `drawPolicyArrow` | Customizes arrow length proportional to action probability [Code for grid world/matlab_version/figure_plot.m:218-231](). |
| `exportgraphics()` | Used for saving high-quality output figures (requires R2020a+) [Code for grid world/matlab_version/figure_plot.m:57-57](). |
| Trajectory Views | Supports both stochastic and deterministic trajectory plots [Code for grid world/matlab_version/figure_plot.m:108-154](). |

Sources: [Code for grid world/README.md:149-153](), [Code for grid world/README.md:157-164](), [Code for grid world/matlab_version/figure_plot.m:1-231]()

## Common Visualization Elements

Both implementations provide consistent visual cues to represent the MDP:

| Element | Visual Representation |
|---------|-------------|
| **Agent Position** | Blue star (Python) [Code for grid world/python_version/src/grid_world.py:125-125]() or marker (MATLAB) [Code for grid world/matlab_version/figure_plot.m:52-52](). |
| **Policy** | Arrows on each grid indicating direction and probability [Code for grid world/python_version/src/grid_world.py:148-148](). |
| **Obstacles** | Yellow grids (Forbidden states) [Code for grid world/README.md:43-43](). |
| **Target State** | Blue grid [Code for grid world/README.md:44-44](). |
| **State Values** | Numerical values displayed within each grid cell [Code for grid world/python_version/src/grid_world.py:160-160](). |
| **Trajectory** | Tracing historical movement (Green line in Python) [Code for grid world/python_version/src/grid_world.py:36-36](). |

Sources: [Code for grid world/README.md:40-48](), [Code for grid world/README.md:157-159](), [Code for grid world/python_version/src/grid_world.py:33-37]()

## Relationship to Theoretical Concepts

The implementations are designed to bridge theory and practice. The `policy_matrix` directly implements the stochastic policy $\pi(a|s)$ discussed in Chapter 1 [Code for grid world/README.md:111-113](), while the `step` function and `next_state_and_reward` implement the state transition probability $p(s', r | s, a)$ from the MDP framework [Code for grid world/python_version/src/grid_world.py:65-90](), [Code for grid world/matlab_version/main_example.m:72-91]().

Sources: [Code for grid world/README.md:3-7](), [Code for grid world/README.md:111-113](), [Code for grid world/python_version/src/grid_world.py:65-90]()

## Limitations and Considerations

- **Educational Focus**: The code is designed for teaching; some algorithms are intentionally omitted as they are intended for student homework [Code for grid world/README.md:7-9]().
- **Coordinate Conventions**: Both implementations use programming coordinate systems (origin at top-left) which may differ from standard mathematical cartesian plots [Code for grid world/README.md:75-76]().
- **Environment Scope**: The Grid World is the primary benchmark; users must implement their own wrappers for more complex environments [Code for grid world/README.md:5-7]().

Sources: [Code for grid world/README.md:7-9](), [Code for grid world/README.md:75-76]()

---

