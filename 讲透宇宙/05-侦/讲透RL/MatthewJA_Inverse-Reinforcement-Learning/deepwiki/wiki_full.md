# Page: Overview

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

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [irl/maxent.py](irl/maxent.py)
- [irl/value_iteration.py](irl/value_iteration.py)

</details>



This page is a reference glossary for the terminology used throughout this codebase. Definitions here are grounded in the specific data structures and conventions that the code uses. For information about how these concepts are used in the IRL algorithms, see [IRL Algorithms](#2). For how the MDP environments produce these data structures, see [MDP Environments](#3).

---

## Markov Decision Process (MDP)

An MDP is a formal model of sequential decision-making. This codebase represents MDPs as Python classes. Both environment classes expose the same core set of attributes.

| Concept | Code Attribute | Type | Description |
|---|---|---|---|
| State space size | `n_states` | `int` | Total number of discrete states. For a gridworld of size `g`, this is `g * g`. |
| Action space size | `n_actions` | `int` | Total number of discrete actions. |
| Discount factor | `discount` | `float` | Weighting of future vs. immediate rewards, typically denoted γ. |
| Transition model | `transition_probability` | `ndarray` `(n_states, n_actions, n_states)` | `[si, a, sk]` = P(sk \| si, a). |
| Reward function | `reward(state_int)` | `float` | Scalar reward for occupying a given state. |

**MDP Implementations:**

| Class | File | Notes |
|---|---|---|
| `Gridworld` | [irl/mdp/gridworld.py]() | Grid navigation with optional wind stochasticity. |
| `Objectworld` | [irl/mdp/objectworld.py]() | Inherits grid mechanics from `Gridworld`; proximity-based reward. |

Sources: [README.md:84-135](), [irl/value_iteration.py:1-12]()

---

## Transition Probability Tensor

The transition probability tensor is a 3-dimensional NumPy array that completely describes the dynamics of an MDP.

```
transition_probability[si, a, sk] = P(next_state=sk | state=si, action=a)
```

- **Shape:** `(n_states, n_actions, n_states)`
- **Access:** `transition_probability[si, a, sk]`
- Each slice `transition_probability[si, a, :]` is a probability distribution over next states and sums to 1.

Both `Gridworld` and `Objectworld` precompute this array during `__init__` and store it as the instance attribute `transition_probability`. All three IRL algorithms accept it as a required input.

**Diagram: Tensor Indexing Convention**

```mermaid
graph LR
    si["si\n(current state index)"] --> tp["transition_probability[si, a, sk]"]
    a["a\n(action index)"] --> tp
    sk["sk\n(next state index)"] --> tp
    tp --> prob["float in [0.0, 1.0]\nP(sk | si, a)"]
```

Sources: [README.md:95-96](), [irl/value_iteration.py:30-34](), [irl/maxent.py:136-140]()

---

## Policy

A policy maps each state to an action (or a distribution over actions).

| Variant | Shape | Description |
|---|---|---|
| Deterministic | `(n_states,)` | Each element is an action index. |
| Stochastic | `(n_states, n_actions)` | Each row is a probability distribution over actions; `policy[s, a]` = P(a \| s). |

`value_iteration.find_policy` returns a stochastic policy by default (`stochastic=True`), where each row is computed via a softmax over Q-values [irl/value_iteration.py:94-103]().

The `Gridworld` class provides `optimal_policy(state_int)` and `optimal_policy_deterministic(state_int)` as convenience methods. `Objectworld` raises `NotImplementedError` for `optimal_policy`, so callers use `value_iteration.find_policy` explicitly.

Sources: [irl/value_iteration.py:72-111](), [README.md:103-104]()

---

## Value Function

The value function V(s) estimates the expected cumulative discounted reward starting from state s under a given policy.

- **Policy evaluation:** `value_iteration.value(policy, ...)` → `ndarray (n_states,)` [irl/value_iteration.py:10-37]()
- **Optimal value:** `value_iteration.optimal_value(...)` → `ndarray (n_states,)` [irl/value_iteration.py:39-70]()

Both functions converge iteratively using the Bellman equations, stopping when the maximum per-state change falls below `threshold` (default `1e-2`).

The Q-function Q(s, a) is an intermediate quantity representing the value of taking action a in state s, then following the policy:

```
Q[i, j] = sum over k: transition_probability[i, j, k] * (reward[k] + discount * V[k])
```

This is computed inside `find_policy` [irl/value_iteration.py:96-102]() and inside `maxent.find_policy` [irl/maxent.py:196-201]().

Sources: [irl/value_iteration.py:10-111](), [irl/maxent.py:196-206]()

---

## Discount Factor

The discount factor γ (`discount`) is a float in `[0, 1)` that down-weights rewards received further in the future.

- Used in the Bellman update: `V[s] = reward[s] + discount * sum(T[s,a,k] * V[k])`
- Passed as a constructor argument to both MDP classes and as an argument to all IRL functions.
- A value close to 1 makes the agent care about long-term reward; close to 0 makes it myopic.

Sources: [irl/value_iteration.py:30-34](), [README.md:94]()

---

## Feature Matrix

The feature matrix encodes each state as a fixed-length feature vector. It is the primary way state information is communicated to IRL algorithms (which never see raw grid coordinates directly).

- **Shape:** `(n_states, n_features)`
- **Row i:** the feature vector for state i.
- Produced by calling `feature_matrix()` on an MDP object.

| MDP | Feature options | `n_features` |
|---|---|---|
| `Gridworld` | `'ident'` (one-hot), `'coord'` (x/y), `'proxi'` (proximity to goal) | Varies by `feature_map` |
| `Objectworld` | `discrete=True` (distance bands) or `discrete=False` (continuous distances) | `2 * n_colours` |

In Maximum Entropy IRL, the reward is approximated as a linear combination of features: `r = feature_matrix @ alpha` [irl/maxent.py:48]().

In Deep Maximum Entropy IRL, the feature matrix is fed as input to a neural network, and the network outputs the reward vector.

Sources: [irl/maxent.py:15-55](), [README.md:96-130]()

---

## Trajectories

Trajectories are recorded sequences of (state, action) pairs produced by an agent following a policy in an MDP. They are the "demonstrations" that IRL algorithms learn from.

- **Shape:** `(T, L, 2)` — T trajectories, each of length L, each step a `[state_int, action_int]` pair.
- Produced by `generate_trajectories(n_trajectories, trajectory_length, policy)` on either MDP class.
- The `[..., 0]` slice selects all state indices; the `[..., 1]` slice selects all action indices.

```mermaid
graph TD
    subgraph "trajectories ndarray (T x L x 2)"
        T0["trajectories[0]\nTrajectory 0\nshape (L, 2)"]
        T1["trajectories[1]\nTrajectory 1\nshape (L, 2)"]
        Tn["trajectories[T-1]\nTrajectory T-1\nshape (L, 2)"]
    end
    T0 --> step0["trajectories[0, 0]\n= [state_int, action_int]"]
    T0 --> step1["trajectories[0, 1]\n= [state_int, action_int]"]
    T0 --> stepL["trajectories[0, L-1]\n= [state_int, action_int]"]
```

Sources: [irl/maxent.py:22-33](), [irl/maxent.py:57-76](), [README.md:105]()

---

## State Visitation Frequency (SVF)

The state visitation frequency (SVF) is a vector counting how often each state is visited across trajectories, normalized per trajectory.

- **Shape:** `(n_states,)`
- **Element i:** average number of times state i was visited per trajectory.

Two kinds of SVF appear in the code:

| Kind | Function | Source | Description |
|---|---|---|---|
| Empirical SVF | `maxent.find_svf` | Trajectories (observed) | Counts actual state visits from demonstration data. |
| Expected SVF | `maxent.find_expected_svf` | Policy + transition model | Forward pass: computes expected visitation under a given policy. |

The MaxEnt IRL gradient is `feature_expectations - feature_matrix.T @ expected_svf` [irl/maxent.py:51](), which drives the recovered reward toward matching the demonstrated SVF.

**Diagram: SVF in the MaxEnt IRL Gradient Loop**

```mermaid
flowchart TD
    alpha["alpha\nreward weight vector\nshape (n_features,)"]
    FM["feature_matrix\nshape (n_states, n_features)"]
    r["r = feature_matrix @ alpha\nshape (n_states,)"]
    FE["feature_expectations\nfind_feature_expectations\nshape (n_features,)"]
    ESVF["expected_svf\nfind_expected_svf\nshape (n_states,)"]
    grad["grad = feature_expectations\n- feature_matrix.T @ expected_svf"]
    update["alpha += learning_rate * grad"]

    alpha --> r
    FM --> r
    r --> ESVF
    FM --> FE
    FE --> grad
    ESVF --> grad
    FM --> grad
    grad --> update
    update --> alpha
```

Sources: [irl/maxent.py:42-53](), [irl/maxent.py:57-76](), [irl/maxent.py:102-142]()

---

## Feature Expectations

Feature expectations are the empirical mean feature vector over all state visits across all demonstrated trajectories.

- **Shape:** `(n_features,)`
- Computed by `maxent.find_feature_expectations(feature_matrix, trajectories)` [irl/maxent.py:78-100]()
- Equivalent to: `average over all (trajectory, step) pairs of feature_matrix[state]`

This is the "target" the MaxEnt gradient descent tries to match. When the expected SVF-weighted feature matrix equals the feature expectations, the algorithm has converged.

Sources: [irl/maxent.py:78-100](), [README.md:56]()

---

## Inverse Reinforcement Learning (IRL)

IRL is the problem of recovering a reward function from observed agent behavior (trajectories), assuming the agent acts (near-)optimally under that reward.

The codebase implements three algorithms, all sharing the same high-level interface:

**Diagram: Common IRL Function Interface**

```mermaid
graph LR
    subgraph "Inputs"
        tp["transition_probability\n(n_states, n_actions, n_states)"]
        fm["feature_matrix\n(n_states, n_features)"]
        traj["trajectories\n(T, L, 2)"]
        disc["discount\nfloat"]
    end

    subgraph "IRL Functions"
        lirl["linear_irl.irl\nirl/linear_irl.py"]
        large["linear_irl.large_irl\nirl/linear_irl.py"]
        me["maxent.irl\nirl/maxent.py"]
        dme["deep_maxent.irl\nirl/deep_maxent.py"]
    end

    subgraph "Output"
        r["reward vector\n(n_states,)"]
    end

    tp --> lirl
    tp --> large
    tp --> me
    tp --> dme
    fm --> large
    fm --> me
    fm --> dme
    traj --> me
    traj --> dme
    disc --> me
    disc --> dme

    lirl --> r
    large --> r
    me --> r
    dme --> r
```

| Algorithm | File | Key input not shared | Approach |
|---|---|---|---|
| `linear_irl.irl` | [irl/linear_irl.py]() | `policy` (deterministic) | LP over per-state reward bounds |
| `linear_irl.large_irl` | [irl/linear_irl.py]() | `policy`, `feature_matrix` | LP over reward weight vector |
| `maxent.irl` | [irl/maxent.py]() | `trajectories`, `epochs`, `learning_rate` | Gradient descent on feature weights α |
| `deep_maxent.irl` | [irl/deep_maxent.py]() | `trajectories`, `structure`, `l1`, `l2` | Neural network reward with AdaGrad |

All algorithms output a reward vector of shape `(n_states,)`. This output is never the ground-truth reward; it is a reward that, if optimized, would produce behavior similar to the demonstrations.

Sources: [README.md:39-78](), [irl/maxent.py:15-55]()

---

## Expected Value Difference (EVD)

The Expected Value Difference is the primary evaluation metric used in `experiments.py` to assess the quality of a recovered reward function.

```
EVD = E[V*(s0)] - E[V_recovered(s0)]
```

where `V*` is the optimal value under the true reward, and `V_recovered` is the value obtained by following the policy derived from the recovered reward — both evaluated under the **true** reward.

- Implemented in `maxent.expected_value_difference` [irl/maxent.py:208-235]()
- A lower EVD means the recovered reward produces more similar behavior to the optimal policy.
- `p_start_state` is a probability vector over initial states, used to compute the expectation.

Sources: [irl/maxent.py:208-235](), [README.md:58]()

---

# Page: IRL Algorithms

# IRL Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [irl/deep_maxent.py](irl/deep_maxent.py)
- [irl/linear_irl.py](irl/linear_irl.py)
- [irl/maxent.py](irl/maxent.py)

</details>



This page covers the three IRL algorithm implementations in the `irl/` package: Linear Programming IRL ([`irl/linear_irl.py`](irl/linear_irl.py)), Maximum Entropy IRL ([`irl/maxent.py`](irl/maxent.py)), and Deep Maximum Entropy IRL ([`irl/deep_maxent.py`](irl/deep_maxent.py)). It describes what each algorithm does, what inputs they require, and when to use each one. For detailed per-algorithm documentation, see [Maximum Entropy IRL](#2.1), [Deep Maximum Entropy IRL](#2.2), and [Linear Programming IRL](#2.3). For the MDP environments that produce the inputs consumed here, see [MDP Environments](#3). For the value iteration utilities used internally, see [Value Iteration](#4).

---

## Common Interface

All three algorithms take overlapping sets of inputs drawn from the MDP environment and return a single `reward` vector of shape `(n_states,)`. The table below shows which inputs each algorithm requires.

| Input | Shape | `linear_irl.irl` | `linear_irl.large_irl` | `maxent.irl` | `deep_maxent.irl` |
|---|---|:---:|:---:|:---:|:---:|
| `n_states` | scalar | ✓ | ✓ | (via matrix) | (via matrix) |
| `n_actions` | scalar | ✓ | ✓ | ✓ | ✓ |
| `transition_probability` | `(N, A, N)` | ✓ | ✓ | ✓ | ✓ |
| `discount` | scalar | ✓ | — | ✓ | ✓ |
| `policy` | `(N,)` | ✓ | ✓ | — | — |
| `feature_matrix` | `(N, D)` | — | ✓ | ✓ | ✓ |
| `trajectories` | `(T, L, 2)` | — | — | ✓ | ✓ |
| `epochs` / `learning_rate` | scalars | — | — | ✓ | ✓ |
| `structure` (network shape) | tuple | — | — | — | ✓ |
| `Rmax`, `l1` | scalars | ✓ | — | — | — |
| `l1`, `l2` (regularization) | scalars | — | — | — | ✓ |
| **Output `reward`** | `(N,)` | ✓ | ✓ | ✓ | ✓ |

Sources: [irl/linear_irl.py:13-98](), [irl/maxent.py:15-55](), [irl/deep_maxent.py:189-318]()

---

## Algorithm Comparison

**Diagram: Algorithm selection and tradeoffs**

```mermaid
flowchart TD
    Q1["Do you have\nexpert trajectories?"]
    Q2["Is the state space large\nor do you want a\nneural network reward?"]
    Q3["Do you want a\nneural network reward?"]

    A_lp["linear_irl.irl\n(small LP)"]
    A_large["linear_irl.large_irl\n(feature-weight LP)"]
    A_me["maxent.irl\n(gradient descent,\nlinear reward)"]
    A_dme["deep_maxent.irl\n(AdaGrad,\nneural network reward)"]

    Q1 -- "No (policy known)" --> Q2
    Q1 -- "Yes (trajectories known)" --> Q3

    Q2 -- "No (small space)" --> A_lp
    Q2 -- "Yes (large space)" --> A_large

    Q3 -- "No" --> A_me
    Q3 -- "Yes" --> A_dme
```

Sources: [README.md:39-67](), [irl/linear_irl.py:1-10](), [irl/maxent.py:1-10](), [irl/deep_maxent.py:1-10]()

---

| Algorithm | Module | Entry point | Paper | Optimizer | Reward parameterization |
|---|---|---|---|---|---|
| LP IRL (small) | `irl/linear_irl.py` | `irl()` | Ng & Russell, 2000 | cvxopt LP | Direct per-state reward `R(s)` |
| LP IRL (large) | `irl/linear_irl.py` | `large_irl()` | Ng & Russell, 2000 | cvxopt LP | Linear combination `φ(s)ᵀα` |
| MaxEnt IRL | `irl/maxent.py` | `irl()` | Ziebart et al., 2008 | Gradient descent | Linear combination `φ(s)ᵀα` |
| Deep MaxEnt IRL | `irl/deep_maxent.py` | `irl()` | Wulfmeier et al., 2015 | AdaGrad | Neural network `f(φ(s); W, b)` |

Sources: [README.md:18-23](), [irl/linear_irl.py:13-14](), [irl/linear_irl.py:135-136](), [irl/maxent.py:15-16](), [irl/deep_maxent.py:189-191]()

---

## Module and Function Map

**Diagram: IRL module contents and their relationships**

```mermaid
graph TD
    subgraph "irl/linear_irl.py"
        lirl["irl(n_states, n_actions,\ntransition_probability, policy,\ndiscount, Rmax, l1)"]
        large_irl["large_irl(value,\ntransition_probability,\nfeature_matrix, n_states,\nn_actions, policy)"]
        v_tensor["v_tensor(value, transition_probability,\nfeature_dimension, n_states,\nn_actions, policy)"]
        T_helper["T(a, s) [inner helper]"]
        lirl --> T_helper
        large_irl --> v_tensor
    end

    subgraph "irl/maxent.py"
        me_irl["irl(feature_matrix, n_actions,\ndiscount, transition_probability,\ntrajectories, epochs, learning_rate)"]
        find_svf_me["find_svf(n_states, trajectories)"]
        find_feat_exp["find_feature_expectations\n(feature_matrix, trajectories)"]
        find_exp_svf_me["find_expected_svf(n_states, r,\nn_actions, discount,\ntransition_probability, trajectories)"]
        find_policy_me["find_policy(n_states, r,\nn_actions, discount,\ntransition_probability)"]
        evd["expected_value_difference(...)"]
        softmax_fn["softmax(x1, x2)"]
        me_irl --> find_feat_exp
        me_irl --> find_exp_svf_me
        find_exp_svf_me --> find_policy_me
        find_policy_me --> softmax_fn
        evd --> find_policy_me
    end

    subgraph "irl/deep_maxent.py"
        dme_irl["irl(structure, feature_matrix,\nn_actions, discount,\ntransition_probability,\ntrajectories, epochs, learning_rate,\ninitialisation, l1, l2)"]
        find_svf_dme["find_svf(n_states, trajectories)"]
        find_exp_svf_dme["find_expected_svf(n_states, r,\nn_actions, discount,\ntransition_probability, trajectories)"]
        find_policy_dme["find_policy(n_states, n_actions,\ntransition_probabilities,\nreward, discount, threshold, v)"]
        opt_val_dme["optimal_value(n_states, n_actions,\ntransition_probabilities,\nreward, discount, threshold)"]
        dme_irl --> find_svf_dme
        dme_irl --> find_exp_svf_dme
        find_exp_svf_dme --> find_policy_dme
        find_policy_dme --> opt_val_dme
    end

    subgraph "irl/value_iteration.py"
        vi_find_policy["find_policy(...)"]
        vi_opt_val["optimal_value(...)"]
        vi_value["value(...)"]
    end

    find_exp_svf_me --> vi_find_policy
    evd --> vi_find_policy
    evd --> vi_value
    large_irl -.->|"caller provides value\nfrom value_iteration"| vi_opt_val
```

Sources: [irl/linear_irl.py:13-229](), [irl/maxent.py:15-235](), [irl/deep_maxent.py:21-318]()

---

## Input Data Formats

### `transition_probability`

A NumPy array of shape `(n_states, n_actions, n_states)`. The element at index `[si, a, sk]` is the probability of transitioning from state `si` to state `sk` when action `a` is taken. This is precomputed by the MDP environment and stored as an instance attribute.

> **Note:** `linear_irl.irl` internally transposes this to `(n_actions, n_states, n_states)` for its LP formulation. See [irl/linear_irl.py:35]().

### `feature_matrix`

A NumPy array of shape `(n_states, n_features)`. Row `i` is the feature vector for state `i`. In `maxent.irl` and `deep_maxent.irl`, the reward function is expressed as a function of these features. Obtained by calling `feature_matrix()` on the MDP object.

### `trajectories`

A NumPy array of shape `(T, L, 2)` where `T` is the number of trajectories, `L` is trajectory length, and the last dimension holds `[state_int, action_int]` pairs. Used by MaxEnt and Deep MaxEnt to compute empirical state visitation frequencies and feature expectations. Obtained by calling `generate_trajectories()` on the MDP object.

### `policy`

A vector of shape `(n_states,)` mapping each state integer to an action integer. Used by LP IRL (both variants) as the demonstrated optimal policy. Not needed by MaxEnt or Deep MaxEnt, which infer policy information from trajectories.

Sources: [irl/maxent.py:15-55](), [irl/linear_irl.py:13-50](), [irl/deep_maxent.py:189-220]()

---

## Data Flow

**Diagram: Common data pipeline from MDP to recovered reward**

```mermaid
flowchart LR
    subgraph "MDP Environment"
        TP["transition_probability\nndarray (N, A, N)"]
        FM["feature_matrix()\nndarray (N, D)"]
        GT["generate_trajectories()\nndarray (T, L, 2)"]
        POL["policy\nndarray (N,)"]
    end

    subgraph "IRL Algorithms"
        LP["linear_irl.irl\n(uses policy + TP)"]
        LLP["linear_irl.large_irl\n(uses policy + TP + FM + value)"]
        ME["maxent.irl\n(uses FM + TP + trajectories)"]
        DME["deep_maxent.irl\n(uses FM + TP + trajectories + structure)"]
    end

    subgraph "Output"
        R["reward\nndarray (N,)"]
    end

    TP --> LP
    TP --> LLP
    TP --> ME
    TP --> DME

    FM --> LLP
    FM --> ME
    FM --> DME

    GT --> ME
    GT --> DME

    POL --> LP
    POL --> LLP

    LP --> R
    LLP --> R
    ME --> R
    DME --> R
```

Sources: [irl/linear_irl.py:13-98](), [irl/linear_irl.py:135-229](), [irl/maxent.py:15-55](), [irl/deep_maxent.py:189-318]()

---

## Algorithm Summaries

### `linear_irl.irl` — Small State Space LP

[irl/linear_irl.py:13-98]()

Solves an LP directly over per-state reward values `R(s)`. Requires a known policy. Uses the inner helper `T(a, s)` ([irl/linear_irl.py:37-45]()) which encodes the Bellman advantage constraint: under the optimal policy, the policy action must yield at least as much value as any alternative action. The LP solution vector's first `n_states` components are the returned reward. Uses `cvxopt.solvers.lp`.

Key parameters:
- `Rmax`: bounds the reward magnitude `|R(s)| ≤ Rmax`
- `l1`: L1 penalty on reward magnitudes (promotes sparse rewards)

### `linear_irl.large_irl` — Large State Space LP

[irl/linear_irl.py:135-229]()

Solves an LP over feature weight vector `α` of shape `(D,)`, where `D` is the feature dimension. Reward is recovered as `feature_matrix @ (-α)`. Requires a pre-computed `value` matrix of shape `(D, n_states)` — one value function per feature dimension — which the caller must supply (typically computed via `value_iteration.optimal_value` in a loop over features). Uses the `v_tensor` helper ([irl/linear_irl.py:100-133]()) to build the constraint structure.

### `maxent.irl` — Maximum Entropy IRL

[irl/maxent.py:15-55]()

Implements Ziebart et al. 2008. Initializes a random weight vector `alpha` of shape `(d_states,)`, then runs gradient descent for `epochs` steps. Each step:
1. Computes `r = feature_matrix @ alpha`
2. Calls `find_expected_svf` to get expected state visitation under current reward
3. Computes gradient as `feature_expectations - feature_matrix.T @ expected_svf`
4. Updates `alpha += learning_rate * grad`

Returns `feature_matrix @ alpha`. Relies on `value_iteration.find_policy` internally via `find_expected_svf`.

### `deep_maxent.irl` — Deep Maximum Entropy IRL

[irl/deep_maxent.py:189-318]()

Parameterizes the reward function as a neural network (sigmoid activations) whose inputs are the `feature_matrix` rows. Network structure is specified by the `structure` tuple (e.g. `(d_states, 3, 3, 1)`). Optimization uses AdaGrad over `epochs` steps, with L1 and L2 regularization on network weights. All computation is symbolic (Theano), enabling GPU execution. Returns the per-state reward vector evaluated on the final network weights.

---

## Evaluation: `expected_value_difference`

[irl/maxent.py:208-235]()

The `expected_value_difference` function in `maxent.py` is a quality metric for a recovered reward. It computes:

```
EVD = V*(s0; true_reward) - V(π_recovered; s0; true_reward)
```

where `V*(s0; true_reward)` is the optimal value under the true reward, and `V(π_recovered; s0; true_reward)` is the value achieved by the policy derived from the recovered reward — both evaluated on the true reward and weighted by the start-state distribution `p_start_state`. A lower EVD indicates a better recovered reward. This metric is used in the experiments script; see [Experiments](#5.5).

Sources: [irl/maxent.py:208-235]()

---

# Page: Maximum Entropy IRL

# Maximum Entropy IRL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [irl/maxent.py](irl/maxent.py)
- [irl/value_iteration.py](irl/value_iteration.py)

</details>



This page documents the implementation of Maximum Entropy IRL in [irl/maxent.py](). It covers the main `irl()` entry point, every supporting function, and the gradient descent loop structure following Ziebart et al. (2008). For background on the shared MDP interface and inputs these functions consume, see [MDP Environments](#3). For the neural-network variant of this algorithm, see [Deep Maximum Entropy IRL](#2.2). For definitions of terms such as *state visitation frequency*, *feature matrix*, and *discount factor*, see [Key Concepts](#1.1).

---

## Algorithm Overview

Maximum Entropy IRL recovers a reward function **R** by finding a linear combination of state features whose induced policy matches the empirical state visitation frequencies observed in a set of expert trajectories. The objective is to maximize the entropy of the trajectory distribution subject to feature expectation constraints — this yields a reward that makes observed trajectories exponentially more likely than all alternatives.

The implementation represents the reward as:

```
R(s) = φ(s) · α
```

where `φ(s)` is the feature vector for state `s` (a row of the `feature_matrix`) and `α` is a weight vector learned by gradient descent.

**Gradient update at each epoch:**

```
α ← α + lr × (φ̃ - Φᵀ · D)
```

| Symbol | Meaning | Computed by |
|--------|---------|-------------|
| `φ̃` | Empirical feature expectations from trajectories | `find_feature_expectations` |
| `Φ` | Feature matrix, shape `(N, D)` | MDP environment |
| `D` | Expected state visitation frequencies under current policy | `find_expected_svf` |
| `α` | Reward weight vector, shape `(D,)` | Updated each epoch |
| `lr` | Learning rate | Caller-supplied |

Sources: [irl/maxent.py:15-55]()

---

## Function Reference

### `irl()` — Main Entry Point

[irl/maxent.py:15-55]()

**Signature:**
```
irl(feature_matrix, n_actions, discount, transition_probability,
    trajectories, epochs, learning_rate)
→ ndarray, shape (N,)
```

**Parameters:**

| Parameter | Type | Shape | Description |
|-----------|------|-------|-------------|
| `feature_matrix` | ndarray | `(N, D)` | One row per state, `D` features |
| `n_actions` | int | — | Number of actions `A` |
| `discount` | float | — | MDP discount factor γ |
| `transition_probability` | ndarray | `(N, A, N)` | `[s, a, s']` → transition prob |
| `trajectories` | ndarray | `(T, L, 2)` | Expert state-action pairs |
| `epochs` | int | — | Number of gradient descent steps |
| `learning_rate` | float | — | Gradient ascent step size |

**What it does:**

1. Randomly initialises weight vector `alpha` from a uniform distribution [irl/maxent.py:39]().
2. Computes `feature_expectations` once — this is fixed for all epochs [irl/maxent.py:42-43]().
3. Runs `epochs` iterations of gradient ascent [irl/maxent.py:46-53]():
   - Computes current reward `r = feature_matrix.dot(alpha)`.
   - Calls `find_expected_svf` to get expected state visitation frequencies under the current reward.
   - Computes gradient and updates `alpha`.
4. Returns the final reward as `feature_matrix.dot(alpha)`, shape `(N,)` [irl/maxent.py:55]().

Sources: [irl/maxent.py:15-55]()

---

### `find_feature_expectations()`

[irl/maxent.py:78-100]()

**Signature:**
```
find_feature_expectations(feature_matrix, trajectories)
→ ndarray, shape (D,)
```

Sums the feature vectors for every visited state across all trajectories, then divides by the number of trajectories. This is the empirical estimate of `φ̃` — the target for gradient ascent.

**Formula:**

```
φ̃ = (1/T) Σ_τ Σ_t φ(s_t^τ)
```

This function iterates over the `(T, L, 2)` trajectories array [irl/maxent.py:94-96](), reading the state integer from index `[trajectory, step, 0]` and accumulating the corresponding row of `feature_matrix`.

Sources: [irl/maxent.py:78-100]()

---

### `find_expected_svf()`

[irl/maxent.py:102-142]()

**Signature:**
```
find_expected_svf(n_states, r, n_actions, discount,
                  transition_probability, trajectories)
→ ndarray, shape (N,)
```

Implements Algorithm 1 from Ziebart et al. (2008). Returns the expected number of times each state is visited per trajectory, under the policy induced by the current reward `r`.

**Steps:**

1. Calls `value_iteration.find_policy` (stochastic mode) to compute `policy[s, a]` — the probability of taking action `a` in state `s` [irl/maxent.py:126-127]().
2. Counts start-state occurrences across all trajectories to compute `p_start_state` [irl/maxent.py:129-132]().
3. Initialises a `(N, L)` matrix where column 0 is `p_start_state` [irl/maxent.py:134]().
4. Iterates over time steps `t = 1 ... L-1`, computing forward propagation:

```
D[k, t] = Σ_i Σ_a  D[i, t-1] × policy[i, a] × P(k | i, a)
```

[irl/maxent.py:135-140]()

5. Returns column sums: `D.sum(axis=1)` [irl/maxent.py:142]().

The inner triple loop over `(i, j, k)` ∈ `n_states × n_actions × n_states` is the main computational bottleneck.

Sources: [irl/maxent.py:102-142]()

---

### `find_svf()`

[irl/maxent.py:57-76]()

**Signature:**
```
find_svf(n_states, trajectories)
→ ndarray, shape (N,)
```

Computes the *empirical* state visitation frequency directly from trajectory data (no model needed). Counts how often each state appears and divides by trajectory count. This is simpler than `find_expected_svf` — it is the data-side quantity, not the model-side quantity used in the gradient.

> **Note:** `find_svf` is not called inside `irl()`. The gradient uses `find_feature_expectations` (feature space) and `find_expected_svf` (model side). `find_svf` is a utility for external callers who want raw SVF counts.

Sources: [irl/maxent.py:57-76]()

---

### `find_policy()` — Internal Soft Policy

[irl/maxent.py:157-206]()

**Signature:**
```
find_policy(n_states, r, n_actions, discount, transition_probability)
→ ndarray, shape (N, A)
```

An internal policy solver specific to MaxEnt IRL, based on Algorithm 9.1 from Ziebart's PhD thesis. **This function is defined in `maxent.py` but is not called from `irl()`.** The active call path uses `value_iteration.find_policy` instead (see [irl/maxent.py:126-127]()).

It uses a softmax value iteration loop:

1. Initialises `V` to `-inf` [irl/maxent.py:178]().
2. Iterates until convergence (threshold `1e-4`) [irl/maxent.py:181]():
   - Updates `V[i]` by soft-max over actions using `softmax(x1, x2)`.
   - Z-score normalises `V` to prevent divergence [irl/maxent.py:190]().
3. Computes Q-values via equation 9.2 from the thesis [irl/maxent.py:196-201]().
4. Converts Q-values to action probabilities via row-wise softmax [irl/maxent.py:203-205]().

#### `softmax()` helper

[irl/maxent.py:144-155]()

```
softmax(x1, x2) = max(x1, x2) + log(1 + exp(min(x1, x2) - max(x1, x2)))
```

A numerically stable soft-maximum from Algorithm 9.2 of Ziebart's thesis.

Sources: [irl/maxent.py:144-206]()

---

### `expected_value_difference()`

[irl/maxent.py:208-235]()

**Signature:**
```
expected_value_difference(n_states, n_actions, transition_probability,
    reward, discount, p_start_state, optimal_value, true_reward)
→ float
```

Computes the Expected Value Difference (EVD), a scalar metric for how well the recovered reward `reward` performs relative to the true reward `true_reward`.

**Formula:**

```
EVD = V*(p_start) - V^π_recovered(p_start)
```

Where:
- `V*(p_start)` = dot product of `optimal_value` (from true reward) with `p_start_state`
- `V^π_recovered(p_start)` = value of the policy derived from `reward`, evaluated under `true_reward`

**Steps:**
1. Derives a policy from `reward` via `value_iteration.find_policy` [irl/maxent.py:229-230]().
2. Evaluates that policy under `true_reward` via `value_iteration.value` [irl/maxent.py:231-232]().
3. Returns the difference in expected value [irl/maxent.py:234]().

A lower EVD means the recovered reward induces better behaviour. EVD = 0 means perfect recovery. This function is used by the experiments framework documented in [Experiments](#5.5).

Sources: [irl/maxent.py:208-235]()

---

## Data Flow Diagram

**Title: MaxEnt IRL Data Flow (`irl/maxent.py`)**

```mermaid
flowchart TD
    FM["feature_matrix\n(N x D)"]
    TP["transition_probability\n(N x A x N)"]
    TR["trajectories\n(T x L x 2)"]
    EP["epochs, learning_rate,\ndiscount, n_actions"]

    FM --> FFE["find_feature_expectations()\nfeature_expectations: (D,)"]
    TR --> FFE

    alpha["alpha: (D,)\ninitialised uniform random"]

    FFE --> LOOP
    alpha --> LOOP
    FM --> LOOP
    TP --> LOOP
    TR --> LOOP
    EP --> LOOP

    subgraph LOOP["Gradient Descent Loop (epochs)"]
        R["r = feature_matrix.dot(alpha)\n(N,)"]
        ESVF["find_expected_svf()\nexpected_svf: (N,)"]
        GRAD["grad = feature_expectations\n- feature_matrix.T.dot(expected_svf)"]
        UPD["alpha += learning_rate * grad"]
        R --> ESVF
        ESVF --> GRAD
        GRAD --> UPD
        UPD -->|"next epoch"| R
    end

    LOOP --> OUT["feature_matrix.dot(alpha)\nreward: (N,)"]
```

Sources: [irl/maxent.py:15-55]()

---

## Internal Call Graph

**Title: Function call relationships in `maxent.py`**

```mermaid
graph TD
    IRL["irl()"]
    FFE["find_feature_expectations()"]
    FESVF["find_expected_svf()"]
    VI_FP["value_iteration.find_policy()\n(stochastic=True)"]
    VI_OV["value_iteration.optimal_value()"]
    EVD["expected_value_difference()"]
    VI_FP2["value_iteration.find_policy()"]
    VI_V["value_iteration.value()"]
    FP["find_policy()\n(internal, unused in irl())"]
    SM["softmax()"]

    IRL -->|"once, before loop"| FFE
    IRL -->|"each epoch"| FESVF
    FESVF --> VI_FP
    VI_FP --> VI_OV

    EVD --> VI_FP2
    EVD --> VI_V

    FP --> SM
```

Sources: [irl/maxent.py:15-55](), [irl/maxent.py:102-142](), [irl/maxent.py:157-206](), [irl/maxent.py:208-235](), [irl/value_iteration.py:72-111]()

---

## Key Shapes Summary

| Variable | Shape | Description |
|----------|-------|-------------|
| `feature_matrix` | `(N, D)` | Input; one feature row per state |
| `alpha` | `(D,)` | Learned reward weights |
| `r` | `(N,)` | Reward per state = `feature_matrix @ alpha` |
| `feature_expectations` | `(D,)` | Empirical avg feature vector from trajectories |
| `expected_svf` | `(N,)` | Model-predicted state visit counts |
| `grad` | `(D,)` | `feature_expectations - feature_matrix.T @ expected_svf` |
| `policy` | `(N, A)` | Stochastic action probabilities per state |
| `p_start_state` | `(N,)` | Empirical start-state distribution |

Sources: [irl/maxent.py:15-55](), [irl/maxent.py:102-142]()

---

## Notes and Caveats

- **`find_policy` is dead code in the hot path.** The `maxent.py` module defines its own `find_policy` [irl/maxent.py:157-206]() using softmax value iteration, but `find_expected_svf` calls `value_iteration.find_policy` instead [irl/maxent.py:126-127](). The internal version is kept as a reference but the commented-out call [irl/maxent.py:124-125]() shows it was previously used.

- **Z-score normalisation hack.** The internal `find_policy` z-scores `V` at each iteration [irl/maxent.py:190]() because plain softmax value iteration can diverge. The comment labels this explicitly as an engineering hack.

- **Trajectory array indexing.** Each trajectory step is a triple `(state, _, _)` — the code reads index `[state, 0]` for the start state [irl/maxent.py:131]() and `[state, _, _]` for all states [irl/maxent.py:71-72](), [irl/maxent.py:95-96](). The trailing two elements appear to be state and action but the SVF/feature-expectation functions only use the state (index 0).

- **Computational cost.** `find_expected_svf` uses an explicit triple loop over `(N, A, N)` [irl/maxent.py:137-140](), making it `O(T_length × N² × A)` per epoch. For large grids this is the dominant cost.

Sources: [irl/maxent.py:124-127](), [irl/maxent.py:135-142](), [irl/maxent.py:188-190]()

---

# Page: Deep Maximum Entropy IRL

# Deep Maximum Entropy IRL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [irl/deep_maxent.py](irl/deep_maxent.py)
- [irl/maxent.py](irl/maxent.py)

</details>



This page documents `irl/deep_maxent.py`, which implements Deep Maximum Entropy IRL based on Ziebart et al. (2008) and Wulfmeier et al. (2015). It extends the maximum entropy formulation (see [Maximum Entropy IRL](#2.1)) by replacing the linear reward parameterization with a multi-layer neural network, trained using Theano's symbolic computation graph.

For documentation on the standard (non-deep) MaxEnt algorithm, see [Maximum Entropy IRL](#2.1). For the MDP environments that generate inputs for this algorithm, see [Gridworld](#3.1) and [Objectworld](#3.2). For the example script that exercises this module, see [Deep MaxEnt Objectworld Example](#5.3).

---

## Overview

In standard MaxEnt IRL, the reward function is a linear combination of state features: `r = feature_matrix @ alpha`. Deep MaxEnt replaces this with a feedforward neural network that maps state feature vectors to scalar rewards. This allows the algorithm to recover non-linear reward functions.

The optimization loop is structurally identical to MaxEnt IRL:

1. Compute the empirical state visitation frequency (SVF) from demonstrated trajectories.
2. Compute the expected SVF under the current reward function.
3. Update network weights to minimize the difference between the two.

The key differences from `maxent.py` are:

- The reward function is a neural network instead of `feature_matrix @ alpha`.
- Gradient computation is handled by Theano's symbolic autodiff.
- Optimization uses AdaGrad instead of plain gradient ascent.
- L1 and L2 regularization are applied per-weight.
- The policy solver (`find_policy`, `optimal_value`) and SVF propagation (`find_expected_svf`) are built as Theano symbolic graphs.

---

## Module-Level Constant

`FLOAT` is set to `th.config.floatX` at module load time [irl/deep_maxent.py:19](), ensuring all Theano tensors match the configured floating-point precision (typically `float64`).

---

## Public API

| Symbol | Type | Description |
|---|---|---|
| `irl` | function | Main entry point. Builds and trains the neural network. |
| `find_svf` | function | Computes empirical SVF from trajectories; returns a Theano shared variable. |
| `find_expected_svf` | function | Computes expected SVF under a reward using Theano scans. |
| `find_policy` | function | Derives a softmax stochastic policy from a reward vector (Theano). |
| `optimal_value` | function | Computes the optimal value function via value iteration (Theano). |

---

## `irl()` — Main Function

**Signature** [irl/deep_maxent.py:189-192]():

```
irl(structure, feature_matrix, n_actions, discount,
    transition_probability, trajectories, epochs,
    learning_rate, initialisation="normal", l1=0.1, l2=0.1)
```

**Parameters:**

| Parameter | Type | Description |
|---|---|---|
| `structure` | tuple of int | Neural network layer sizes. E.g. `(10, 3, 3)` = 10 inputs, two hidden layers of 3. |
| `feature_matrix` | ndarray `(N, D)` | State feature matrix; row `i` is the feature vector for state `i`. |
| `n_actions` | int | Number of actions `A`. |
| `discount` | float | MDP discount factor. |
| `transition_probability` | ndarray `(N, A, N)` | Transition tensor. |
| `trajectories` | ndarray `(T, L, 2)` | Demonstrated state-action trajectories. |
| `epochs` | int | Number of gradient update steps. |
| `learning_rate` | float | AdaGrad base learning rate. |
| `initialisation` | str | Weight init distribution: `"normal"` or `"uniform"`. Default `"normal"`. |
| `l1` | float | L1 regularization coefficient. Default `0.1`. |
| `l2` | float | L2 regularization coefficient. Default `0.1`. |

**Returns:** reward vector of shape `(N,)`.

---

## Neural Network Structure

The `structure` parameter is a tuple of integers specifying the width of each layer, including the input layer. The number of weight matrices is `len(structure) - 1`.

**Example:** `structure = (D, 3, 3)` where `D` is the number of state features.

**Diagram: Neural network parameterization**

```mermaid
graph LR
    input["Input\nshape: (D, N_states)"]
    W0["W[0]\nshape: (structure[1], structure[0])"]
    b0["b[0]\nshape: (structure[1], 1)"]
    phi1["φ[1] = sigmoid(W[0]·φ[0] + b[0])\nshape: (structure[1], N_states)"]
    Wn["W[n-1]\nshape: (structure[n], structure[n-1])"]
    bn["b[n-1]\nshape: (structure[n], 1)"]
    phin["φ[n] = sigmoid(W[n-1]·φ[n-1] + b[n-1])"]
    alpha["α\nshape: (1, structure[-1])"]
    r["r = α · φ[-1]\nshape: (N_states,)"]
    znorm["z-score normalization\nr = (r - mean(r)) / std(r)"]

    input --> W0
    W0 --> phi1
    b0 --> phi1
    phi1 --> Wn
    Wn --> phin
    bn --> phin
    phin --> alpha
    alpha --> r
    r --> znorm
```

Sources: [irl/deep_maxent.py:221-273]()

The forward pass is built in a loop over `zip(weights, biases)` [irl/deep_maxent.py:265-269](). The feature matrix is treated as a batch of column vectors `(D, N)`, and each layer broadcasts the bias via `Rebroadcast`. The final output vector `r` is z-scored (zero mean, unit variance) as a stability measure [irl/deep_maxent.py:272-273]().

---

## Weight Initialization

For each layer `i` in `range(n_layers)`:

- `weights[i]` — Theano shared matrix of shape `(structure[i+1], structure[i])`.
- `biases[i]` — Theano shared matrix of shape `(structure[i+1], 1)`.
- `hist_w_grads[i]`, `hist_b_grads[i]` — accumulator matrices for AdaGrad, initialized to zeros.
- `α` — final output weight, shape `(1, structure[-1])`.

Initialization uses either `numpy.random.normal` or `numpy.random.uniform` depending on the `initialisation` argument [irl/deep_maxent.py:227-252]().

---

## AdaGrad Optimization

The update rule for each parameter `θ` follows AdaGrad:

```
hist_grad += grad²
adj_grad = grad / (ε + sqrt(hist_grad))
θ ← θ + adj_grad × learning_rate
```

where `ε = 1e-6` (`adagrad_epsilon`) [irl/deep_maxent.py:255]().

Updates are collected into the `updates` list and passed to `th.function(..., updates=updates)` as the compiled Theano training function `train` [irl/deep_maxent.py:312]().

**Parameters updated per epoch:**

| Variable | Shape | Accumulator |
|---|---|---|
| `α` | `(1, structure[-1])` | `hist_α_grad` |
| `weights[i]` | `(structure[i+1], structure[i])` | `hist_w_grads[i]` |
| `biases[i]` | `(structure[i+1], 1)` | `hist_b_grads[i]` |

---

## Gradient Computation and Regularization

The gradient with respect to each weight matrix `W` is computed per-state using `grad_for_state` [irl/deep_maxent.py:287-293]():

```
grad(state s, theta) = svf_diff[s] * T.grad(r[s], theta) - regularisation
```

where:

```
regularisation = |theta|.sum() * l1 + (theta²).sum() * l2
```

`T.grad(r[s], theta)` is Theano's automatic differentiation through the entire forward pass. This is then scanned over all states, and the per-state gradients are summed [irl/deep_maxent.py:295-310]().

The SVF difference `svf - expected_svf` is the signal: states visited more often in demonstrations than predicted by the current policy receive a positive gradient, increasing their reward.

---

## Theano Compiled Functions

Two Theano functions are compiled before the training loop [irl/deep_maxent.py:312-313]():

| Function | Input | Output | Side effects |
|---|---|---|---|
| `train` | `feature_matrix` (symbolic) | reward vector `r` | Applies all `updates` |
| `run` | `feature_matrix` (symbolic) | reward vector `r` | None |

Only `train` is called during the epoch loop. `run` is compiled but not used in the current implementation.

---

## `find_svf()` — Empirical State Visitation Frequency

[irl/deep_maxent.py:21-40]()

Counts how many times each state is visited across all trajectories and normalizes by the number of trajectories. Unlike `maxent.find_svf`, this version wraps the result in a **Theano shared variable** via `th.shared(svf, "svf", borrow=True)`. This allows the SVF to be used directly in the symbolic computation graph [irl/deep_maxent.py:40]().

Note: `irl()` calls `maxent.find_svf` (from the `maxent` module) for the empirical SVF [irl/deep_maxent.py:279](), not `deep_maxent.find_svf`. The latter is available independently.

---

## `find_expected_svf()` — Theano SVF Propagation

[irl/deep_maxent.py:134-187]()

Implements Algorithm 1 from Ziebart et al. 2008 as a Theano symbolic graph.

**Steps:**

1. Call `find_policy` to get the stochastic policy under the current reward `r`.
2. Compute `p_start_state` by counting trajectory start states using `T.extra_ops.bincount` [irl/deep_maxent.py:159-161]().
3. Propagate state visitation forward over `trajectory_length - 1` time steps using a nested `th.scan`:

**Diagram: SVF propagation in Theano**

```mermaid
flowchart TD
    r["reward r\n(Theano symbolic vector, shape N)"]
    fp["find_policy(n_states, n_actions, tps, r, discount)"]
    policy["policy\nshape: (N, A)  — stochastic"]
    pstart["p_start_state\nshape: (N,)  — from bincount on trajectories[:,0,0]"]
    scan_outer["th.scan: state_visitation_row\nn_steps = trajectory_length - 1"]
    inner_step["state_visitation_step(i, j, prev_svf, policy, tps)\nsvf = prev_svf[i] * policy[i,j] * tps[i,j,:]"]
    sum_svf["svf_t = inner_scan.sum(axis=0)"]
    result["return svf.sum(axis=0) + p_start_state\nshape: (N,)"]

    r --> fp --> policy
    pstart --> scan_outer
    policy --> scan_outer
    scan_outer --> inner_step --> sum_svf --> scan_outer
    scan_outer --> result
    pstart --> result
```

Sources: [irl/deep_maxent.py:134-187]()

The inner scan (`state_visitation_step`) iterates over all `(state, action)` pairs using pre-computed `state_range` and `action_range` Theano shared arrays built from `itertools.product` [irl/deep_maxent.py:171-178]().

---

## `find_policy()` — Theano Softmax Policy

[irl/deep_maxent.py:95-132]()

Derives a stochastic policy by computing Q-values from the optimal value function using equation 9.2 from Ziebart's thesis, then applying row-wise softmax.

1. Calls `optimal_value()` if `v` is not provided.
2. Constructs Q-values via a `th.scan` over all `(state, action)` pairs, computing `tp.dot(reward + discount * v)` for each pair [irl/deep_maxent.py:117-129]().
3. Applies numerical stabilization (`Q -= Q.max(axis=1)`) and row-wise softmax [irl/deep_maxent.py:130-131]().

Returns a Theano tensor of shape `(N, A)`.

---

## `optimal_value()` — Theano Value Iteration

[irl/deep_maxent.py:42-93]()

Computes the optimal value function using nested Theano scans:

- **Inner scan** (`update`): iterates over all states, computing `max_a [ tp(s,a) · (r + γV) ]` for each state `s`.
- **Outer scan** (`until_converged`): repeats the inner scan until the maximum change `diff` falls below `threshold`, or 1000 iterations elapse.

The outer scan uses `th.scan_module.until(diff[-1] < threshold)` for early stopping [irl/deep_maxent.py:80]().

**Important:** The `v_template` trick (`T.set_subtensor(v_template[s], max_v)`) inside `update` ensures each state update is expressed as a separate symbolic subtensor operation, which is then summed over all states outside the inner scan [irl/deep_maxent.py:59-70]().

---

## Computation Graph Overview

**Diagram: Full deep_maxent.irl computation graph**

```mermaid
flowchart TD
    feature_matrix["feature_matrix\nndarray (N, D)"]
    tp_shared["transition_probability\nth.shared (N, A, N)"]
    traj_shared["trajectories\nth.shared (T, L, 2)"]

    phi0["φ[0] = s_feature_matrix.T\n(D, N)"]
    forward["forward pass\nφ[i] = sigmoid(W[i-1]·φ[i-1] + b[i-1])"]
    r_raw["r = α · φ[-1]\nreshape to (N,)"]
    r_znorm["r_normed = (r - mean) / std"]

    find_exp_svf["find_expected_svf\n(Theano scan)"]
    optimal_value["optimal_value\n(Theano nested scan)"]
    find_policy["find_policy\n(Theano scan)"]

    svf_empirical["svf\nmaxent.find_svf → th.shared (N,)"]
    svf_diff["svf - expected_svf"]

    alpha_grad["α_grad = φ[-1] · svf_diff"]
    w_grads["w_grad[i] = scan grad_for_state over W[i]"]
    b_grads["b_grad[i] = scan grad_for_state over b[i]"]

    adagrad["AdaGrad update rule\nadj_grad = grad / (ε + sqrt(hist))"]
    updates["updates list → th.function(..., updates=updates)"]
    train_fn["train(feature_matrix)\n→ reward (N,)"]

    feature_matrix --> phi0 --> forward --> r_raw --> r_znorm
    tp_shared --> find_exp_svf
    traj_shared --> find_exp_svf
    r_znorm --> find_exp_svf
    find_exp_svf --> optimal_value --> find_policy --> find_exp_svf
    svf_empirical --> svf_diff
    find_exp_svf --> svf_diff
    svf_diff --> alpha_grad --> adagrad
    r_znorm --> w_grads
    svf_diff --> w_grads
    r_znorm --> b_grads
    svf_diff --> b_grads
    w_grads --> adagrad
    b_grads --> adagrad
    adagrad --> updates --> train_fn
```

Sources: [irl/deep_maxent.py:257-318]()

---

## Comparison: `deep_maxent` vs `maxent`

| Aspect | `maxent.py` | `deep_maxent.py` |
|---|---|---|
| Reward parameterization | Linear: `feature_matrix @ alpha` | Neural network: `α · σ(W·φ + b)` |
| Gradient computation | Manual NumPy | Theano `T.grad` (autodiff) |
| Optimizer | Plain gradient ascent | AdaGrad |
| Regularization | None | L1 + L2 per weight matrix |
| Policy solver | `value_iteration.find_policy` (NumPy) | `deep_maxent.find_policy` (Theano) |
| `find_expected_svf` implementation | NumPy loops | Theano `th.scan` |
| SVF return type | `ndarray` | `th.shared` (from `find_svf`) |
| Hardware | CPU only | CPU or GPU (via Theano backend) |

Sources: [irl/deep_maxent.py:1-319](), [irl/maxent.py:1-206]()

---

## Dependencies and Imports

[irl/deep_maxent.py:1-18]()

| Import | Used for |
|---|---|
| `numpy` / `numpy.random` | Array construction, weight initialization |
| `theano` (`th`) | Shared variables, `scan`, `function` compilation |
| `theano.tensor` (`T`) | Symbolic operations: `dot`, `exp`, `grad`, `scan`, etc. |
| `itertools.product` | Pre-generating all `(state, action)` index pairs |
| `.maxent` (sibling module) | `maxent.find_svf` — empirical SVF calculation |

`transition_probability` and `trajectories` are converted to Theano shared variables at the start of `irl()` [irl/deep_maxent.py:218-219](), making them available throughout the symbolic graph without being function inputs.

---

# Page: Linear Programming IRL

# Linear Programming IRL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [irl/linear_irl.py](irl/linear_irl.py)
- [irl/value_iteration.py](irl/value_iteration.py)

</details>



This page documents `irl/linear_irl.py`, which implements the linear programming IRL algorithm from **Ng & Russell, 2000**. The module exposes two public functions: `irl()` for small state spaces (LP over per-state rewards) and `large_irl()` for large state spaces (LP over feature weights). The `v_tensor()` helper is used internally by `large_irl()`.

For a comparison of when to use LP IRL vs. MaxEnt or Deep MaxEnt, see [IRL Algorithms](#2). For the value iteration utilities used by the large-state-space variant, see [Value Iteration](#4).

---

## Overview

Both LP IRL formulations exploit the same insight: an optimal policy implies that for every state, the value of taking the policy's recommended action must be at least as great as the value of any other action. This gives a set of linear constraints on the reward function. A linear program then finds a reward satisfying those constraints while penalizing unnecessary reward complexity.

**Figure: LP IRL module — functions and their relationships**

```mermaid
graph TD
    irl_fn["irl()\nSmall state space LP\nSolves for R directly"]
    large_irl_fn["large_irl()\nLarge state space LP\nSolves for feature weights α"]
    v_tensor_fn["v_tensor()\nHelper: computes advantage tensor\nshape (n_states, n_actions-1, D)"]
    T_helper["T(a, s)\nInner helper (closure)\nPolicy advantage dot product"]
    cvxopt["solvers.lp()\ncvxopt LP solver"]

    irl_fn --> T_helper
    irl_fn --> cvxopt
    large_irl_fn --> v_tensor_fn
    large_irl_fn --> cvxopt
```

Sources: [irl/linear_irl.py:1-229]()

---

## Shared Inputs

Both functions require a **deterministic policy** (a vector mapping state indices to action indices). Neither function accepts trajectory data; the expert's behaviour is encoded entirely in this policy vector.

| Parameter | Type / Shape | Description |
|---|---|---|
| `n_states` | `int` | Number of states N |
| `n_actions` | `int` | Number of actions A |
| `transition_probability` | `ndarray (N, A, N)` | `[s, a, s']` → probability |
| `policy` | `ndarray (N,)` | State → action index |
| `discount` | `float` | MDP discount factor γ |

> **Axis-order note.** Both functions immediately transpose `transition_probability` from `(N, A, N)` to `(A, N, N)` at the start of execution. All internal indexing then uses `[a, s, s']` order. This is a legacy difference from the rest of the codebase.

Sources: [irl/linear_irl.py:13-35]()

---

## `irl()` — Small State Space

### Purpose

Recovers a per-state reward vector of length `n_states` by solving a single LP. This is practical only when `n_states` is small (the LP has `3 × n_states` variables and `O(n_states × n_actions)` constraints).

### Parameters

| Parameter | Description |
|---|---|
| `Rmax` | Upper bound on absolute reward values: `|R_i| ≤ Rmax` |
| `l1` | L1 regularization coefficient; penalizes non-zero reward values |

### The `T(a, s)` Helper

[irl/linear_irl.py:37-45]()

`T(a, s)` is a closure defined inside `irl()` that computes the **policy-advantage row vector** for state `s` and non-policy action `a`:

```
T(a, s) = ( P[π(s), s, :] − P[a, s, :] ) · ( I − γ · P[π(s)] )⁻¹
```

Where:
- `P[π(s), s, :]` is the transition distribution when taking the policy action from state `s`
- `P[a, s, :]` is the transition distribution when taking action `a` from state `s`
- `(I − γ · P[π(s)])⁻¹` is the discounted occupancy matrix under the policy

The result is a vector of length `n_states`. Left-multiplying by `R` gives the **expected discounted advantage** of following the policy over action `a` from state `s`. The LP enforces that this is non-negative for all `(s, a)` pairs.

### LP Formulation

The optimization variable is `x = [R, u, t]` where:
- `R ∈ ℝ^N` — candidate reward vector
- `u ∈ ℝ^N` — policy optimality margin per state
- `t ∈ ℝ^N` — L1 slack variables, with `|R_i| ≤ t_i`

**Objective** (cvxopt minimizes `c · x`):

```
c = [ 0 … 0 | −1 … −1 | +l1 … +l1 ]
        N         N          N
```

This is equivalent to maximizing `Σ u_i − l1 · Σ t_i`.

[irl/linear_irl.py:51-52]()

**Constraint matrix `D` and RHS `b`:**

| Block | Rows | Constraint | Enforces |
|---|---|---|---|
| `T_stack` (top-left) + `I_stack1` (top-mid) | `N(A−1)` | policy optimality margins | `T(a,s)R + u_s ≤ 0` |
| `T_stack` (mid-left) + zeros | `N(A−1)` | policy optimality without margin | `T(a,s)R ≤ 0` |
| `−I` (bot-left) + zeros + `−I` (bot-right) | `N` | `−R − t ≤ 0` | `|R_i| ≤ t_i` (lower) |
| `I` (bot-left) + zeros + `−I` (bot-right) | `N` | `R − t ≤ 0` | `|R_i| ≤ t_i` (upper) |
| `D_bounds` | `2N` | `−Rmax ≤ R_i ≤ Rmax` | reward magnitude bounds |

[irl/linear_irl.py:53-95]()

**Result extraction:**

```python
r = np.asarray(results["x"][:n_states], dtype=np.double)
```

Only the first `n_states` entries of the solution vector are returned.

[irl/linear_irl.py:96-98]()

**Figure: `irl()` variable layout and constraint blocks**

```mermaid
block-beta
    columns 3
    block:x["x (LP variable, size 3N)"]
        R["R\n(N reward values)"]
        u["u\n(N margin variables)"]
        t["t\n(N L1 slack variables)"]
    end
    block:constraints["Constraint blocks in D"]
        c1["T_stack + I_stack1\nPolicy optimality with margin\nN(A-1) rows"]
        c2["T_stack + zeros\nPolicy optimality\nN(A-1) rows"]
        c3["-I / I + -I\nL1 envelope\n2N rows"]
        c4["D_bounds\nRmax clipping\n2N rows"]
    end
```

Sources: [irl/linear_irl.py:50-98]()

---

## `v_tensor()` — Large IRL Helper

### Purpose

[irl/linear_irl.py:100-133]()

Computes a 3-D advantage tensor of shape `(n_states, n_actions−1, D)` used by `large_irl()`. Each entry `v[i, j, :]` represents the expected advantage of the policy action over alternative action `j` at state `i`, measured under feature basis `j`:

```
v[i, j] = E[ V_feature_j | s=i, a=π(i) ] − E[ V_feature_j | s=i, a=j ]
         = P[i, π(i), :] · value.T − P[i, j, :] · value.T
```

The `value` argument is a `(D, N)` matrix where row `k` is the value function computed under the `k`-th feature as a reward signal (see the large gridworld example for how this is pre-computed).

The `seen_policy_action` flag handles index compression: because the policy action is excluded from the `n_actions−1` slots, action indices are shifted by one when the policy action appears earlier in the action ordering.

[irl/linear_irl.py:118-132]()

---

## `large_irl()` — Large State Space

### Purpose

[irl/linear_irl.py:135-229]()

Recovers feature weights `α ∈ ℝ^D` such that the reward is `R = Φ α`, where `Φ` is the `(N, D)` feature matrix. The LP has `N + 2·(A−1)·N + D` variables and is more tractable than `irl()` when `D << N`.

### Parameters

| Parameter | Type / Shape | Description |
|---|---|---|
| `value` | `ndarray (D, N)` | Per-feature value functions; row `k` = value under feature `k` as reward |
| `feature_matrix` | `ndarray (N, D)` | State feature vectors |

### LP Formulation

Optimization variable: `x = [z, y⁺, y⁻, α]`

| Segment | Size | Role |
|---|---|---|
| `z` | `N` | Advantage margin per state |
| `y⁺` | `(A−1)·N` | Positive part of constraint slack |
| `y⁻` | `(A−1)·N` | Negative part of constraint slack |
| `α` | `D` | Feature weight vector |

[irl/linear_irl.py:162-163]()

**Objective:** minimize `c · x` where `c = [−1…−1, 0…0]` — maximizes the sum of margins `z`.

[irl/linear_irl.py:164-166]()

**Equality constraints (matrix A, RHS b=0):**

```
[ 0 | I_{(A-1)N} | -I_{(A-1)N} | -v^T_{ij} ] · x = 0
```

This encodes: `y⁺ − y⁻ = v_tensor · α`, decomposing the advantage into positive/negative parts.

[irl/linear_irl.py:169-179]()

**Inequality constraints (matrix G, RHS h):**

| Block | Constraint | Meaning |
|---|---|---|
| `[0, 0, 0, I_D]` | `α ≤ 1` | Feature weight upper bound |
| `[0, 0, 0, −I_D]` | `−α ≤ 1` | Feature weight lower bound (`‖α‖∞ ≤ 1`) |
| `[0, −I, 0, 0]` | `−y⁺ ≤ 0` | Non-negativity of `y⁺` |
| `[0, 0, −I, 0]` | `−y⁻ ≤ 0` | Non-negativity of `y⁻` |
| `bottom_row` | Per-state margin constraints | `z_i ≤ Σ_j (y⁺ − 2y⁻)` |

[irl/linear_irl.py:182-219]()

**Result extraction:**

```python
alpha = np.asarray(results["x"][-D:], dtype=np.double)
return np.dot(feature_matrix, -alpha)
```

The last `D` entries are the feature weights `α`. The reward is then `R = −Φ α` (the sign flip comes from the objective convention).

[irl/linear_irl.py:228-229]()

**Figure: `large_irl()` data flow**

```mermaid
flowchart LR
    value_matrix["value\nndarray (D, N)\nPer-feature value fns"]
    tp["transition_probability\nndarray (N, A, N)"]
    fm["feature_matrix\nndarray (N, D)"]
    policy_vec["policy\nndarray (N,)"]

    v_tensor_fn["v_tensor()\nAdvantage tensor\nshape (N, A-1, D)"]
    lp_build["Build c, A_eq, b_eq, G, h\n(x = [z, y+, y-, alpha])"]
    cvxopt_lp["solvers.lp(c, G, h, A, b)\ncvxopt LP solver"]
    alpha_extract["alpha = results['x'][-D:]"]
    reward_out["R = dot(feature_matrix, -alpha)\nndarray (N,)"]

    value_matrix --> v_tensor_fn
    tp --> v_tensor_fn
    policy_vec --> v_tensor_fn
    v_tensor_fn --> lp_build
    tp --> lp_build
    lp_build --> cvxopt_lp
    cvxopt_lp --> alpha_extract
    alpha_extract --> reward_out
    fm --> reward_out
```

Sources: [irl/linear_irl.py:135-229]()

---

## Function Reference Summary

| Function | File | Inputs | Output |
|---|---|---|---|
| `irl(n_states, n_actions, transition_probability, policy, discount, Rmax, l1)` | `irl/linear_irl.py` | Direct MDP params + policy | `ndarray (N,)` reward |
| `large_irl(value, transition_probability, feature_matrix, n_states, n_actions, policy)` | `irl/linear_irl.py` | Per-feature value fns + feature matrix | `ndarray (N,)` reward |
| `v_tensor(value, transition_probability, feature_dimension, n_states, n_actions, policy)` | `irl/linear_irl.py` | Per-feature value fns | `ndarray (N, A-1, D)` |

Sources: [irl/linear_irl.py:13-14](), [irl/linear_irl.py:100-101](), [irl/linear_irl.py:135-136]()

---

## Key Differences: `irl()` vs `large_irl()`

| Property | `irl()` | `large_irl()` |
|---|---|---|
| LP variable | Per-state reward `R` | Feature weights `α` |
| LP variable count | `3N` | `N + 2(A−1)N + D` |
| Feature matrix needed | No | Yes |
| Pre-computed values needed | No | Yes — one per feature dimension |
| Reward bound parameter | `Rmax` | `‖α‖∞ ≤ 1` (hardcoded) |
| L1 regularization | `l1` parameter | Not parameterized |
| Scales when | `N` is small | `D << N` |

Sources: [irl/linear_irl.py:13-98](), [irl/linear_irl.py:135-229]()

---

## Usage Notes

- Both functions require a **pre-computed deterministic policy**. They do not call `value_iteration.find_policy()` internally — the caller must supply the policy. The example scripts in `examples/lp_gridworld.py` and `examples/lp_large_gridworld.py` demonstrate this setup (see [Linear Programming Gridworld Examples](#5.4)).
- `large_irl()` requires the caller to run one value iteration pass per feature dimension to populate the `value` matrix. This per-feature value computation is the main setup cost unique to the large-state-space variant.
- The cvxopt `solvers.lp()` call may print solver output to stdout by default. This can be suppressed via `solvers.options['show_progress'] = False`.

Sources: [irl/linear_irl.py:95](), [irl/linear_irl.py:227](), [README.md:40-46]()

---

# Page: MDP Environments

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

# Page: Gridworld

# Gridworld

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [irl/mdp/gridworld.py](irl/mdp/gridworld.py)
- [irl/mdp/gridworld_test.py](irl/mdp/gridworld_test.py)

</details>



This page documents `irl/mdp/gridworld.py`, which implements the `Gridworld` class — a square grid MDP used as the primary test environment for all three IRL algorithms in this repository. For an overview of how `Gridworld` fits alongside `Objectworld` and the shared MDP interface contract, see [MDP Environments](#3). For documentation of the `Objectworld` environment that inherits from `Gridworld`'s mechanics, see [Objectworld](#3.2).

---

## Overview

`Gridworld` models a discrete, square grid of `grid_size × grid_size` cells. An agent navigates the grid by choosing one of four cardinal actions. Movement is stochastic: with probability `wind`, the agent moves in a uniformly random direction instead of the intended one. Boundary collisions are handled by keeping the agent in place. The only non-zero reward is at the terminal corner state.

The class is used directly in example scripts and is the base from which `Objectworld` inherits its grid mechanics and `_transition_probability` method.

Sources: [irl/mdp/gridworld.py:1-37]()

---

## Constructor

```
Gridworld(grid_size, wind, discount)
```

| Parameter | Type | Description |
|---|---|---|
| `grid_size` | `int` | Side length of the grid. Total states = `grid_size²`. |
| `wind` | `float` | Probability `[0, 1]` that the agent moves in a uniformly random direction. |
| `discount` | `float` | MDP discount factor `γ`. |

On construction, the following instance attributes are set:

| Attribute | Value |
|---|---|
| `actions` | `((1,0), (0,1), (-1,0), (0,-1))` — right, up, left, down |
| `n_actions` | `4` |
| `n_states` | `grid_size²` |
| `grid_size` | as given |
| `wind` | as given |
| `discount` | as given |
| `transition_probability` | `ndarray` of shape `(n_states, n_actions, n_states)` — precomputed at init |

Sources: [irl/mdp/gridworld.py:16-36]()

---

## State and Action Space

**State encoding:** States are integers in `[0, n_states)`. State `i` maps to grid coordinates `(x, y)` where `x = i % grid_size` and `y = i // grid_size`.

**Conversion methods:**

- `int_to_point(i)` → `(x, y)` tuple
- `point_to_int(p)` → state integer

The origin `(0, 0)` is state `0`. The top-right corner `(grid_size-1, grid_size-1)` is state `n_states - 1`, which is the goal.

**Actions:** Four directional moves encoded as `(dx, dy)` pairs.

| Action Index | `(dx, dy)` | Direction |
|---|---|---|
| 0 | `(1, 0)` | Right |
| 1 | `(0, 1)` | Up |
| 2 | `(-1, 0)` | Left |
| 3 | `(0, -1)` | Down |

Sources: [irl/mdp/gridworld.py:24-29](), [irl/mdp/gridworld.py:86-104]()

---

## Wind Stochasticity Model

**Diagram: Transition Probability Logic in `_transition_probability`**

```mermaid
flowchart TD
    A["_transition_probability(i, j, k)"]
    B{"Are s_i and s_k\nnon-neighbouring?"}
    C["Return 0.0"]
    D{"Is s_k the\nintended next state?\n(xi+dx, yi+dy) == (xk, yk)"}
    E["Return 1 - wind + wind/n_actions\n(intended + lucky wind)"]
    F{"Is s_k != s_i?\n(different but neighbouring)"}
    G["Return wind/n_actions\n(wind-only transition)"]
    H{"Same state: s_k == s_i\n(bounced back)"}
    I{"Is s_i a corner?"}
    J{"Intended to move\noff-grid?"}
    K["Return 1 - wind + 2*wind/n_actions"]
    L["Return 2*wind/n_actions"]
    M{"Is s_i an edge\n(non-corner)?"}
    N["Return 0.0\n(interior, can't self-loop)"]
    O{"Intended to move\noff-grid?"}
    P["Return 1 - wind + wind/n_actions"]
    Q["Return wind/n_actions"]

    A --> B
    B -->|"Yes"| C
    B -->|"No"| D
    D -->|"Yes"| E
    D -->|"No"| F
    F -->|"Yes"| G
    F -->|"No"| H
    H --> I
    I -->|"Yes"| J
    J -->|"Yes"| K
    J -->|"No"| L
    I -->|"No"| M
    M -->|"No (interior)"| N
    M -->|"Yes (edge)"| O
    O -->|"Yes"| P
    O -->|"No"| Q
```

The `wind` parameter controls stochasticity. At each step, with probability `wind` the agent takes a uniformly random action instead of its intended one.

This is encoded per-transition as:

- **Intended destination reachable:** `p = (1 - wind) + wind/n_actions`
- **Adjacent but unintended cell:** `p = wind/n_actions`
- **Self-loop at boundary:** probability depends on how many off-grid directions exist (1 for edges, 2 for corners), accumulating "bounce" probability.

The full logic is in `_transition_probability` and is exercised by the unit test `TestTransitionProbability.test_sums_to_one` which verifies probabilities sum to 1 across all states and actions.

Sources: [irl/mdp/gridworld.py:118-177](), [irl/mdp/gridworld_test.py:26-39]()

---

## Transition Probability Precomputation

The `transition_probability` tensor is constructed as a 3D NumPy array at `__init__` time by calling `_transition_probability(i, j, k)` for every `(i, j, k)` triple:

[irl/mdp/gridworld.py:31-36]()

The resulting array has shape `(n_states, n_actions, n_states)`. Index `[si, a, sk]` gives `p(s_k | s_i, a)`. This array is consumed directly by all IRL algorithms and by `value_iteration` functions (see [Value Iteration](#4)).

Sources: [irl/mdp/gridworld.py:31-36]()

---

## Reward Function

`reward(state_int)` returns `1` for state `n_states - 1` (the top-right corner `(grid_size-1, grid_size-1)`) and `0` for all other states.

[irl/mdp/gridworld.py:179-189]()

This is the **ground truth reward** used only for evaluation and trajectory generation. It is never passed to IRL algorithms — those algorithms attempt to recover it from trajectories.

Sources: [irl/mdp/gridworld.py:179-189]()

---

## Feature Maps

`feature_vector(i, feature_map="ident")` returns a feature vector for state `i`. `feature_matrix(feature_map="ident")` stacks these for all states into a `(n_states, d)` array.

Three feature maps are supported:

| `feature_map` | Output shape | Description |
|---|---|---|
| `"ident"` | `(n_states,)` | One-hot vector. Feature `i` = 1, all others 0. |
| `"coord"` | `(grid_size,)` | Coordinate encoding. Increments indices `x` and `y` in a `grid_size`-length vector. |
| `"proxi"` | `(n_states,)` | Manhattan distance from state `i` to every other state. |

**Details:**

- **`"ident"`** (default): Standard one-hot encoding. `n_features = n_states`. Each state is its own feature. This makes the feature matrix an identity matrix.
- **`"coord"`**: Compact encoding with `n_features = grid_size`. The vector has two increments set: one at index `x` and one at index `y`. States sharing an x or y coordinate share part of their feature vector.
- **`"proxi"`**: Proximity encoding with `n_features = n_states`. Entry `j` is the Manhattan distance from state `i` to state `j`. Nearby states yield small values.

**Diagram: Feature Map Outputs**

```mermaid
graph TD
    subgraph feature_vector["feature_vector(i, feature_map)"]
        FV_ident["feature_map = 'ident'\nOutput: zeros(n_states), f[i] = 1\nn_features = n_states"]
        FV_coord["feature_map = 'coord'\nOutput: zeros(grid_size)\nf[x] += 1, f[y] += 1\nn_features = grid_size"]
        FV_proxi["feature_map = 'proxi'\nOutput: zeros(n_states)\nf[j] = Manhattan dist(i, j)\nn_features = n_states"]
    end
    FM["feature_matrix(feature_map)\nstacks feature_vector for all states\nShape: (n_states, n_features)"]
    FV_ident --> FM
    FV_coord --> FM
    FV_proxi --> FM
```

Sources: [irl/mdp/gridworld.py:42-84]()

---

## Optimal Policy

Two policy methods are provided:

### `optimal_policy(state_int)`

Returns an action integer. The policy moves toward `(grid_size-1, grid_size-1)`:

- If both `sx < grid_size` and `sy < grid_size`: randomly chooses action `0` (right) or `1` (up).
- If only `sx < grid_size-1`: returns `0` (right).
- If only `sy < grid_size-1`: returns `1` (up).

This is a **stochastic** policy — it randomly picks between right and up when both moves are valid. Used in most example scripts for trajectory generation.

[irl/mdp/gridworld.py:213-229]()

### `optimal_policy_deterministic(state_int)`

Returns a **deterministic** action:

- If `sx < sy`: return `0` (right, to equalize coordinates).
- Otherwise: return `1` (up).

[irl/mdp/gridworld.py:231-242]()

Sources: [irl/mdp/gridworld.py:213-242]()

---

## Trajectory Generation

`generate_trajectories(n_trajectories, trajectory_length, policy, random_start=False)` simulates the agent following a policy and returns a NumPy array of shape `(n_trajectories, trajectory_length, 3)`. Each entry is a `(state_int, action_int, reward)` triple.

**Diagram: `generate_trajectories` Control Flow**

```mermaid
flowchart TD
    A["generate_trajectories(n_trajectories, trajectory_length, policy, random_start)"]
    B{"random_start?"}
    C["sx, sy = randint(grid_size) x2"]
    D["sx, sy = 0, 0"]
    E["For each step in trajectory_length"]
    F{"rn.random() < wind?"}
    G["action = random action from actions"]
    H["action = actions[policy(point_to_int((sx,sy)))]"]
    I{"Next cell in bounds?"}
    J["next_sx, next_sy = sx+dx, sy+dy"]
    K["next_sx, next_sy = sx, sy\n(stay in place)"]
    L["Append (state_int, action_int, reward(next_state_int))"]
    M["sx, sy = next_sx, next_sy"]
    N["Return np.array(trajectories)\nshape: (n_trajectories, trajectory_length, 3)"]

    A --> B
    B -->|"Yes"| C
    B -->|"No"| D
    C --> E
    D --> E
    E --> F
    F -->|"Yes"| G
    F -->|"No"| H
    G --> I
    H --> I
    I -->|"Yes"| J
    I -->|"No"| K
    J --> L
    K --> L
    L --> M
    M --> E
    E -->|"Done"| N
```

Key notes:
- Wind is re-sampled at each step independently.
- Out-of-bounds moves result in the agent staying in place.
- The reward recorded is `reward(next_state_int)`, i.e. the reward for the state entered, not the state left.
- Default start is always `(0, 0)`.

Sources: [irl/mdp/gridworld.py:244-291]()

---

## Average Reward

`average_reward(n_trajectories, trajectory_length, policy)` evaluates a policy by:

1. Calling `generate_trajectories` to produce `n_trajectories` episodes.
2. Summing the reward column across each trajectory.
3. Returning `(mean_total_reward, std_total_reward)`.

[irl/mdp/gridworld.py:191-211]()

Sources: [irl/mdp/gridworld.py:191-211]()

---

## Class Interface Summary

**Diagram: `Gridworld` Class — Attributes and Methods**

```mermaid
graph TD
    subgraph Gridworld["Gridworld (irl/mdp/gridworld.py)"]
        subgraph attrs["Instance Attributes (set in __init__)"]
            a1["actions: tuple of (dx,dy)"]
            a2["n_actions: int = 4"]
            a3["n_states: int = grid_size^2"]
            a4["grid_size: int"]
            a5["wind: float"]
            a6["discount: float"]
            a7["transition_probability: ndarray\n(n_states, n_actions, n_states)"]
        end
        subgraph coord["Coordinate Conversion"]
            m1["int_to_point(i) -> (x,y)"]
            m2["point_to_int(p) -> int"]
            m3["neighbouring(i,k) -> bool"]
        end
        subgraph tp_method["Transition"]
            m4["_transition_probability(i, j, k) -> float"]
        end
        subgraph feat["Feature Encoding"]
            m5["feature_vector(i, feature_map) -> ndarray"]
            m6["feature_matrix(feature_map) -> ndarray\n(n_states, n_features)"]
        end
        subgraph pol["Policy and Reward"]
            m7["reward(state_int) -> float\n1 if state == n_states-1 else 0"]
            m8["optimal_policy(state_int) -> int\n(stochastic)"]
            m9["optimal_policy_deterministic(state_int) -> int"]
        end
        subgraph sim["Simulation"]
            m10["generate_trajectories(n, length, policy, random_start)\n-> ndarray (n, length, 3)"]
            m11["average_reward(n_traj, length, policy)\n-> (mean, std)"]
        end
    end
```

Sources: [irl/mdp/gridworld.py:1-291](), [README.md:82-105]()

---

# Page: Objectworld

# Objectworld

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [irl/mdp/gridworld.py](irl/mdp/gridworld.py)
- [irl/mdp/objectworld.py](irl/mdp/objectworld.py)

</details>



This page documents the `Objectworld` MDP environment defined in [irl/mdp/objectworld.py](). It covers the `OWObject` and `Objectworld` classes, object placement, feature encoding (discrete and continuous), the reward function, and the intentional omissions relative to `Gridworld`. For the base class that `Objectworld` inherits from, see [Gridworld](#3.1). For how this environment plugs into IRL algorithms, see [MDP Environments](#3).

---

## Overview

`Objectworld` is a grid-based MDP in which randomly placed coloured objects define the reward landscape. Each cell's reward depends on the proximity of objects with specific outer colours. The environment is described in Levine et al. 2011 and is used in the MaxEnt and Deep MaxEnt examples.

`Objectworld` extends `Gridworld` and reuses its transition model (`_transition_probability`) unchanged, while overriding `feature_vector`, `feature_matrix`, `reward`, and `generate_trajectories`. The `optimal_policy` methods are intentionally not implemented.

---

## Class Hierarchy

**Diagram: Class Inheritance and Responsibility Split**

```mermaid
classDiagram
    class Gridworld {
        +int grid_size
        +float wind
        +float discount
        +int n_states
        +int n_actions
        +ndarray transition_probability
        +_transition_probability(i, j, k) float
        +int_to_point(i) tuple
        +point_to_int(p) int
        +neighbouring(i, k) bool
        +generate_trajectories(n, length, policy, random_start)
        +optimal_policy(state_int) int
        +optimal_policy_deterministic(state_int) int
        +feature_vector(i, feature_map) ndarray
        +feature_matrix(feature_map) ndarray
        +reward(state_int) float
    }

    class Objectworld {
        +int n_objects
        +int n_colours
        +dict objects
        +feature_vector(i, discrete) ndarray
        +feature_matrix(discrete) ndarray
        +reward(state_int) float
        +generate_trajectories(n, length, policy)
        +optimal_policy() NotImplementedError
        +optimal_policy_deterministic() NotImplementedError
    }

    class OWObject {
        +int inner_colour
        +int outer_colour
    }

    Gridworld <|-- Objectworld
    Objectworld "1" --> "n_objects" OWObject : "objects dict"
```

Sources: [irl/mdp/objectworld.py:1-208](), [irl/mdp/gridworld.py:1-50]()

---

## OWObject

[irl/mdp/objectworld.py:16-39]()

`OWObject` is a plain data container with two integer fields:

| Field | Type | Description |
|---|---|---|
| `inner_colour` | `int` | Colour index for the object's inner region |
| `outer_colour` | `int` | Colour index for the object's outer region |

Colour values are in the range `[0, n_colours)`. The `outer_colour` is the only field that affects the reward function.

---

## Objectworld Constructor

[irl/mdp/objectworld.py:46-83]()

```
Objectworld(grid_size, n_objects, n_colours, wind, discount)
```

| Parameter | Type | Description |
|---|---|---|
| `grid_size` | `int` | Side length of the square grid; `n_states = grid_size²` |
| `n_objects` | `int` | Number of `OWObject` instances to place on the grid |
| `n_colours` | `int` | Number of distinct colour indices available |
| `wind` | `float` | Probability of a random action (stochasticity); inherited |
| `discount` | `float` | MDP discount factor γ; inherited |

**Initialization sequence:**

1. Calls `super().__init__(grid_size, wind, discount)` to build the base `Gridworld`, including precomputing `transition_probability`.
2. Overrides `self.actions` to add a **stay-in-place** action `(0, 0)`, making `n_actions = 5` instead of 4.
3. Generates `n_objects` `OWObject` instances with randomly sampled `inner_colour` and `outer_colour`, placing each at a unique `(x, y)` grid coordinate sampled without replacement.
4. Recomputes `self.transition_probability` using the inherited `_transition_probability` method (now with 5 actions).

**Object placement loop** [irl/mdp/objectworld.py:65-76](): A `while True` loop resamples `(x, y)` until the chosen coordinate is not already occupied, ensuring uniqueness. Objects are stored in `self.objects`, a `dict` mapping `(x, y)` tuples to `OWObject` instances.

Sources: [irl/mdp/objectworld.py:46-83]()

---

## Feature Encoding

[irl/mdp/objectworld.py:85-146]()

`feature_vector(i, discrete=True)` computes per-state features based on the Euclidean distances from state `i` to the nearest object of each colour. Both `inner_colour` and `outer_colour` distances are tracked independently.

### Distance Calculation

For a given state at grid coordinate `(sx, sy)`, the method iterates over every grid cell and, for any cell containing an object, records the minimum Euclidean distance to the nearest object of each inner and outer colour:

```
dist = math.hypot(x - sx, y - sy)
```

If a colour has no objects on the grid, its distance defaults to `0`.

### Discrete Mode (`discrete=True`)

**Feature vector length:** `2 × n_colours × grid_size`

For each colour `c` and each distance threshold `d` in `[1, grid_size]`, the feature vector contains a binary indicator:

- `1` if the nearest inner-colour-`c` object is closer than `d`
- `1` if the nearest outer-colour-`c` object is closer than `d`

This encodes a one-hot-style "distance band" representation: the number of `1`s for a given colour is the number of distance thresholds the nearest object falls within.

### Continuous Mode (`discrete=False`)

**Feature vector length:** `2 × n_colours`

The raw Euclidean distances are stored directly:
- Position `2c`: distance to nearest inner-colour-`c` object
- Position `2c+1`: distance to nearest outer-colour-`c` object

### Feature Mode Comparison

| Property | Discrete | Continuous |
|---|---|---|
| Vector length | `2 × n_colours × grid_size` | `2 × n_colours` |
| Values | Binary (`0` or `1`) | Real-valued (Euclidean distance) |
| Encodes | Distance bands (thresholded) | Raw distances |
| Used in | — | `maxent_objectworld.py`, `deep_maxent_objectworld.py` |

**Diagram: feature_vector structure for discrete and continuous modes**

```mermaid
block-beta
    columns 1
    block:discrete["discrete=True  (length = 2 * n_colours * grid_size)"]
        columns 4
        A["inner_c0 < 1"]
        B["outer_c0 < 1"]
        C["inner_c0 < 2"]
        D["outer_c0 < 2"]
        E["..."]
        F["inner_c1 < 1"]
        G["outer_c1 < 1"]
        H["..."]
    end
    block:continuous["discrete=False  (length = 2 * n_colours)"]
        columns 4
        I["dist_inner_c0"]
        J["dist_outer_c0"]
        K["dist_inner_c1"]
        L["dist_outer_c1"]
    end
```

Sources: [irl/mdp/objectworld.py:85-146]()

---

## Reward Function

[irl/mdp/objectworld.py:160-187]()

```
reward(state_int) -> float
```

The reward at state `state_int` depends only on the outer colours of nearby objects, using Manhattan-distance proximity checks:

| Condition | Reward |
|---|---|
| Within Manhattan distance ≤ 3 of any `outer_colour == 0` object **and** within Manhattan distance ≤ 2 of any `outer_colour == 1` object | `+1` |
| Within Manhattan distance ≤ 3 of any `outer_colour == 0` object only | `-1` |
| Neither condition | `0` |

The proximity check uses `itertools.product(range(-3, 4), range(-3, 4))` to enumerate all offsets `(dx, dy)` in a 7×7 window. For each offset the Manhattan distance `abs(dx) + abs(dy)` is compared against the relevant threshold.

**Diagram: Reward computation flow**

```mermaid
flowchart TD
    S["state_int"] --> xy["int_to_point: x, y"]
    xy --> scan["scan 7x7 window of offsets dx, dy"]
    scan --> c0check["abs(dx)+abs(dy) <= 3\nAND objects[x+dx,y+dy].outer_colour == 0"]
    scan --> c1check["abs(dx)+abs(dy) <= 2\nAND objects[x+dx,y+dy].outer_colour == 1"]
    c0check --> near_c0["near_c0 = True"]
    c1check --> near_c1["near_c1 = True"]
    near_c0 --> decision{"near_c0 AND near_c1?"}
    near_c1 --> decision
    decision -->|"both"| r1["return +1"]
    decision -->|"c0 only"| rm1["return -1"]
    decision -->|"neither"| r0["return 0"]
```

Sources: [irl/mdp/objectworld.py:160-187]()

---

## Trajectory Generation

[irl/mdp/objectworld.py:189-201]()

`Objectworld.generate_trajectories` delegates directly to the parent `Gridworld.generate_trajectories` with `random_start=True` hardcoded. This means each trajectory begins from a randomly chosen grid cell rather than always starting at `(0, 0)`.

The output format is the same as `Gridworld`: a NumPy array of shape `(n_trajectories, trajectory_length, 3)` with `(state_int, action_int, reward)` tuples at each step.

Sources: [irl/mdp/objectworld.py:189-201](), [irl/mdp/gridworld.py:244-291]()

---

## What Is Not Implemented

[irl/mdp/objectworld.py:203-208]()

Both `optimal_policy` and `optimal_policy_deterministic` raise `NotImplementedError`:

```
NotImplementedError: Optimal policy is not implemented for Objectworld.
```

Unlike `Gridworld`, which has a hand-coded heuristic policy leading to the goal corner, `Objectworld`'s reward landscape depends on random object placement and has no closed-form optimal policy. Callers must compute a policy externally using `value_iteration.find_policy` (see [Value Iteration](#4) and [MaxEnt Objectworld Example](#5.2)).

---

## Interface Summary

The table below summarises the full interface of `Objectworld`, noting which methods are inherited unchanged, overridden, or newly blocked.

| Member | Source | Notes |
|---|---|---|
| `n_states` | Inherited | `grid_size²` |
| `n_actions` | Overridden | `5` (adds stay action `(0,0)`) |
| `actions` | Overridden | `((1,0),(0,1),(-1,0),(0,-1),(0,0))` |
| `grid_size`, `wind`, `discount` | Inherited | From `Gridworld.__init__` |
| `n_objects`, `n_colours` | New | Set in `Objectworld.__init__` |
| `objects` | New | `dict[(x,y) → OWObject]` |
| `transition_probability` | Recomputed | Uses inherited `_transition_probability`; recomputed with 5 actions |
| `int_to_point`, `point_to_int` | Inherited | Unchanged |
| `neighbouring` | Inherited | Unchanged |
| `feature_vector(i, discrete)` | Overridden | Colour-distance encoding |
| `feature_matrix(discrete)` | Overridden | Stacks `feature_vector` for all states |
| `reward(state_int)` | Overridden | Proximity-based; `outer_colour` only |
| `generate_trajectories(n, l, policy)` | Overridden | Forces `random_start=True` |
| `average_reward` | Inherited | Unchanged |
| `optimal_policy` | Blocked | Raises `NotImplementedError` |
| `optimal_policy_deterministic` | Blocked | Raises `NotImplementedError` |

Sources: [irl/mdp/objectworld.py:1-208](), [irl/mdp/gridworld.py:1-291]()

---

# Page: Value Iteration

# Value Iteration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [irl/value_iteration.py](irl/value_iteration.py)

</details>



This page documents `irl/value_iteration.py`, which provides three standalone functions for solving MDPs: evaluating a fixed policy, computing the optimal value function, and deriving a policy from a value function. These utilities are used internally by the IRL algorithms (particularly `maxent.irl` and `linear_irl.large_irl`) and can also be called directly from example scripts when a ground-truth policy is needed.

For background on the MDP concepts referenced here (state, action, discount factor, transition probability), see [Key Concepts](#1.1). For how `find_policy` is used in the MaxEnt IRL pipeline, see [Maximum Entropy IRL](#2.1).

---

## Module Overview

The module implements iterative dynamic programming based on Sutton & Barto (1998). All three functions operate on a common set of inputs.

**Common parameters:**

| Parameter | Type | Description |
|---|---|---|
| `n_states` | `int` | Total number of MDP states |
| `n_actions` | `int` | Total number of actions |
| `transition_probabilities` | `ndarray (n_states, n_actions, n_states)` | `tp[s, a, s']` = probability of reaching `s'` from `s` under action `a` |
| `reward` | `ndarray (n_states,)` | Reward associated with each state |
| `discount` | `float` | Discount factor γ ∈ [0, 1) |
| `threshold` | `float` | Convergence criterion; iteration stops when max change < threshold (default `1e-2`) |

Sources: [irl/value_iteration.py:1-37]()

---

## Functions

### `value` — Policy Evaluation

[irl/value_iteration.py:10-37]()

Evaluates a **fixed, deterministic** policy using iterative policy evaluation (the policy version of the Bellman equation).

**Signature:**
```
value(policy, n_states, transition_probabilities, reward, discount, threshold=1e-2)
```

**Additional parameter:**

| Parameter | Type | Description |
|---|---|---|
| `policy` | `list[int]` | Action index for each state (length `n_states`) |

**Algorithm:** Initializes `v = zeros(n_states)`. Each sweep applies the Bellman expectation backup for the fixed action `policy[s]`:

$$V(s) \leftarrow \sum_{s'} P(s' \mid s, \pi(s)) \left[ R(s') + \gamma V(s') \right]$$

Iteration continues until the maximum per-state change falls below `threshold`. Returns the converged value vector.

**Returns:** `ndarray (n_states,)` — value of each state under the given policy.

---

### `optimal_value` — Value Iteration

[irl/value_iteration.py:39-70]()

Computes the **optimal value function** V* by repeatedly applying the Bellman optimality operator.

**Signature:**
```
optimal_value(n_states, n_actions, transition_probabilities, reward, discount, threshold=1e-2)
```

**Algorithm:** Initializes `v = zeros(n_states)`. Each sweep takes the max over all actions:

$$V(s) \leftarrow \max_{a} \sum_{s'} P(s' \mid s, a) \left[ R(s') + \gamma V(s') \right]$$

This is implemented via `np.dot(tp, reward + discount*v)` for each `(s, a)` pair [irl/value_iteration.py:62-63](). Iteration continues until the maximum absolute change falls below `threshold`.

**Returns:** `ndarray (n_states,)` — optimal value for each state.

---

### `find_policy` — Policy Derivation

[irl/value_iteration.py:72-111]()

Derives a policy from an optimal value function. Can return either a **stochastic** (soft) policy or a **deterministic** (greedy) policy.

**Signature:**
```
find_policy(n_states, n_actions, transition_probabilities, reward, discount,
            threshold=1e-2, v=None, stochastic=True)
```

**Additional parameters:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `v` | `ndarray (n_states,)` or `None` | `None` | Pre-computed value function; if `None`, `optimal_value` is called internally |
| `stochastic` | `bool` | `True` | If `True`, returns action probabilities; if `False`, returns greedy action indices |

**Stochastic policy (default):** Computes Q-values using equation 9.2 from Ziebart's thesis [irl/value_iteration.py:95-103]():

$$Q(s, a) = \sum_{s'} P(s' \mid s, a) \left[ R(s') + \gamma V^*(s') \right]$$

Then converts to probabilities via softmax, with a numerical stability shift before exponentiating:

```
Q -= Q.max(axis=1)          # subtract row max for stability
Q = exp(Q) / exp(Q).sum()   # row-wise softmax
```

Returns: `ndarray (n_states, n_actions)` — probability distribution over actions per state.

**Deterministic policy:** For each state, picks the action that maximises the Bellman expectation [irl/value_iteration.py:105-110]().

Returns: `ndarray (n_states,)` — greedy action index per state.

---

## Convergence Behaviour

All three functions share the same convergence loop structure: iterate until `max |v_old(s) - v_new(s)| < threshold`.

**Threshold trade-offs:**

| Threshold | Effect |
|---|---|
| Smaller (e.g. `1e-4`) | More accurate value function; more iterations required |
| Default (`1e-2`) | Balanced; sufficient for most IRL use cases |
| Larger (e.g. `0.1`) | Faster but may yield inaccurate policies |

Sources: [irl/value_iteration.py:26-36](), [irl/value_iteration.py:57-68]()

---

## Relationships to Other Modules

**Diagram: Call graph from IRL algorithms into `value_iteration`**

```mermaid
graph TD
    me["maxent.irl"] -->|"calls find_policy\n(stochastic=True)"| fp["find_policy()"]
    me -->|"calls find_expected_svf\nwhich calls find_policy"| fp
    lirl["linear_irl.large_irl"] -->|"calls optimal_value\nper feature dimension"| ov["optimal_value()"]
    examples["maxent_objectworld.py\ndeep_maxent_objectworld.py"] -->|"calls find_policy\nto build ground-truth policy"| fp
    fp -->|"calls if v is None"| ov
    ov -->|"internally uses"| vi_loop["Bellman optimality loop\ntransition_probabilities · (reward + discount·v)"]
    fp -->|"stochastic=True"| q["Q-value softmax\n(Ziebart eq. 9.2)"]
    fp -->|"stochastic=False"| greedy["argmax over actions"]
```

Sources: [irl/value_iteration.py:72-111](), [README.md:70-78]()

---

**Diagram: Function signatures and data shapes**

```mermaid
graph LR
    subgraph inputs["Inputs"]
        pol["policy\nlist[int] len=n_states"]
        tp["transition_probabilities\nndarray (n_states, n_actions, n_states)"]
        r["reward\nndarray (n_states,)"]
        disc["discount\nfloat"]
        thresh["threshold\nfloat default=1e-2"]
        v_in["v (optional)\nndarray (n_states,)"]
        stoch["stochastic\nbool default=True"]
    end

    subgraph functions["Functions in value_iteration.py"]
        val["value(policy, n_states,\ntransition_probabilities,\nreward, discount, threshold)"]
        optval["optimal_value(n_states, n_actions,\ntransition_probabilities,\nreward, discount, threshold)"]
        fp["find_policy(n_states, n_actions,\ntransition_probabilities,\nreward, discount, threshold,\nv, stochastic)"]
    end

    subgraph outputs["Outputs"]
        v_out["v\nndarray (n_states,)"]
        vstar["v*\nndarray (n_states,)"]
        stoch_pol["Q (softmax)\nndarray (n_states, n_actions)"]
        det_pol["policy\nndarray (n_states,) int"]
    end

    pol --> val
    tp --> val
    r --> val
    disc --> val
    thresh --> val
    val --> v_out

    tp --> optval
    r --> optval
    disc --> optval
    thresh --> optval
    optval --> vstar

    tp --> fp
    r --> fp
    disc --> fp
    thresh --> fp
    v_in -->|"skips optimal_value\nif provided"| fp
    stoch --> fp
    fp -->|"stochastic=True"| stoch_pol
    fp -->|"stochastic=False"| det_pol
```

Sources: [irl/value_iteration.py:10-111]()

---

## Unit Test (Built-in)

The module includes a self-test at the bottom [irl/value_iteration.py:113-131]() that:

1. Constructs a 3×3 `Gridworld` with `wind=0.3`, `discount=0.9`.
2. Extracts the deterministic optimal policy from `gw.optimal_policy_deterministic`.
3. Evaluates it with `value()`, asserting specific expected values.
4. Calls `optimal_value()` and asserts it matches the policy-evaluated result.

This confirms that for a correct deterministic optimal policy, `value` and `optimal_value` produce the same result.

Sources: [irl/value_iteration.py:113-131]()

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/deep_maxent_objectworld.py](examples/deep_maxent_objectworld.py)
- [examples/experiments.py](examples/experiments.py)
- [examples/lp_gridworld.py](examples/lp_gridworld.py)
- [examples/lp_large_gridworld.py](examples/lp_large_gridworld.py)
- [examples/maxent_gridworld.py](examples/maxent_gridworld.py)
- [examples/maxent_objectworld.py](examples/maxent_objectworld.py)

</details>



The `examples/` directory contains six runnable scripts that demonstrate each IRL algorithm against one or both MDP environments. This page is an index: it describes what each script does, lists its default parameters, and notes key structural differences between them.

For detailed walkthroughs of individual scripts, see the child pages linked in the table below. For documentation on the underlying IRL algorithms, see [IRL Algorithms](#2). For documentation on the MDP environments, see [MDP Environments](#3).

---

## Overview

Each example script follows the same high-level pipeline: construct an MDP, derive a policy and generate trajectories, run an IRL algorithm, and plot the recovered reward against the ground truth.

**Example scripts and their entry points:**

| File | `main()` signature | Algorithm | Environment | Child page |
|---|---|---|---|---|
| `examples/maxent_gridworld.py` | `main(grid_size, discount, n_trajectories, epochs, learning_rate)` | MaxEnt | Gridworld | [5.1](#5.1) |
| `examples/maxent_objectworld.py` | `main(grid_size, discount, n_objects, n_colours, n_trajectories, epochs, learning_rate)` | MaxEnt | Objectworld | [5.2](#5.2) |
| `examples/deep_maxent_objectworld.py` | `main(grid_size, discount, n_objects, n_colours, n_trajectories, epochs, learning_rate, structure)` | Deep MaxEnt | Objectworld | [5.3](#5.3) |
| `examples/lp_gridworld.py` | `main(grid_size, discount)` | LP (small) | Gridworld | [5.4](#5.4) |
| `examples/lp_large_gridworld.py` | `main(grid_size, discount)` | LP (large) | Gridworld | [5.4](#5.4) |
| `examples/experiments.py` | four test functions (no top-level `main`) | MaxEnt + Deep MaxEnt | Gridworld + Objectworld | [5.5](#5.5) |

---

## Default Parameters

Each script hard-codes default parameters in its `if __name__ == '__main__'` block. The table below lists them for quick reference.

| Script | Parameter | Default |
|---|---|---|
| `maxent_gridworld.py` | `grid_size` | `5` |
| | `discount` | `0.01` |
| | `n_trajectories` | `20` |
| | `epochs` | `200` |
| | `learning_rate` | `0.01` |
| | `wind` (internal) | `0.3` |
| | `trajectory_length` (internal) | `3 * grid_size` |
| `maxent_objectworld.py` | `grid_size` | `10` |
| | `discount` | `0.9` |
| | `n_objects` | `15` |
| | `n_colours` | `2` |
| | `n_trajectories` | `20` |
| | `epochs` | `50` |
| | `learning_rate` | `0.01` |
| | `wind` (internal) | `0.3` |
| | `trajectory_length` (internal) | `8` |
| `deep_maxent_objectworld.py` | `grid_size` | `10` |
| | `discount` | `0.9` |
| | `n_objects` | `15` |
| | `n_colours` | `2` |
| | `n_trajectories` | `20` |
| | `epochs` | `50` |
| | `learning_rate` | `0.01` |
| | `structure` | `(3, 3)` |
| | `l1`, `l2` (internal) | `0`, `0` |
| `lp_gridworld.py` | `grid_size` | `5` |
| | `discount` | `0.2` |
| `lp_large_gridworld.py` | `grid_size` | `10` |
| | `discount` | `0.9` |
| `experiments.py` (`__main__`) | `grid_size` | `16` or `32` |
| | `n_objects` | `25` or `50` |
| | `n_colours` | `2` |
| | `discrete` | `False` |
| | `l1`, `l2` | `0`, `0` |
| | `epochs` | `150` or `250` |
| | `structure` | `(3, 3)` |
| | `n` (repetitions) | `10` or `5` |

Sources: [examples/maxent_gridworld.py:49-50](), [examples/maxent_objectworld.py:56-57](), [examples/deep_maxent_objectworld.py:62-63](), [examples/lp_gridworld.py:44-45](), [examples/lp_large_gridworld.py:57-58](), [examples/experiments.py:402-404]()

---

## Script Relationships and Pipeline

The diagram below maps each example script to the specific `irl` package functions it calls, the MDP class it uses, and what it outputs.

**Diagram: Example scripts to code entity mapping**

```mermaid
graph TD
    subgraph "examples/"
        me_gw["maxent_gridworld.py"]
        me_ow["maxent_objectworld.py"]
        dme_ow["deep_maxent_objectworld.py"]
        lp_gw["lp_gridworld.py"]
        lp_large["lp_large_gridworld.py"]
        exp["experiments.py"]
    end

    subgraph "irl/mdp/"
        GW["Gridworld"]
        OW["Objectworld"]
    end

    subgraph "irl/"
        maxent_irl["maxent.irl()"]
        deep_maxent_irl["deep_maxent.irl()"]
        lp_irl["linear_irl.irl()"]
        large_irl["linear_irl.large_irl()"]
        find_policy["value_iteration.find_policy()"]
        vi_value["value_iteration.value()"]
        opt_val["value_iteration.optimal_value()"]
    end

    subgraph "output"
        plot["plt.pcolor heatmap\nground_r vs r"]
        evd["EVD metric\nmean / stdev"]
    end

    me_gw --> GW
    me_gw --> maxent_irl
    me_gw --> plot

    me_ow --> OW
    me_ow --> find_policy
    me_ow --> maxent_irl
    me_ow --> plot

    dme_ow --> OW
    dme_ow --> find_policy
    dme_ow --> deep_maxent_irl
    dme_ow --> plot

    lp_gw --> GW
    lp_gw --> lp_irl
    lp_gw --> plot

    lp_large --> GW
    lp_large --> vi_value
    lp_large --> large_irl
    lp_large --> plot

    exp --> GW
    exp --> OW
    exp --> find_policy
    exp --> opt_val
    exp --> vi_value
    exp --> maxent_irl
    exp --> deep_maxent_irl
    exp --> evd
```

Sources: [examples/maxent_gridworld.py:1-50](), [examples/maxent_objectworld.py:1-57](), [examples/deep_maxent_objectworld.py:1-63](), [examples/lp_gridworld.py:1-45](), [examples/lp_large_gridworld.py:1-58](), [examples/experiments.py:1-404]()

---

## Key Structural Differences Between Scripts

Not all example scripts are structurally identical. The diagram below highlights the most important divergences.

**Diagram: Policy derivation strategy per example script**

```mermaid
flowchart LR
    subgraph "Policy source"
        A["gw.optimal_policy\n(built-in method)"]
        B["gw.optimal_policy_deterministic\n(built-in method)"]
        C["value_iteration.find_policy\n(explicit call)"]
    end

    subgraph "Used by"
        me_gw2["maxent_gridworld.py"]
        lp_gw2["lp_gridworld.py\nlp_large_gridworld.py"]
        me_ow2["maxent_objectworld.py\ndeep_maxent_objectworld.py\nexperiments.py"]
    end

    A --> me_gw2
    B --> lp_gw2
    C --> me_ow2
```

The key differences are:

- **`maxent_gridworld.py`** uses `gw.optimal_policy` directly as a callable. Gridworld has a built-in stochastic policy method, so no explicit value iteration call is needed at the example level.

- **`lp_gridworld.py`** and **`lp_large_gridworld.py`** use `gw.optimal_policy_deterministic`, which returns a single integer action per state. The LP algorithms take a policy array, not a callable.

- **`maxent_objectworld.py`**, **`deep_maxent_objectworld.py`**, and **`experiments.py`** must call `value_iteration.find_policy` explicitly because `Objectworld.optimal_policy` raises `NotImplementedError`. The ground reward is computed first, then used to derive a policy for trajectory generation.

- **`lp_large_gridworld.py`** runs a separate `value_iteration.value` call per feature dimension to precompute per-feature value functions before calling `linear_irl.large_irl`. This is unique to the large-state-space LP variant.

- **`deep_maxent_objectworld.py`** passes a `structure` tuple that controls the hidden layer dimensions of the neural network reward function. The other objectworld examples have no such parameter.

- **`experiments.py`** does not produce interactive plots. Instead it saves PNG files and returns numerical EVD (Expected Value Difference) results. It is the only script that benchmarks two algorithms head-to-head.

Sources: [examples/maxent_gridworld.py:30-37](), [examples/maxent_objectworld.py:37-44](), [examples/deep_maxent_objectworld.py:42-50](), [examples/lp_gridworld.py:30-32](), [examples/lp_large_gridworld.py:33-45](), [examples/experiments.py:47-103]()

---

## Feature Matrix Mode by Script

The `feature_matrix()` method accepts different arguments depending on the environment. The following table summarises what each script requests.

| Script | Environment | `feature_matrix()` call | Notes |
|---|---|---|---|
| `maxent_gridworld.py` | Gridworld | `gw.feature_matrix()` | Default feature map (`ident`) |
| `maxent_objectworld.py` | Objectworld | `ow.feature_matrix(discrete=False)` | Continuous (Euclidean distance) features |
| `deep_maxent_objectworld.py` | Objectworld | `ow.feature_matrix(discrete=False)` | Continuous features |
| `lp_gridworld.py` | Gridworld | *(not used — LP over raw state rewards)* | `linear_irl.irl` does not take a feature matrix |
| `lp_large_gridworld.py` | Gridworld | `gw.feature_matrix()` | One `value` call per feature dimension |
| `experiments.py` (gw) | Gridworld | `gw.feature_matrix(feature_map)` | `feature_map` is a parameter |
| `experiments.py` (ow) | Objectworld | `ow.feature_matrix(discrete)` | `discrete` is a parameter |

Sources: [examples/maxent_gridworld.py:34](), [examples/maxent_objectworld.py:42](), [examples/deep_maxent_objectworld.py:47](), [examples/lp_large_gridworld.py:36-41](), [examples/experiments.py:46](), [examples/experiments.py:199]()

---

## Child Pages

| Page | Title | What it covers |
|---|---|---|
| [5.1](#5.1) | MaxEnt Gridworld Example | `maxent_gridworld.py` step by step |
| [5.2](#5.2) | MaxEnt Objectworld Example | `maxent_objectworld.py`, explicit `find_policy` usage |
| [5.3](#5.3) | Deep MaxEnt Objectworld Example | `deep_maxent_objectworld.py`, `structure` parameter, Theano dependency |
| [5.4](#5.4) | Linear Programming Gridworld Examples | Both `lp_gridworld.py` and `lp_large_gridworld.py` |
| [5.5](#5.5) | Experiments | `experiments.py`, EVD metric, benchmark methodology |

---

# Page: MaxEnt Gridworld Example

# MaxEnt Gridworld Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/maxent_gridworld.py](examples/maxent_gridworld.py)
- [irl/maxent.py](irl/maxent.py)
- [irl/mdp/gridworld.py](irl/mdp/gridworld.py)

</details>



This page walks through `examples/maxent_gridworld.py`, which demonstrates Maximum Entropy IRL on a stochastic gridworld. It covers the default parameters, how the environment and trajectories are constructed, what is passed to the IRL algorithm, and how the result is visualized.

For details on the MaxEnt IRL algorithm itself, see [Maximum Entropy IRL](#2.1). For the Gridworld MDP internals, see [Gridworld](#3.1). For other example scripts, see [Examples](#5).

---

## Default Parameters

The script's entry point calls `main` with the following hardcoded defaults:

[examples/maxent_gridworld.py:49-50]()

| Parameter | Default | Description |
|---|---|---|
| `grid_size` | `5` | Grid is 5×5 = 25 states |
| `discount` | `0.01` | MDP discount factor |
| `n_trajectories` | `20` | Expert trajectories sampled |
| `epochs` | `200` | Gradient descent iterations |
| `learning_rate` | `0.01` | Step size for alpha update |

Two additional parameters are derived inside `main` rather than exposed as arguments:

| Derived Variable | Value | Description |
|---|---|---|
| `wind` | `0.3` | Probability of random action at each step |
| `trajectory_length` | `3 * grid_size` | Steps per trajectory (15 for default grid) |

[examples/maxent_gridworld.py:27-28]()

---

## Pipeline Overview

**Diagram: Data Flow in `maxent_gridworld.main`**

```mermaid
flowchart TD
    params["Parameters\ngrid_size=5, wind=0.3, discount=0.01\nn_trajectories=20, epochs=200, lr=0.01"]

    params --> gw["Gridworld(grid_size, wind, discount)"]

    gw -->|"gw.transition_probability\nshape (25, 4, 25)"| tp["transition_probability"]
    gw -->|"gw.feature_matrix()\nshape (25, 25)"| fm["feature_matrix"]
    gw -->|"gw.reward(s) for s in range(25)"| gr["ground_r\nshape (25,)"]
    gw -->|"gw.optimal_policy"| pol["optimal_policy\ncallable: state_int -> action_int"]

    pol --> gentraj["gw.generate_trajectories(n_trajectories, trajectory_length, policy)\nshape (20, 15, 3)"]
    gentraj --> traj["trajectories\nshape (T=20, L=15, 3)"]

    traj --> irl["maxent.irl(feature_matrix, n_actions, discount,\ntransition_probability, trajectories, epochs, learning_rate)"]
    fm --> irl
    tp --> irl
    params --> irl

    irl --> r["r\nshape (25,) recovered reward"]

    gr -->|"plt.pcolor — evaluation only"| viz["Side-by-side pcolor plot"]
    r --> viz
```

Sources: [examples/maxent_gridworld.py:14-47]()

---

## Step-by-Step Walkthrough

### 1. Construct the Gridworld

```python
gw = gridworld.Gridworld(grid_size, wind, discount)
```

[examples/maxent_gridworld.py:30]()

This creates a `Gridworld` instance from `irl/mdp/gridworld.py`. During `__init__`, the full `transition_probability` tensor of shape `(n_states, n_actions, n_states)` is precomputed and stored as `gw.transition_probability`.

- `n_states = grid_size ** 2` → 25 states
- `n_actions = 4` (up, right, down, left)
- `wind = 0.3` means each step has a 30% chance of a random action instead

[irl/mdp/gridworld.py:16-36]()

---

### 2. Generate Expert Trajectories

```python
trajectories = gw.generate_trajectories(n_trajectories, trajectory_length, gw.optimal_policy)
```

[examples/maxent_gridworld.py:31-33]()

`gw.optimal_policy` is a method that maps a `state_int` to an action. For states not at the grid boundary, it returns a random integer from `{0, 1}` (move right or move up). Near the boundary it becomes deterministic.

[irl/mdp/gridworld.py:213-229]()

`generate_trajectories` starts each trajectory from state `(0, 0)` (bottom-left corner) and runs for `trajectory_length` steps. The returned array has shape `(n_trajectories, trajectory_length, 3)`, where the three values per step are `(state_int, action_int, reward)`.

[irl/mdp/gridworld.py:244-291]()

> **Note:** The wind stochasticity is applied again inside `generate_trajectories` — the policy is only consulted when a random check does not trigger wind. This means trajectories reflect genuine stochastic dynamics.

---

### 3. Compute the Feature Matrix

```python
feature_matrix = gw.feature_matrix()
```

[examples/maxent_gridworld.py:34]()

Called without arguments, this uses the default `feature_map="ident"` (identity map). Each state's feature vector is a one-hot vector of length `n_states`. The result is a `(25, 25)` identity-like matrix where `feature_matrix[i, i] = 1`.

[irl/mdp/gridworld.py:71-84]()

The identity feature map means the IRL algorithm is learning a separate reward weight `alpha[i]` for every state, so the recovered reward vector is unconstrained.

---

### 4. Compute Ground Truth Reward (Evaluation Only)

```python
ground_r = np.array([gw.reward(s) for s in range(gw.n_states)])
```

[examples/maxent_gridworld.py:35]()

`gw.reward(s)` returns `1` only for the terminal state (state index `n_states - 1`, the top-right corner) and `0` for all other states.

[irl/mdp/gridworld.py:179-189]()

**`ground_r` is never passed to `maxent.irl`.** It is computed only for the visualization comparison at the end. This is a deliberate design choice: the IRL algorithm receives only trajectories and the MDP structure — it never sees the true reward.

---

### 5. Run MaxEnt IRL

```python
r = maxent.irl(feature_matrix, gw.n_actions, discount,
    gw.transition_probability, trajectories, epochs, learning_rate)
```

[examples/maxent_gridworld.py:36-37]()

**Diagram: Inputs and Outputs of `maxent.irl`**

```mermaid
flowchart LR
    fm["feature_matrix\nshape (25, 25)\nident feature map"]
    na["n_actions = 4"]
    disc["discount = 0.01"]
    tp["transition_probability\nshape (25, 4, 25)"]
    traj["trajectories\nshape (20, 15, 3)"]
    ep["epochs = 200"]
    lr["learning_rate = 0.01"]

    fm --> irl["maxent.irl()"]
    na --> irl
    disc --> irl
    tp --> irl
    traj --> irl
    ep --> irl
    lr --> irl

    irl --> r["r\nshape (25,)\nrecovered reward weights"]
```

Sources: [irl/maxent.py:15-55]()

Inside `maxent.irl`, the following steps occur each epoch:

1. Compute `r = feature_matrix.dot(alpha)` — the current reward estimate.
2. Call `find_expected_svf(...)` → `expected_svf`, which uses `value_iteration.find_policy` internally.
3. Compute gradient: `grad = feature_expectations - feature_matrix.T.dot(expected_svf)`.
4. Update: `alpha += learning_rate * grad`.

[irl/maxent.py:46-53]()

The gradient pushes the model's expected state visitation frequencies to match the empirical frequencies observed in the trajectories.

---

### 6. Visualize Results

```python
plt.subplot(1, 2, 1)
plt.pcolor(ground_r.reshape((grid_size, grid_size)))
plt.colorbar()
plt.title("Groundtruth reward")
plt.subplot(1, 2, 2)
plt.pcolor(r.reshape((grid_size, grid_size)))
plt.colorbar()
plt.title("Recovered reward")
plt.show()
```

[examples/maxent_gridworld.py:39-47]()

Both `ground_r` and `r` are reshaped from `(n_states,)` flat vectors into `(grid_size, grid_size)` 2D grids for the `pcolor` heatmap. The expected output is a high-value region near the top-right corner in both plots.

---

## Key Design Decisions

**Diagram: What the IRL Algorithm Sees vs. Does Not See**

```mermaid
flowchart TD
    subgraph "Passed to maxent.irl"
        fm2["feature_matrix\nshape (25, 25)"]
        tp2["transition_probability\nshape (25, 4, 25)"]
        traj2["trajectories\nshape (20, 15, 3)"]
        na2["n_actions, discount, epochs, learning_rate"]
    end

    subgraph "Never Passed to maxent.irl"
        gr2["ground_r — true reward"]
        pol2["gw.optimal_policy — policy callable"]
    end

    fm2 --> maxentirl["maxent.irl()"]
    tp2 --> maxentirl
    traj2 --> maxentirl
    na2 --> maxentirl

    gr2 -->|"used only for\nplt.pcolor visualization"| viz2["Visualization"]
    pol2 -->|"used only for\ngw.generate_trajectories"| traj2
```

Sources: [examples/maxent_gridworld.py:14-47]()

The separation is intentional: MaxEnt IRL is an algorithm for *inferring* reward from behavior. Passing the true reward to it would defeat the purpose.

---

## Summary of Function Calls

| Step | Call | Source File | Return Shape |
|---|---|---|---|
| Create MDP | `Gridworld(grid_size, wind, discount)` | `irl/mdp/gridworld.py` | object |
| Sample trajectories | `gw.generate_trajectories(20, 15, gw.optimal_policy)` | `irl/mdp/gridworld.py` | `(20, 15, 3)` |
| Get feature matrix | `gw.feature_matrix()` | `irl/mdp/gridworld.py` | `(25, 25)` |
| Get ground truth | `gw.reward(s)` × 25 | `irl/mdp/gridworld.py` | `(25,)` |
| Run IRL | `maxent.irl(...)` | `irl/maxent.py` | `(25,)` |
| Visualize | `plt.pcolor(...)` | matplotlib | — |

Sources: [examples/maxent_gridworld.py:14-47](), [irl/maxent.py:15-55](), [irl/mdp/gridworld.py:16-291]()

---

# Page: MaxEnt Objectworld Example

# MaxEnt Objectworld Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/maxent_objectworld.py](examples/maxent_objectworld.py)
- [irl/maxent.py](irl/maxent.py)
- [irl/mdp/objectworld.py](irl/mdp/objectworld.py)
- [irl/value_iteration.py](irl/value_iteration.py)

</details>



## Purpose and Scope

This page documents `examples/maxent_objectworld.py`, which applies the Maximum Entropy IRL algorithm to the Objectworld MDP. The key distinctions from the gridworld case are:

- **No built-in optimal policy**: `Objectworld` raises `NotImplementedError` for `optimal_policy`, so the script calls `value_iteration.find_policy` explicitly.
- **Continuous feature encoding**: `feature_matrix(discrete=False)` is used, yielding raw Euclidean distances rather than binary distance-band indicators.

For background on the MaxEnt IRL algorithm itself, see [Maximum Entropy IRL](#2.1). For the gridworld equivalent of this example, see [MaxEnt Gridworld Example](#5.1). For the Objectworld MDP internals, see [Objectworld](#3.2).

---

## Default Parameters

The script's entry point calls `main` with the following hard-coded defaults:

[examples/maxent_objectworld.py:57-57]()

| Parameter | Default | Description |
|---|---|---|
| `grid_size` | `10` | Side length of the square grid |
| `discount` | `0.9` | MDP discount factor |
| `n_objects` | `15` | Number of randomly placed objects |
| `n_colours` | `2` | Number of distinct object colours |
| `n_trajectories` | `20` | Expert trajectories sampled |
| `epochs` | `50` | Gradient descent iterations |
| `learning_rate` | `0.01` | Gradient descent step size |
| `wind` *(fixed)* | `0.3` | Probability of a random action |
| `trajectory_length` *(fixed)* | `8` | Steps per trajectory |

`wind` and `trajectory_length` are set inside `main` and are not exposed as arguments.

Sources: [examples/maxent_objectworld.py:15-57]()

---

## Pipeline Overview

**Diagram: Full data pipeline for `maxent_objectworld.py`**

```mermaid
flowchart TD
    params["Parameters\ngrid_size=10, discount=0.9\nn_objects=15, n_colours=2\nwind=0.3, trajectory_length=8"]

    params --> ow["ow = Objectworld(grid_size, n_objects, n_colours, wind, discount)"]

    ow -->|"ow.reward(s) for s in range(ow.n_states)"| ground_r["ground_r: ndarray shape (n_states,)"]
    ow -->|"ow.transition_probability"| tp["transition_probability\nshape (n_states, n_actions, n_states)"]
    ow -->|"ow.feature_matrix(discrete=False)"| fm["feature_matrix\nshape (n_states, 2*n_colours)"]

    ground_r --> find_policy["find_policy(n_states, n_actions,\ntransition_probability, ground_r,\ndiscount, stochastic=False)"]
    tp --> find_policy

    find_policy --> policy["policy: ndarray shape (n_states,)\ndeterministic action index per state"]

    policy -->|"lambda s: policy[s]"| gen_traj["ow.generate_trajectories(\nn_trajectories, trajectory_length, policy)"]
    ow --> gen_traj

    gen_traj --> trajectories["trajectories\nshape (n_trajectories, trajectory_length, 2)"]

    trajectories --> maxent_irl["maxent.irl(feature_matrix, n_actions, discount,\ntransition_probability, trajectories,\nepochs, learning_rate)"]
    fm --> maxent_irl
    tp --> maxent_irl

    maxent_irl --> r["r: recovered reward\nshape (n_states,)"]

    ground_r -->|"evaluation only"| viz["plt.pcolor side-by-side\nground_r vs r"]
    r --> viz
```

Sources: [examples/maxent_objectworld.py:15-54]()

---

## Step-by-Step Walkthrough

### 1. Construct the Objectworld

```
ow = objectworld.Objectworld(grid_size, n_objects, n_colours, wind, discount)
```

[examples/maxent_objectworld.py:34-35]()

The `Objectworld` constructor:
- Inherits grid structure and `_transition_probability` from `Gridworld`.
- Randomly places `n_objects` objects at unique grid positions. Each object gets a random `inner_colour` and `outer_colour` drawn from `range(n_colours)`.
- Pre-computes `self.transition_probability`, a `(n_states, n_actions, n_states)` array.
- Defines 5 actions (including a stay-in-place action `(0, 0)`), unlike the 4-action gridworld.

[irl/mdp/objectworld.py:46-83]()

---

### 2. Compute the Ground Truth Reward

```
ground_r = np.array([ow.reward(s) for s in range(ow.n_states)])
```

[examples/maxent_objectworld.py:36-36]()

The `reward` method returns:

| Condition | Reward |
|---|---|
| Within L1 distance ≤ 3 of a colour-0 object **and** within L1 distance ≤ 2 of a colour-1 object | `+1` |
| Within L1 distance ≤ 3 of a colour-0 object only | `-1` |
| All other states | `0` |

[irl/mdp/objectworld.py:160-187]()

`ground_r` is **never passed to `maxent.irl`**. It is used only to derive the policy for trajectory generation and as a visual reference in the output plot.

---

### 3. Compute the Policy via Explicit Value Iteration

This is the critical difference from the gridworld example. `Objectworld.optimal_policy` raises `NotImplementedError`:

[irl/mdp/objectworld.py:203-205]()

Therefore, the policy must be computed explicitly:

```
policy = find_policy(ow.n_states, ow.n_actions, ow.transition_probability,
                     ground_r, ow.discount, stochastic=False)
```

[examples/maxent_objectworld.py:37-38]()

`find_policy` with `stochastic=False` returns a 1D integer array of shape `(n_states,)` where each element is the greedy action index for that state. This is drawn from `value_iteration.find_policy`.

[irl/value_iteration.py:72-111]()

The policy is then adapted into a callable via `lambda s: policy[s]` for use in trajectory generation.

---

### 4. Generate Expert Trajectories

```
trajectories = ow.generate_trajectories(n_trajectories, trajectory_length,
                                        lambda s: policy[s])
```

[examples/maxent_objectworld.py:39-41]()

`Objectworld.generate_trajectories` delegates to `Gridworld.generate_trajectories` with `random_start=True`, meaning each trajectory begins at a randomly chosen state.

[irl/mdp/objectworld.py:189-201]()

The output is an array of shape `(n_trajectories, trajectory_length, 2)` containing `(state_int, action_int)` pairs per timestep. (The third column in the raw format is the reward, but MaxEnt IRL only uses state and action indices.)

---

### 5. Build the Continuous Feature Matrix

```
feature_matrix = ow.feature_matrix(discrete=False)
```

[examples/maxent_objectworld.py:42-42]()

With `discrete=False`, the feature vector for each state has dimension `2 * n_colours` (i.e. `4` with the default `n_colours=2`). Each entry is the raw Euclidean distance to the nearest object of each inner/outer colour combination.

Compare this to the `discrete=True` (default) mode, which produces a binary vector of length `2 * n_colours * grid_size` encoding whether any object of each colour is within distance `d` for each threshold `d` in `1..grid_size`.

[irl/mdp/objectworld.py:85-146]()

**Diagram: `feature_vector` output shape by mode**

```mermaid
graph LR
    fv["feature_vector(i, discrete)"]

    fv -->|"discrete=True"| disc["Binary vector\nlength = 2 * n_colours * grid_size\ne.g. 2*2*10 = 40 dims\nentry = 1 if nearest object of colour c\nis within distance d"]
    fv -->|"discrete=False"| cont["Continuous vector\nlength = 2 * n_colours\ne.g. 2*2 = 4 dims\nentry = Euclidean distance to\nnearest object of colour c"]
```

Sources: [irl/mdp/objectworld.py:85-158]()

---

### 6. Run MaxEnt IRL

```
r = maxent.irl(feature_matrix, ow.n_actions, discount,
    ow.transition_probability, trajectories, epochs, learning_rate)
```

[examples/maxent_objectworld.py:43-44]()

`maxent.irl` runs gradient descent on a weight vector `alpha` of dimension `d_states = 2 * n_colours`. The reward for each state is computed as `feature_matrix.dot(alpha)`. The gradient is:

```
grad = feature_expectations - feature_matrix.T.dot(expected_svf)
```

where `feature_expectations` is the empirical average feature vector across trajectories, and `expected_svf` is the model's expected state visitation frequency under the current policy.

[irl/maxent.py:15-55]()

The returned `r` is an array of shape `(n_states,)`.

---

### 7. Visualize Results

```
plt.subplot(1, 2, 1)
plt.pcolor(ground_r.reshape((grid_size, grid_size)))
plt.colorbar()
plt.title("Groundtruth reward")
plt.subplot(1, 2, 2)
plt.pcolor(r.reshape((grid_size, grid_size)))
plt.colorbar()
plt.title("Recovered reward")
plt.show()
```

[examples/maxent_objectworld.py:46-54]()

Both `ground_r` and `r` are reshaped from `(n_states,)` to `(grid_size, grid_size)` for 2D display. No quantitative metric is computed here; for EVD-based evaluation, see [Experiments](#5.5).

---

## Comparison: Objectworld vs Gridworld Example

**Diagram: Structural differences between `maxent_objectworld.py` and `maxent_gridworld.py`**

```mermaid
flowchart LR
    subgraph gridworld_example["maxent_gridworld.py"]
        gw_mdp["Gridworld(grid_size, wind, discount)"]
        gw_policy["gw.optimal_policy(s)\nbuilt-in method"]
        gw_fm["gw.feature_matrix()\nidentity / coord / proxi map"]
    end

    subgraph objectworld_example["maxent_objectworld.py"]
        ow_mdp["Objectworld(grid_size, n_objects, n_colours, wind, discount)"]
        ow_policy["find_policy(..., stochastic=False)\nexplicit call to value_iteration"]
        ow_fm["ow.feature_matrix(discrete=False)\ncontinuous Euclidean distances"]
    end

    gw_mdp -->|"has built-in"| gw_policy
    ow_mdp -->|"raises NotImplementedError"| ow_policy

    gw_policy --> maxent_irl_g["maxent.irl(...)"]
    ow_policy --> maxent_irl_o["maxent.irl(...)"]
```

| Aspect | Gridworld example | Objectworld example |
|---|---|---|
| MDP class | `Gridworld` | `Objectworld` |
| Policy source | `gw.optimal_policy(s)` | `find_policy(..., stochastic=False)` |
| Feature encoding | configurable (`ident`/`coord`/`proxi`) | `discrete=False` (Euclidean distances) |
| Feature dimension | `n_states` (ident), `2` (coord), etc. | `2 * n_colours` |
| n_actions | 4 | 5 (includes stay) |
| Reward structure | single goal state | proximity to coloured objects |

Sources: [examples/maxent_objectworld.py:1-57](), [irl/mdp/objectworld.py:56-59](), [irl/mdp/objectworld.py:203-208]()

---

# Page: Deep MaxEnt Objectworld Example

# Deep MaxEnt Objectworld Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/deep_maxent_objectworld.py](examples/deep_maxent_objectworld.py)
- [irl/deep_maxent.py](irl/deep_maxent.py)
- [irl/mdp/objectworld.py](irl/mdp/objectworld.py)

</details>



This page documents `examples/deep_maxent_objectworld.py`: its default parameters, the full data pipeline it executes, and how it differs from the standard MaxEnt objectworld example. The script demonstrates Deep Maximum Entropy IRL on the Objectworld MDP using a neural network reward function backed by Theano.

- For the underlying algorithm details, see [Deep Maximum Entropy IRL](#2.2).
- For the MaxEnt (non-deep) objectworld example, see [MaxEnt Objectworld Example](#5.2).
- For the Objectworld environment itself, see [Objectworld](#3.2).

---

## Purpose

The script runs Deep MaxEnt IRL on an Objectworld MDP, recovers a reward function using a configurable neural network, and displays a side-by-side heatmap comparing the ground-truth reward to the recovered reward.

---

## Default Parameters

The script's entry point [examples/deep_maxent_objectworld.py:62-63]() calls `main` with these defaults:

| Parameter | Default | Role |
|---|---|---|
| `grid_size` | `10` | Grid dimensions (10×10 = 100 states) |
| `discount` | `0.9` | MDP discount factor |
| `n_objects` | `15` | Number of objects placed in the world |
| `n_colours` | `2` | Number of object colours |
| `n_trajectories` | `20` | Expert trajectories to sample |
| `epochs` | `50` | AdaGrad gradient descent steps |
| `learning_rate` | `0.01` | AdaGrad step size |
| `structure` | `(3, 3)` | Hidden layer sizes of the reward network |

Additionally, `main` hard-codes [examples/deep_maxent_objectworld.py:35-37]():

| Name | Value | Role |
|---|---|---|
| `wind` | `0.3` | Probability of random action |
| `trajectory_length` | `8` | Steps per trajectory |
| `l1` | `0` | L1 regularization weight |
| `l2` | `0` | L2 regularization weight |

---

## Pipeline Overview

**Diagram: Data Flow in `deep_maxent_objectworld.main`**

```mermaid
flowchart TD
    P["Parameters\ngrid_size, discount, n_objects,\nn_colours, n_trajectories, epochs,\nlearning_rate, structure"]

    P --> OW["objectworld.Objectworld\n(grid_size, n_objects, n_colours, wind, discount)"]

    OW -->|"ow.reward(s) for each s"| GR["ground_r\nndarray shape (n_states,)\nfor visualization only"]
    OW -->|"ow.transition_probability"| TP["transition_probability\nshape (n_states, n_actions, n_states)"]
    OW -->|"ow.feature_matrix(discrete=False)"| FM["feature_matrix\nshape (n_states, 2*n_colours)\ncontinuous Euclidean distances"]

    GR --> FP["value_iteration.find_policy\n(n_states, n_actions, transition_probability,\nground_r, discount, stochastic=False)"]
    TP --> FP
    FP --> POL["policy\nndarray shape (n_states,)\ndeterministic"]

    POL --> GT["ow.generate_trajectories\n(n_trajectories, trajectory_length, lambda s: policy[s])"]
    GT --> T["trajectories\nshape (T, L, 3)"]

    T --> IRL["deep_maxent.irl\n(structure_full, feature_matrix, n_actions,\ndiscount, transition_probability,\ntrajectories, epochs, learning_rate, l1, l2)"]
    FM --> IRL
    TP --> IRL

    IRL --> R["r\nndarray shape (n_states,)\nrecovered reward"]

    GR --> VIZ["plt.pcolor heatmaps\nside-by-side comparison"]
    R --> VIZ
```

Sources: [examples/deep_maxent_objectworld.py:1-63]()

---

## Step-by-Step Walkthrough

### 1. Environment Setup

```
ow = objectworld.Objectworld(grid_size, n_objects, n_colours, wind, discount)
```
[examples/deep_maxent_objectworld.py:39-40]()

An `Objectworld` instance is created. On construction, `n_objects` objects are placed at random grid positions, each assigned random `inner_colour` and `outer_colour` integers drawn from `[0, n_colours)`. The `transition_probability` tensor (shape `n_states × n_actions × n_states`) is precomputed immediately. See [irl/mdp/objectworld.py:46-83]().

### 2. Ground-Truth Reward

```
ground_r = np.array([ow.reward(s) for s in range(ow.n_states)])
```
[examples/deep_maxent_objectworld.py:41]()

`ow.reward(s)` returns `1` if state `s` is within Manhattan distance 3 of a colour-0 object **and** within distance 2 of a colour-1 object, `-1` if only near colour-0, and `0` otherwise [irl/mdp/objectworld.py:160-187](). `ground_r` is used only for visualization; it is **never** passed to the IRL algorithm.

### 3. Policy via Explicit Value Iteration

Because `Objectworld.optimal_policy` raises `NotImplementedError` [irl/mdp/objectworld.py:203-205](), the example explicitly calls `value_iteration.find_policy`:

```
policy = find_policy(ow.n_states, ow.n_actions, ow.transition_probability,
                     ground_r, ow.discount, stochastic=False)
```
[examples/deep_maxent_objectworld.py:42-43]()

`stochastic=False` returns a deterministic policy as a 1D index array. This is then used as `lambda s: policy[s]` when generating trajectories.

### 4. Trajectory Generation

[examples/deep_maxent_objectworld.py:44-46]()

`ow.generate_trajectories` delegates to `Gridworld.generate_trajectories` with `random_start=True` [irl/mdp/objectworld.py:189-201](). Each trajectory is a sequence of `(state, action, reward)` triples, producing an array of shape `(n_trajectories, trajectory_length, 3)`.

### 5. Feature Matrix

```
feature_matrix = ow.feature_matrix(discrete=False)
```
[examples/deep_maxent_objectworld.py:47]()

`discrete=False` produces **continuous** features: for each state, the feature vector holds the nearest Euclidean distance to each colour's inner-colour objects and outer-colour objects, giving a vector of length `2 * n_colours`. With `n_colours=2` the feature dimension is 4. [irl/mdp/objectworld.py:136-146]()

This contrasts with the `maxent_objectworld.py` example which also uses `discrete=False`, but here the continuous features feed directly into the neural network layers rather than into a linear weight vector.

### 6. Network Structure Construction

```
r = deep_maxent.irl((feature_matrix.shape[1],) + structure, ...)
```
[examples/deep_maxent_objectworld.py:48-50]()

The `structure` argument passed to `deep_maxent.irl` must include the **input dimension** as its first element. The script prepends `feature_matrix.shape[1]` (the feature dimension, e.g., `4`) to the user-supplied hidden layer tuple (e.g., `(3, 3)`), yielding a full structure like `(4, 3, 3)`.

**Diagram: Network Structure Interpretation**

```mermaid
flowchart LR
    subgraph "structure = (4, 3, 3)"
        IN["Input layer\ndim = feature_matrix.shape[1]\n= 2 * n_colours"]
        H1["Hidden layer 1\ndim = 3"]
        H2["Hidden layer 2\ndim = 3"]
        OUT["Output\nalpha dot phi_last\nscalar per state"]
    end
    IN -->|"W[0] shape (3,4), b[0] shape (3,1)\nsigmoid activation"| H1
    H1 -->|"W[1] shape (3,3), b[1] shape (3,1)\nsigmoid activation"| H2
    H2 -->|"alpha shape (1,3)"| OUT
```

Sources: [irl/deep_maxent.py:221-271](), [examples/deep_maxent_objectworld.py:48-50]()

### 7. IRL Call and Optimization

`deep_maxent.irl` [irl/deep_maxent.py:189-318]():

1. Wraps `transition_probability` and `trajectories` as Theano shared variables.
2. Initializes weight matrices `W`, bias vectors `b`, and output weights `α` from a normal distribution (default `initialisation="normal"`).
3. Builds a symbolic Theano computation graph for forward propagation → reward `r` → z-scored reward → expected SVF → gradient updates.
4. Runs AdaGrad optimization for `epochs` iterations, calling `train(feature_matrix)` each step.
5. Returns the final reward vector of shape `(n_states,)`.

Key symbolic objects inside `deep_maxent.irl`:

| Symbol | Shape | Role |
|---|---|---|
| `s_feature_matrix` | `(n_states, d_states)` | Theano symbolic input |
| `φs` | list of `(d_layer, n_states)` | Layer activations |
| `r` | `(n_states,)` | z-scored reward output |
| `svf` | `(n_states,)` | Empirical SVF from trajectories |
| `expected_svf` | `(n_states,)` | Symbolic expected SVF under current policy |
| `updates` | list | AdaGrad parameter update pairs |

L1 and L2 regularization are applied per-state inside `grad_for_state` [irl/deep_maxent.py:287-293](). In this example both are set to `0`.

### 8. Visualization

[examples/deep_maxent_objectworld.py:52-60]()

Both `ground_r` and the recovered `r` are reshaped to `(grid_size, grid_size)` and displayed as `plt.pcolor` heatmaps in a 1×2 subplot.

---

## Comparison with MaxEnt Objectworld Example

**Diagram: Structural Comparison of MaxEnt vs Deep MaxEnt Objectworld**

```mermaid
flowchart TD
    subgraph "maxent_objectworld.py"
        A1["Objectworld"]
        A2["find_policy (stochastic=False)"]
        A3["feature_matrix(discrete=False)"]
        A4["maxent.irl\n(feature_matrix, n_actions, discount,\ntransition_probability, trajectories,\nepochs, learning_rate)"]
        A5["reward shape (n_states,)"]
        A1 --> A2 --> A3 --> A4 --> A5
    end

    subgraph "deep_maxent_objectworld.py"
        B1["Objectworld"]
        B2["find_policy (stochastic=False)"]
        B3["feature_matrix(discrete=False)"]
        B4["deep_maxent.irl\n((feature_dim,)+structure, feature_matrix,\nn_actions, discount, transition_probability,\ntrajectories, epochs, learning_rate, l1, l2)"]
        B5["reward shape (n_states,)"]
        B1 --> B2 --> B3 --> B4 --> B5
    end
```

Sources: [examples/deep_maxent_objectworld.py:1-63]()

The scripts are structurally identical up to the IRL call. The key differences are:

| Aspect | MaxEnt Objectworld | Deep MaxEnt Objectworld |
|---|---|---|
| IRL function | `maxent.irl` | `deep_maxent.irl` |
| Reward parameterization | Linear weights over features | Neural network (`structure`) |
| Extra parameters | — | `structure`, `l1`, `l2` |
| Structure argument | None | `(feature_dim,) + hidden_layers` |
| Computation backend | NumPy | Theano (symbolic, optional GPU) |
| Regularization | None | L1 + L2 (both `0` by default here) |

---

## Theano Dependency Note

`deep_maxent.irl` builds its entire optimization loop as a Theano symbolic graph using `th.scan` for value iteration and SVF propagation [irl/deep_maxent.py:72-93]() [irl/deep_maxent.py:181-187](). This means:

- Theano must be installed and importable before running this example.
- Theano is no longer actively maintained; users on modern Python environments may need to install a fork (e.g., `Theano-PyMC`) or use an older Python/NumPy combination.
- The `FLOAT` type is determined by `th.config.floatX` [irl/deep_maxent.py:19](), which defaults to `float32`; mismatches with NumPy's default `float64` can cause type errors at graph compile time.
- GPU acceleration is available if a CUDA-capable device is configured in Theano.

---

# Page: Linear Programming Gridworld Examples

# Linear Programming Gridworld Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lp_gridworld.py](examples/lp_gridworld.py)
- [examples/lp_large_gridworld.py](examples/lp_large_gridworld.py)
- [irl/linear_irl.py](irl/linear_irl.py)
- [irl/value_iteration.py](irl/value_iteration.py)

</details>



This page documents the two LP-based IRL example scripts: [`examples/lp_gridworld.py`]() (small state space, direct reward LP) and [`examples/lp_large_gridworld.py`]() (large state space, feature-weight LP). Both use a `Gridworld` MDP environment and produce a side-by-side visualization of the ground-truth and recovered reward functions.

For details on the LP algorithm implementations themselves, see [Linear Programming IRL](#2.3). For the `Gridworld` MDP environment, see [Gridworld](#3.1). For value iteration utilities used in the large variant, see [Value Iteration](#4).

---

## Overview: Two Variants

The two scripts correspond to the two functions in `irl/linear_irl.py`:

| Script | Function Called | LP Variable | Default Grid Size | Default Discount |
|---|---|---|---|---|
| `lp_gridworld.py` | `linear_irl.irl()` | Per-state reward `R(s)` | 5 | 0.2 |
| `lp_large_gridworld.py` | `linear_irl.large_irl()` | Feature weights `α` | 10 | 0.9 |

Both scripts share the same structure: build a `Gridworld`, extract a deterministic optimal policy, run LP IRL, and plot the result.

**Data flow diagram: lp_gridworld.py pipeline**

```mermaid
flowchart TD
    P["grid_size=5, discount=0.2, wind=0.3"]
    P --> GW["Gridworld(grid_size, wind, discount)"]
    GW --> GR["ground_r\nnp.array([gw.reward(s) for s in range(gw.n_states)])"]
    GW --> POL["policy\n[gw.optimal_policy_deterministic(s) for s in range(gw.n_states)]"]
    GW --> TP["gw.transition_probability\nshape (n_states, n_actions, n_states)"]
    POL --> IRL["linear_irl.irl(n_states, n_actions, transition_probability, policy, discount, Rmax=1, l1=5)"]
    TP --> IRL
    IRL --> R["r: reward vector shape (n_states,)"]
    R --> VIZ["plt.pcolor — side-by-side heatmaps"]
    GR --> VIZ
```

Sources: [examples/lp_gridworld.py:14-45](), [irl/linear_irl.py:13-98]()

---

## lp_gridworld.py — Small State Space

### Parameters

[examples/lp_gridworld.py:14-45]()

| Parameter | Source | Value |
|---|---|---|
| `grid_size` | `main()` argument | `5` (default) |
| `discount` | `main()` argument | `0.2` (default) |
| `wind` | hardcoded | `0.3` |
| `trajectory_length` | hardcoded | `3 * grid_size` (unused) |
| `Rmax` | positional arg to `irl()` | `1` |
| `l1` | positional arg to `irl()` | `5` |

> **Note:** `trajectory_length` is computed but never used in this script. LP IRL does not require trajectory data — it only requires a pre-computed policy.

### The `linear_irl.irl()` Call

```
r = linear_irl.irl(gw.n_states, gw.n_actions, gw.transition_probability,
        policy, gw.discount, 1, 5)
```

[examples/lp_gridworld.py:31-32]()

The last two positional arguments are **unnamed in the call site**. Their roles are:

| Position | Parameter Name | Value | Role |
|---|---|---|---|
| 6 | `Rmax` | `1` | Bounds each reward: `-Rmax ≤ R(s) ≤ Rmax` |
| 7 | `l1` | `5` | L1 regularization weight in the LP objective |

The LP objective minimizes `-sum(z_s) + l1 * sum(R_s)`, where `z_s` are slack variables encoding the policy advantage margins. See [irl/linear_irl.py:51-52]() for the `c` vector construction.

### Policy Source

The policy is a **deterministic** optimal policy from `Gridworld`:

```python
policy = [gw.optimal_policy_deterministic(s) for s in range(gw.n_states)]
```

[examples/lp_gridworld.py:30]()

This produces a list of action integers (one per state), not a stochastic probability matrix. `linear_irl.irl()` expects this format.

### Output and Visualization

[examples/lp_gridworld.py:34-42]()

The recovered reward `r` has shape `(n_states,)`. It is reshaped to `(grid_size, grid_size)` for `plt.pcolor` display alongside the ground-truth reward array `ground_r`.

---

## lp_large_gridworld.py — Large State Space

### Parameters

[examples/lp_large_gridworld.py:16-55]()

| Parameter | Source | Value |
|---|---|---|
| `grid_size` | `main()` argument | `10` (default) |
| `discount` | `main()` argument | `0.9` (default) |
| `wind` | hardcoded | `0.3` |

The larger grid (100 states vs. 25) and higher discount motivate the feature-weight formulation.

### Per-Feature Value Function Precomputation

The key distinguishing step in this script is that `large_irl()` requires a value function computed **for each feature dimension independently**:

```python
feature_matrix = gw.feature_matrix()
values = []
for dim in range(feature_matrix.shape[1]):
    reward = feature_matrix[:, dim]
    values.append(value(policy, gw.n_states, gw.transition_probability,
                        reward, gw.discount))
values = np.array(values)
```

[examples/lp_large_gridworld.py:36-42]()

- `feature_matrix` has shape `(n_states, D)` where `D` is the feature dimension count.
- For each feature dimension `dim`, the column `feature_matrix[:, dim]` is treated as a reward vector.
- `value()` from `irl/value_iteration.py` evaluates the **fixed policy** under that per-feature reward.
- The resulting `values` array has shape `(D, n_states)`: the `(i, j)`th entry is the value of state `j` under feature `i` as the reward.

This matrix is passed directly as the first argument to `large_irl()`.

**Data flow diagram: lp_large_gridworld.py pipeline**

```mermaid
flowchart TD
    P["grid_size=10, discount=0.9, wind=0.3"]
    P --> GW["Gridworld(grid_size, wind, discount)"]
    GW --> GR["ground_r\nnp.array([gw.reward(s)])"]
    GW --> POL["policy\n[gw.optimal_policy_deterministic(s)]"]
    GW --> FM["feature_matrix\nshape (n_states, D)"]
    GW --> TP["gw.transition_probability\nshape (n_states, n_actions, n_states)"]
    FM --> LOOP["for dim in range(D):\n  reward = feature_matrix[:, dim]\n  values.append(value(policy, ..., reward, discount))"]
    POL --> LOOP
    TP --> LOOP
    LOOP --> V["values: ndarray shape (D, n_states)"]
    V --> LIRL["linear_irl.large_irl(values, transition_probability, feature_matrix, n_states, n_actions, policy)"]
    TP --> LIRL
    FM --> LIRL
    POL --> LIRL
    LIRL --> ALPHA["alpha: feature weights shape (D,)"]
    ALPHA --> R["r = np.dot(feature_matrix, -alpha)\nshape (n_states,)"]
    R --> VIZ["plt.pcolor — side-by-side heatmaps"]
    GR --> VIZ
```

Sources: [examples/lp_large_gridworld.py:35-55](), [irl/linear_irl.py:135-229](), [irl/value_iteration.py:10-37]()

### The `linear_irl.large_irl()` Call

```python
r = linear_irl.large_irl(values, gw.transition_probability,
                    feature_matrix, gw.n_states, gw.n_actions, policy)
```

[examples/lp_large_gridworld.py:44-45]()

Internally, `large_irl()` calls `v_tensor()` [irl/linear_irl.py:100-133]() to compute advantage differences per state and action pair, then solves an LP for the feature weight vector `alpha`. The returned reward is:

```
r = np.dot(feature_matrix, -alpha)
```

[irl/linear_irl.py:229]()

No `Rmax` or `l1` parameters exist in `large_irl()`. The feature weights are bounded to `[-1, 1]` via the `G` and `h` constraint matrices [irl/linear_irl.py:194-218]().

---

## Function and Module Relationships

**Code-entity relationship diagram**

```mermaid
graph TD
    subgraph "examples/"
        LPG["lp_gridworld.py\nmain(grid_size=5, discount=0.2)"]
        LPLG["lp_large_gridworld.py\nmain(grid_size=10, discount=0.9)"]
    end

    subgraph "irl/mdp/gridworld.py"
        GW["Gridworld(grid_size, wind, discount)"]
        OPD["optimal_policy_deterministic(s)"]
        FM["feature_matrix()"]
        TP["transition_probability"]
        RWD["reward(s)"]
    end

    subgraph "irl/linear_irl.py"
        IRL["irl(n_states, n_actions, transition_probability, policy, discount, Rmax, l1)"]
        LIRL["large_irl(value, transition_probability, feature_matrix, n_states, n_actions, policy)"]
        VT["v_tensor(value, transition_probability, feature_dimension, n_states, n_actions, policy)"]
        T_helper["T(a, s) — inner helper function"]
    end

    subgraph "irl/value_iteration.py"
        VAL["value(policy, n_states, transition_probabilities, reward, discount)"]
    end

    LPG --> GW
    LPG --> OPD
    LPG --> TP
    LPG --> RWD
    LPG --> IRL
    IRL --> T_helper

    LPLG --> GW
    LPLG --> OPD
    LPLG --> TP
    LPLG --> RWD
    LPLG --> FM
    LPLG --> VAL
    LPLG --> LIRL
    LIRL --> VT
```

Sources: [examples/lp_gridworld.py:1-45](), [examples/lp_large_gridworld.py:1-58](), [irl/linear_irl.py:1-229](), [irl/value_iteration.py:10-37]()

---

## Key Differences Summary

| Aspect | `lp_gridworld.py` | `lp_large_gridworld.py` |
|---|---|---|
| IRL function | `linear_irl.irl()` | `linear_irl.large_irl()` |
| LP variables | Per-state rewards `R(s)` | Feature weights `α` |
| Requires `feature_matrix` | No | Yes |
| Requires value functions | No | Yes — one per feature dimension |
| `Rmax` parameter | `1` (explicit) | Not applicable |
| `l1` parameter | `5` (explicit) | Not applicable |
| Reward output | Direct from LP | `feature_matrix @ -alpha` |
| Trajectory data used | No | No |
| Default grid size | 5 (25 states) | 10 (100 states) |

---

## Notes

- Neither script generates or uses expert trajectories. LP IRL only requires the **optimal policy**, not demonstrations. This distinguishes it from MaxEnt and Deep MaxEnt IRL (see [Maximum Entropy IRL](#2.1)).
- The `trajectory_length` variable in both scripts is computed but never used. It is vestigial.
- `lp_large_gridworld.py` imports `value` directly: `from irl.value_iteration import value` [examples/lp_large_gridworld.py:14](). This is the policy-evaluation function, not optimal value iteration.
- The `Gridworld` default feature map is `'ident'` (identity/one-hot). For a 5×5 grid this yields `D=25` features; for a 10×10 grid, `D=100` features. The large IRL formulation scales with `D` rather than with `n_states²`.

---

# Page: Experiments

# Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/experiments.py](examples/experiments.py)
- [irl/deep_maxent.py](irl/deep_maxent.py)
- [irl/maxent.py](irl/maxent.py)
- [irl/value_iteration.py](irl/value_iteration.py)

</details>



This page documents `examples/experiments.py`, which provides benchmarking functions that compare the MaxEnt and Deep MaxEnt IRL algorithms against each other using the Expected Value Difference (EVD) metric. It covers both Gridworld and Objectworld environments, supports single-run and multi-run modes, and produces reward/policy/value heatmap outputs.

For background on the MaxEnt IRL algorithm itself, see [Maximum Entropy IRL](#2.1). For the Deep MaxEnt algorithm, see [Deep Maximum Entropy IRL](#2.2). For information on the EVD function available in `maxent.py`, see [Maximum Entropy IRL](#2.1).

---

## Purpose

The script answers the question: *does recovering a reward with IRL produce a policy that performs nearly as well as the true optimal policy?* It does this by:

1. Constructing an MDP environment with a known ground-truth reward.
2. Generating expert trajectories from the optimal policy under that reward.
3. Running both MaxEnt and Deep MaxEnt IRL on those trajectories.
4. Evaluating the recovered reward's induced policy against the ground-truth reward using EVD.

---

## Expected Value Difference (EVD)

EVD is the primary evaluation metric. For a recovered reward `r_hat`, it is computed as:

```
EVD = optimal_V · p_start_state − recovered_V · p_start_state
```

where:

| Symbol | Meaning |
|---|---|
| `optimal_V` | Value function of the **optimal policy** under the **ground-truth reward** |
| `recovered_V` | Value function of the **recovered policy** under the **ground-truth reward** |
| `p_start_state` | Empirical start-state distribution from the expert trajectories |

A lower EVD means the recovered reward induces a policy closer to optimal. An EVD of zero means perfect recovery (in terms of expected value).

Note: `maxent.py` contains a standalone `expected_value_difference` function [irl/maxent.py:208-235]() that computes this same quantity, but `experiments.py` computes it inline in each test function rather than calling that helper.

Sources: [examples/experiments.py:56-103](), [irl/maxent.py:208-235]()

---

## Functions Overview

**Call graph showing function relationships:**

```mermaid
flowchart TD
    main["__main__\nexamples/experiments.py:402-404"]
    test_ow_over["test_ow_over_samples\n(grid_size, n_objects, n_colours,\ndiscrete, l1, l2, epochs, structure, n)"]
    test_gw_over["test_gw_over_samples\n(grid_size, feature_map,\nepochs, structure, n)"]
    test_ow_once["test_ow_once\n(grid_size, n_objects, n_colours,\ndiscrete, l1, l2, n_samples, epochs, structure)"]
    test_gw_once["test_gw_once\n(grid_size, feature_map,\nn_samples, epochs, structure)"]

    main -->|"calls twice"| test_ow_over
    test_ow_over -->|"calls n times per n_samples"| test_ow_once
    test_gw_over -->|"calls n times per n_samples"| test_gw_once
```

Sources: [examples/experiments.py:20-404]()

---

## `test_gw_once`

[examples/experiments.py:20-166]()

Runs one trial of MaxEnt and Deep MaxEnt on a single Gridworld instance and returns both EVDs.

### Fixed internal parameters

| Parameter | Value |
|---|---|
| `wind` | `0.3` |
| `discount` | `0.9` |
| `learning_rate` | `0.01` |
| `trajectory_length` | `3 * grid_size` |

### Pipeline

**Data flow inside `test_gw_once`:**

```mermaid
flowchart TD
    params["grid_size, wind=0.3,\ndiscount=0.9"]
    gw["Gridworld(grid_size, wind, discount)"]
    fm["feature_matrix = gw.feature_matrix(feature_map)"]
    gr["ground_reward = [gw.reward(i) for i in range(gw.n_states)]"]
    op["optimal_policy = value_iteration.find_policy(...).argmax(axis=1)"]
    traj["trajectories = gw.generate_trajectories(n_samples, trajectory_length, optimal_policy.take)"]
    pss["p_start_state = bincount(trajectories[:,0,0]) / n"]
    ov["optimal_V = value_iteration.optimal_value(...)"]

    me_irl["maxent_reward = deep_maxent.irl(\n  structure=(feature_matrix.shape[1],), ...)"]
    me_pol["maxent_policy = find_policy(...).argmax(axis=1)"]
    me_val["maxent_V = value_iteration.value(maxent_policy, ..., ground_reward, ...)"]
    me_evd["maxent_EVD = optimal_V·p_start_state − maxent_V·p_start_state"]

    dme_irl["deep_maxent_reward = deep_maxent.irl(\n  structure=(d_features,)+structure, ...)"]
    dme_pol["deep_maxent_policy = find_policy(...).argmax(axis=1)"]
    dme_val["deep_maxent_V = value_iteration.value(deep_maxent_policy, ..., ground_reward, ...)"]
    dme_evd["deep_maxent_EVD = optimal_V·p_start_state − deep_maxent_V·p_start_state"]

    params --> gw --> fm & gr
    gr --> op --> traj --> pss
    gr --> ov
    fm & traj & gr --> me_irl --> me_pol --> me_val --> me_evd
    fm & traj & gr --> dme_irl --> dme_pol --> dme_val --> dme_evd
```

### MaxEnt vs Deep MaxEnt structure argument

Both algorithms are called via `deep_maxent.irl`. The distinction is in the `structure` argument:

| Algorithm | `structure` argument passed to `deep_maxent.irl` |
|---|---|
| MaxEnt | `(feature_matrix.shape[1],)` — input layer only, no hidden layers |
| Deep MaxEnt | `(feature_matrix.shape[1],) + structure` — input plus hidden layers |

This means MaxEnt here is a degenerate single-layer case of the Deep MaxEnt architecture, not the gradient-based `maxent.irl` from `maxent.py`.

### Output

Returns `(maxent_EVD, deep_maxent_EVD)` and saves a 3×3 grid PNG (`ground/maxent/deepmaxent` × `reward/policy/value`) via `plt.savefig`.

### Known issue

Line 56 references `ow.n_states` inside `test_gw_once`, where the environment variable is named `gw`. This is a name error that would raise `NameError` at runtime.

[examples/experiments.py:56-57]()

Sources: [examples/experiments.py:20-166]()

---

## `test_ow_once`

[examples/experiments.py:168-316]()

Runs one trial on an Objectworld instance. Structurally identical to `test_gw_once`, with these differences:

- Uses `Objectworld(grid_size, n_objects, n_colours, wind, discount)` instead of `Gridworld`.
- Accepts `l1` and `l2` regularization parameters, forwarded to both `deep_maxent.irl` calls.
- Deep MaxEnt uses a lower `learning_rate` of `0.005` (instead of `0.01`) [examples/experiments.py:240]().
- Feature matrix is generated as `ow.feature_matrix(discrete)` where `discrete` is a boolean flag.

### Fixed internal parameters

| Parameter | Value |
|---|---|
| `wind` | `0.3` |
| `discount` | `0.9` |
| `learning_rate` (MaxEnt) | `0.01` |
| `learning_rate` (Deep MaxEnt) | `0.005` |
| `trajectory_length` | `3 * grid_size` |

### Return value

Returns `(maxent_EVD, deep_maxent_EVD)` and saves a PNG file whose name encodes all parameters.

Sources: [examples/experiments.py:168-316]()

---

## `test_gw_over_samples`

[examples/experiments.py:318-356]()

Runs `test_gw_once` repeatedly over a fixed set of sample counts, accumulating EVD statistics.

### Sample counts tested

Hard-coded to `(32,)` — only one sample count is evaluated in the current implementation [examples/experiments.py:336]().

### Output format

Returns two lists, one for MaxEnt, one for Deep MaxEnt. Each list contains tuples:

```
(n_samples, mean_EVD, stdev_EVD)
```

Progress is printed to stdout after each iteration, flushed immediately for use in long-running processes.

Sources: [examples/experiments.py:318-356]()

---

## `test_ow_over_samples`

[examples/experiments.py:358-400]()

Runs `test_ow_once` repeatedly over multiple sample counts. This is the primary benchmarking function used in the `__main__` block.

### Sample counts tested

Hard-coded to `(32, 16, 8, 4)` [examples/experiments.py:381]().

### Output format

Returns two lists. Each list contains tuples with an extra `median` field compared to the gridworld variant:

```
(n_samples, mean_EVD, median_EVD, stdev_EVD)
```

The median is included to handle outlier robustness in objectworld experiments, where reward landscapes are more complex.

Sources: [examples/experiments.py:358-400]()

---

## `__main__` block

[examples/experiments.py:402-404]()

When run directly, the script executes two objectworld benchmark suites:

| Experiment | `grid_size` | `n_objects` | `n_colours` | `discrete` | `l1` | `l2` | `epochs` | `structure` | `n` |
|---|---|---|---|---|---|---|---|---|---|
| 16×16 Objectworld | 16 | 25 | 2 | `False` | 0 | 0 | 150 | `(3, 3)` | 10 |
| 32×32 Objectworld | 32 | 50 | 2 | `False` | 0 | 0 | 250 | `(3, 3)` | 5 |

`discrete=False` means the Objectworld uses continuous (Euclidean distance) feature vectors rather than discrete distance-band encodings. See [Objectworld](#3.2) for details on the two feature encoding modes.

Sources: [examples/experiments.py:402-404]()

---

## Full dependency graph

**Module and function dependencies across the experiment pipeline:**

```mermaid
flowchart LR
    expfile["examples/experiments.py"]

    subgraph envs["MDP Environments"]
        GW["Gridworld\nirl/mdp/gridworld.py"]
        OW["Objectworld\nirl/mdp/objectworld.py"]
    end

    subgraph algs["IRL Algorithms"]
        dme["deep_maxent.irl\nirl/deep_maxent.py"]
    end

    subgraph vi["Value Iteration"]
        fp["value_iteration.find_policy\nirl/value_iteration.py"]
        ov["value_iteration.optimal_value\nirl/value_iteration.py"]
        val["value_iteration.value\nirl/value_iteration.py"]
    end

    expfile -->|"instantiates"| GW
    expfile -->|"instantiates"| OW
    expfile -->|"calls (both MaxEnt and DeepMaxEnt modes)"| dme
    expfile -->|"calls"| fp
    expfile -->|"calls"| ov
    expfile -->|"calls"| val

    GW -->|"transition_probability,\nfeature_matrix,\ngenerate_trajectories"| expfile
    OW -->|"transition_probability,\nfeature_matrix,\ngenerate_trajectories"| expfile
    dme -->|"recovered reward vector"| expfile
    fp -->|"policy (argmax used)"| expfile
    ov -->|"optimal_V"| expfile
    val -->|"recovered_V"| expfile
```

Sources: [examples/experiments.py:1-18](), [irl/maxent.py:208-235](), [irl/value_iteration.py:1-111](), [irl/deep_maxent.py:189-318]()