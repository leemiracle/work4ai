<!-- source: DeepWiki mcp.deepwiki.com · repo MatthewJA/Inverse-Reinforcement-Learning · page 5 Examples · fetched 2026-12-07 -->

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

