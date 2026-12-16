<!-- source: DeepWiki mcp.deepwiki.com · repo MatthewJA/Inverse-Reinforcement-Learning · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [irl/__init__.py](irl/__init__.py)
- [irl/mdp/__init__.py](irl/mdp/__init__.py)

</details>



This page describes the structure and purpose of the `Inverse-Reinforcement-Learning` repository. It covers the top-level module layout, the three IRL algorithm implementations, the two MDP environments, and the shared data pipeline that connects them. For definitions of terms like *trajectory*, *state visitation frequency*, and *discount factor*, see [Key Concepts](#1.1). For algorithm-specific details, see [IRL Algorithms](#2). For environment-specific details, see [MDP Environments](#3).

---

## What This Repository Does

The repository implements three **Inverse Reinforcement Learning (IRL)** algorithms and two **Markov Decision Process (MDP)** environments for benchmarking them. Given a set of expert trajectories (observed state-action sequences), each IRL algorithm recovers a reward function that would make those trajectories near-optimal.

The implementations follow three published algorithms:

| Algorithm | Source | Module |
|---|---|---|
| Linear Programming IRL (small state space) | Ng & Russell, 2000 | `irl/linear_irl.py` |
| Linear Programming IRL (large state space) | Ng & Russell, 2000 | `irl/linear_irl.py` |
| Maximum Entropy IRL | Ziebart et al., 2008 | `irl/maxent.py` |
| Deep Maximum Entropy IRL | Wulfmeier et al., 2015 | `irl/deep_maxent.py` |

Two MDP environments provide training and evaluation domains:

| Environment | Source | Module |
|---|---|---|
| Gridworld | Sutton, 1998 | `irl/mdp/gridworld.py` |
| Objectworld | Levine et al., 2011 | `irl/mdp/objectworld.py` |

Sources: [README.md:1-23]()

---

## Dependencies

| Library | Role |
|---|---|
| NumPy | Array operations throughout all modules |
| SciPy | Utility functions |
| cvxopt | LP solver used by `linear_irl.py` |
| Theano | Symbolic computation graph and GPU support in `deep_maxent.py` |
| Matplotlib | Reward heatmap visualization in example scripts |

Sources: [README.md:28-34]()

---

## Module Layout

**Module and file hierarchy:**

```mermaid
graph TD
    root["Inverse-Reinforcement-Learning/"]
    irl_pkg["irl/ (Python package)"]
    mdp_pkg["irl/mdp/ (sub-package)"]

    root --> irl_pkg
    root --> examples_dir["examples/"]

    irl_pkg --> linear_irl_file["linear_irl.py"]
    irl_pkg --> maxent_file["maxent.py"]
    irl_pkg --> deep_maxent_file["deep_maxent.py"]
    irl_pkg --> value_iteration_file["value_iteration.py"]
    irl_pkg --> mdp_pkg

    mdp_pkg --> gridworld_file["gridworld.py\nclass Gridworld"]
    mdp_pkg --> objectworld_file["objectworld.py\nclass Objectworld, OWObject"]

    examples_dir --> lp_gw["lp_gridworld.py"]
    examples_dir --> lp_large_gw["lp_large_gridworld.py"]
    examples_dir --> me_gw["maxent_gridworld.py"]
    examples_dir --> me_ow["maxent_objectworld.py"]
    examples_dir --> dme_ow["deep_maxent_objectworld.py"]
    examples_dir --> exp["experiments.py"]
```

Sources: [README.md:39-136](), [irl/__init__.py:1-1](), [irl/mdp/__init__.py:1-1]()

---

## Core Modules

### IRL Algorithms

All three algorithm modules expose an `irl(...)` function that returns a reward vector of shape `(n_states,)`.

**Function signatures and required inputs by algorithm:**

```mermaid
graph LR
    subgraph "Shared Inputs"
        tp["transition_probability\n(n_states × n_actions × n_states)"]
        fm["feature_matrix\n(n_states × n_features)"]
        traj["trajectories\n(T × L × 2)"]
        pol["policy\n(n_states → action)"]
    end

    subgraph "irl/linear_irl.py"
        lirl["irl(n_states, n_actions,\ntransition_probability,\npolicy, discount, Rmax, l1)"]
        large_lirl["large_inverseRL(value,\ntransition_probability,\nfeature_matrix,\nn_states, n_actions, policy)"]
    end

    subgraph "irl/maxent.py"
        me["irl(feature_matrix, n_actions,\ndiscount, transition_probability,\ntrajectories, epochs, learning_rate)"]
    end

    subgraph "irl/deep_maxent.py"
        dme["irl(structure, feature_matrix,\nn_actions, discount,\ntransition_probability, trajectories,\nepochs, learning_rate,\ninitialisation, l1, l2)"]
    end

    tp --> lirl
    tp --> large_lirl
    tp --> me
    tp --> dme
    fm --> large_lirl
    fm --> me
    fm --> dme
    traj --> me
    traj --> dme
    pol --> lirl
    pol --> large_lirl
```

Sources: [README.md:39-78]()

### Value Iteration

`irl/value_iteration.py` provides three functions used internally by the IRL algorithms and by example scripts to derive policies:

| Function | Purpose |
|---|---|
| `value(policy, n_states, transition_probabilities, reward, discount, threshold)` | Evaluate a fixed policy |
| `optimal_value(n_states, n_actions, transition_probabilities, reward, discount, threshold)` | Compute the optimal value function |
| `find_policy(n_states, n_actions, transition_probabilities, reward, discount, threshold, v, stochastic)` | Derive a stochastic or deterministic policy |

Sources: [README.md:71-78]()

### MDP Environments

Both environments share a common interface consumed by all IRL algorithms. `Objectworld` inherits grid mechanics from `Gridworld`.

**Shared interface and per-class extensions:**

```mermaid
graph TD
    subgraph "Shared Interface (both classes)"
        s1["n_states: int"]
        s2["n_actions: int"]
        s3["discount: float"]
        s4["transition_probability: ndarray\n(n_states, n_actions, n_states)"]
        s5["feature_matrix() → ndarray"]
        s6["feature_vector(i) → ndarray"]
        s7["generate_trajectories(n, length, policy) → ndarray"]
        s8["reward(state_int) → float"]
        s9["int_to_point(i) / point_to_int(p)"]
    end

    subgraph "irl/mdp/gridworld.py — class Gridworld"
        g1["feature_map: 'ident' | 'coord' | 'proxi'"]
        g2["wind: float (random action probability)"]
        g3["optimal_policy(state_int)"]
        g4["optimal_policy_deterministic(state_int)"]
        g5["average_reward(n_traj, length, policy)"]
    end

    subgraph "irl/mdp/objectworld.py — class Objectworld, OWObject"
        o1["OWObject(inner_colour, outer_colour)"]
        o2["objects: dict[tuple → OWObject]"]
        o3["n_objects, n_colours"]
        o4["discrete: bool (feature encoding mode)"]
        o5["optimal_policy → NotImplementedError"]
    end

    Gridworld --> s1
    Objectworld --> s1
    Gridworld --> g1
    Objectworld --> o1
    Objectworld -->|"inherits _transition_probability\nand grid mechanics"| Gridworld
```

Sources: [README.md:82-136]()

---

## Data Pipeline

The following diagram traces data from environment construction to a recovered reward vector, using the MaxEnt IRL pipeline as a representative example:

**End-to-end data flow (MaxEnt IRL example):**

```mermaid
flowchart TD
    cfg["Configuration\ngrid_size, wind, discount,\nn_trajectories, epochs, learning_rate"]

    cfg --> gw["Gridworld(grid_size, wind, discount)\nor Objectworld(grid_size, n_objects,\nn_colours, wind, discount)"]

    gw -->|"precomputed at __init__"| tp["transition_probability\n(n_states, n_actions, n_states)"]
    gw -->|"feature_matrix()"| fm["feature_matrix\n(n_states, n_features)"]
    gw -->|"reward(s) for each s"| gr["ground_r (evaluation only)"]
    gw -->|"optimal_policy or find_policy"| pol["policy"]

    pol --> gt["generate_trajectories(n, length, policy)"]
    gt --> traj["trajectories\n(T × L × 2)"]

    traj --> irl_call["maxent.irl(\n  feature_matrix,\n  n_actions, discount,\n  transition_probability,\n  trajectories, epochs,\n  learning_rate\n)"]
    fm --> irl_call
    tp --> irl_call

    irl_call --> r["recovered reward\n(n_states,)"]

    gr -->|"comparison only"| viz["matplotlib pcolor heatmap"]
    r --> viz
```

Sources: [README.md:39-78](), [README.md:82-136]()

---

## Algorithm Selection Guide

| Situation | Recommended Algorithm | Module |
|---|---|---|
| Small state space, known policy | LP IRL (`irl`) | `irl/linear_irl.py` |
| Large state space with feature representation | LP IRL (`large_inverseRL`) | `irl/linear_irl.py` |
| Medium state space, gradient-based reward recovery | Maximum Entropy IRL | `irl/maxent.py` |
| Large state space, non-linear reward, GPU available | Deep Maximum Entropy IRL | `irl/deep_maxent.py` |

For detailed documentation of each algorithm, see [IRL Algorithms](#2). For environment setup, see [MDP Environments](#3). For runnable examples, see [Examples](#5).

Sources: [README.md:18-34]()

---

