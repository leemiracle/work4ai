<!-- source: DeepWiki mcp.deepwiki.com · repo MatthewJA/Inverse-Reinforcement-Learning · page 4 Value Iteration · fetched 2026-12-07 -->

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

