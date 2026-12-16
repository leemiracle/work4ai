<!-- source: DeepWiki mcp.deepwiki.com · repo MatthewJA/Inverse-Reinforcement-Learning · page 2 IRL Algorithms · fetched 2026-12-07 -->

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

