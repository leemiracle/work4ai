<!-- source: DeepWiki mcp.deepwiki.com · repo MatthewJA/Inverse-Reinforcement-Learning · page 3 MDP Environments · fetched 2026-12-07 -->

# MDP Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [irl/mdp/__init__.py](irl/mdp/__init__.py)
- [irl/mdp/gridworld.py](irl/mdp/gridworld.py)
- [irl/mdp/objectworld.py](irl/mdp/objectworld.py)

</details>



This page documents the `irl/mdp/` sub-package, which provides the two MDP environment implementations used throughout this repository: `Gridworld` and `Objectworld`. It describes the shared interface that both environments expose, and explains how that interface connects to the IRL algorithms.

For details on the individual environments, see [Gridworld](#3.1) and [Objectworld](#3.2). For documentation on the IRL algorithms that consume these environments, see [IRL Algorithms](#2).

---

## Sub-package Structure

The `irl/mdp/` directory contains three files:

| File | Contents |
|---|---|
| `irl/mdp/__init__.py` | Empty package marker |
| `irl/mdp/gridworld.py` | `Gridworld` class |
| `irl/mdp/objectworld.py` | `OWObject` class, `Objectworld` class |

`Objectworld` inherits from `Gridworld`, reusing its grid mechanics and `_transition_probability` implementation.

**Class Hierarchy**

```mermaid
classDiagram
    class Gridworld {
        +int grid_size
        +float wind
        +float discount
        +int n_states
        +int n_actions
        +tuple actions
        +ndarray transition_probability
        +feature_vector(i, feature_map) ndarray
        +feature_matrix(feature_map) ndarray
        +int_to_point(i) tuple
        +point_to_int(p) int
        +neighbouring(i, k) bool
        +reward(state_int) float
        +generate_trajectories(n, length, policy, random_start) ndarray
        +optimal_policy(state_int) int
        +optimal_policy_deterministic(state_int) int
        +average_reward(n_traj, length, policy) tuple
        -_transition_probability(i, j, k) float
    }

    class Objectworld {
        +int n_objects
        +int n_colours
        +dict objects
        +feature_vector(i, discrete) ndarray
        +feature_matrix(discrete) ndarray
        +reward(state_int) float
        +generate_trajectories(n, length, policy) ndarray
        +optimal_policy() NotImplementedError
        +optimal_policy_deterministic() NotImplementedError
    }

    Gridworld <|-- Objectworld : "inherits"
```

Sources: [irl/mdp/gridworld.py:1-37](), [irl/mdp/objectworld.py:1-84]()

---

## Shared Interface Contract

Both `Gridworld` and `Objectworld` expose the following interface. IRL algorithms depend exclusively on this contract — they do not call any environment-specific methods.

| Member | Type | Shape / Value | Description |
|---|---|---|---|
| `n_states` | `int` | `grid_size²` | Total number of discrete states |
| `n_actions` | `int` | `4` (GW) / `5` (OW) | Number of available actions |
| `discount` | `float` | `(0, 1)` | MDP discount factor γ |
| `transition_probability` | `ndarray` | `(n_states, n_actions, n_states)` | `[si, a, sk]` = P(sk \| si, a) |
| `feature_matrix(...)` | method | `(n_states, n_features)` | Feature representation of all states |
| `feature_vector(i, ...)` | method | `(n_features,)` | Feature vector for a single state |
| `reward(state_int)` | method | `float` | Ground-truth reward for a state |
| `generate_trajectories(n, length, policy)` | method | `ndarray (n, length, 3)` | Simulated state-action-reward tuples |
| `int_to_point(i)` | method | `(x, y)` | State integer → grid coordinate |
| `point_to_int(p)` | method | `int` | Grid coordinate → state integer |

> **Note:** `generate_trajectories` returns a NumPy array of shape `(n_trajectories, trajectory_length, 3)` where the last dimension is `(state_int, action_int, reward)`. The IRL algorithms use only the state and action columns.

Sources: [irl/mdp/gridworld.py:42-105](), [irl/mdp/objectworld.py:85-159]()

---

## How the Interface Connects to IRL Algorithms

The diagram below maps each interface member to the IRL algorithm functions that require it. This illustrates why the interface is defined the way it is.

**Data flow from MDP to IRL**

```mermaid
flowchart LR
    subgraph mdp["irl/mdp/ (MDP Environments)"]
        tp["transition_probability\nndarray (n_states, n_actions, n_states)"]
        fm["feature_matrix()\nndarray (n_states, n_features)"]
        gt["generate_trajectories()\nndarray (n, length, 3)"]
        rw["reward(state_int)\nfloat — ground truth only"]
    end

    subgraph algorithms["IRL Algorithms"]
        lirl["linear_irl.irl()\nlinear_irl.large_irl()"]
        me["maxent.irl()"]
        dme["deep_maxent.irl()"]
    end

    tp -->|"required by all"| lirl
    tp --> me
    tp --> dme

    fm -->|"large_irl only"| lirl
    fm --> me
    fm --> dme

    gt -->|"trajectories arg"| me
    gt --> dme

    rw -.->|"evaluation only\nnever passed to IRL"| VIZ["Visualization / EVD metric"]
```

Sources: [irl/mdp/gridworld.py:31-36](), [irl/mdp/objectworld.py:79-83](), [README.md:44-78]()

---

## State Encoding

Both environments represent states as integers in the range `[0, n_states)`. The mapping between integers and grid coordinates is defined in `int_to_point` and `point_to_int`:

- `int_to_point(i)` → `(i % grid_size, i // grid_size)` — column-major ordering
- `point_to_int((x, y))` → `x + y * grid_size`

So state `0` corresponds to coordinate `(0, 0)`, and state `n_states - 1` corresponds to `(grid_size-1, grid_size-1)`.

Sources: [irl/mdp/gridworld.py:86-104]()

---

## `transition_probability` Array

Both environments precompute `transition_probability` as a 3D NumPy array in their `__init__` methods. The array has shape `(n_states, n_actions, n_states)` where `transition_probability[si, a, sk]` gives the probability of transitioning from state `si` to state `sk` when action `a` is taken.

This array is fully dense in memory and is built by calling `_transition_probability(i, j, k)` for every `(i, j, k)` triple. For a grid of size `n`, this means `n² × n_actions × n²` evaluations at construction time.

```mermaid
flowchart TD
    subgraph "Gridworld.__init__"
        A["self._transition_probability(i, j, k)\nfor all i, j, k"]
        B["np.array([[[...]]])\nshape: (n_states, n_actions, n_states)"]
        A --> B
        B --> C["self.transition_probability"]
    end

    subgraph "Objectworld.__init__"
        D["super().__init__(grid_size, wind, discount)\ncalls Gridworld.__init__"]
        E["self.transition_probability\noverwritten with same shape\nusing inherited _transition_probability"]
        D --> E
    end
```

> `Objectworld` re-runs the same precomputation after calling `super().__init__()` because it adds a fifth action `(0, 0)` (stay in place) that `Gridworld` does not have, changing `n_actions` from 4 to 5.

Sources: [irl/mdp/gridworld.py:31-36](), [irl/mdp/objectworld.py:56-83]()

---

## Feature Matrix

The `feature_matrix()` method is what distinguishes the two environments most visibly for IRL purposes.

| Environment | `feature_matrix()` parameter | Feature vector length | Encoding |
|---|---|---|---|
| `Gridworld` | `feature_map="ident"` | `n_states` | One-hot identity |
| `Gridworld` | `feature_map="coord"` | `grid_size` | Coordinate indicator |
| `Gridworld` | `feature_map="proxi"` | `n_states` | Manhattan distance to each cell |
| `Objectworld` | `discrete=True` | `2 * n_colours * grid_size` | Distance-band indicator |
| `Objectworld` | `discrete=False` | `2 * n_colours` | Raw Euclidean distances |

The `feature_matrix` method in both cases is just a stack of `feature_vector(i)` calls for all states.

Sources: [irl/mdp/gridworld.py:42-84](), [irl/mdp/objectworld.py:85-158]()

---

## Action Spaces

The two environments differ in their action sets:

| Environment | Actions | `n_actions` |
|---|---|---|
| `Gridworld` | `(1,0), (0,1), (-1,0), (0,-1)` | 4 |
| `Objectworld` | `(1,0), (0,1), (-1,0), (0,-1), (0,0)` | 5 |

`Objectworld` adds a stay-in-place action `(0, 0)`. This is set in `Objectworld.__init__` after calling `super().__init__()`, which means it also overrides the `transition_probability` precomputed by `Gridworld.__init__`.

Sources: [irl/mdp/gridworld.py:24-25](), [irl/mdp/objectworld.py:58-59]()

---

## `optimal_policy` and Trajectory Generation

A key design difference between the two environments is that `Gridworld` provides a built-in `optimal_policy`, while `Objectworld` raises `NotImplementedError` for both `optimal_policy` and `optimal_policy_deterministic`.

This means:
- Examples using `Gridworld` can call `env.optimal_policy` directly to generate expert trajectories.
- Examples using `Objectworld` must call `value_iteration.find_policy` explicitly with the ground-truth reward before generating trajectories.

`generate_trajectories` in `Objectworld` always sets `random_start=True` (it passes `True` as the final argument to the inherited `Gridworld.generate_trajectories`). `Gridworld.generate_trajectories` defaults to `random_start=False`, starting all trajectories from `(0, 0)`.

Sources: [irl/mdp/gridworld.py:213-291](), [irl/mdp/objectworld.py:189-205]()

---

## Further Reading

- [Gridworld](#3.1) — detailed documentation on wind stochasticity, feature maps, and reward structure
- [Objectworld](#3.2) — detailed documentation on `OWObject`, object placement, proximity-based reward, and discrete vs continuous features
- [Value Iteration](#4) — documents `find_policy`, which is needed to produce a policy for `Objectworld`
- [IRL Algorithms](#2) — documents how `transition_probability` and `feature_matrix` are consumed

---

