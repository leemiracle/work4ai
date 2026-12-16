<!-- source: DeepWiki mcp.deepwiki.com · repo Khrylx/PyTorch-RL · page 4 Core Components · fetched 2026-12-07 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/a2c.py](core/a2c.py)
- [core/agent.py](core/agent.py)
- [core/common.py](core/common.py)
- [core/ppo.py](core/ppo.py)
- [core/trpo.py](core/trpo.py)
- [utils/__init__.py](utils/__init__.py)
- [utils/math.py](utils/math.py)
- [utils/tools.py](utils/tools.py)

</details>



The `core/` directory contains the algorithmic building blocks that all training scripts in this repository use. This page provides an overview of the five modules in `core/`: `agent.py`, `trpo.py`, `ppo.py`, `a2c.py`, and `common.py`. It describes what each module exposes, what inputs it expects, and how the example scripts compose them into a full training loop.

For deep dives into individual components, see the sub-pages:
- Sample collection details: [Agent and Sample Collection](#4.1)
- TRPO algorithm internals: [TRPO Step](#4.2)
- PPO algorithm internals: [PPO Step](#4.3)
- A2C algorithm internals: [A2C Step](#4.4)
- Advantage estimation details: [Advantage Estimation](#4.5)

---

## Module Map

**Figure: core/ module structure and ownership**

```mermaid
graph TD
    examples["examples/\n(trpo_gym.py, ppo_gym.py, a2c_gym.py, gail_gym.py)"]

    agent["core/agent.py\nAgent, collect_samples()"]
    common["core/common.py\nestimate_advantages()"]
    trpo["core/trpo.py\ntrpo_step()"]
    ppo["core/ppo.py\nppo_step()"]
    a2c["core/a2c.py\na2c_step()"]

    examples -->|"calls .collect_samples()"| agent
    examples -->|"calls estimate_advantages()"| common
    examples -->|"calls trpo_step()"| trpo
    examples -->|"calls ppo_step()"| ppo
    examples -->|"calls a2c_step()"| a2c

    common -->|"imported by"| trpo
    common -->|"imported by"| ppo
    common -->|"imported by"| a2c
```

Sources: [core/agent.py:1-10](), [core/trpo.py:1-5](), [core/ppo.py:1-5](), [core/a2c.py:1-5](), [core/common.py:1-4]()

---

## Module Responsibilities

| Module | File | Public Interface | Role |
|---|---|---|---|
| Agent | `core/agent.py` | `Agent`, `collect_samples()`, `merge_log()` | Parallel trajectory collection |
| Advantage Estimation | `core/common.py` | `estimate_advantages()` | GAE computation |
| TRPO Step | `core/trpo.py` | `trpo_step()`, `conjugate_gradients()`, `line_search()` | Natural gradient policy update |
| PPO Step | `core/ppo.py` | `ppo_step()` | Clipped surrogate policy update |
| A2C Step | `core/a2c.py` | `a2c_step()` | Advantage actor-critic update |

---

## How a Training Loop Uses These Components

Every training script in `examples/` follows the same pattern: collect samples, estimate advantages, then call the appropriate step function. The components are designed so they can be swapped independently.

**Figure: Data flow through core/ in a single training iteration**

```mermaid
sequenceDiagram
    participant script as "examples/trpo_gym.py"
    participant agent as "Agent.collect_samples()"
    participant common as "estimate_advantages()"
    participant step as "trpo_step() / ppo_step() / a2c_step()"

    script->>agent: "min_batch_size, mean_action"
    agent-->>script: "batch (Transition), log"
    script->>script: "tensor(batch.state, batch.action, batch.reward, batch.mask)"
    script->>step: "value_net(states) → values"
    script->>common: "rewards, masks, values, gamma, tau, device"
    common-->>script: "advantages, returns"
    script->>step: "policy_net, value_net, states, actions, returns, advantages, ..."
    step-->>script: "updated policy_net and value_net in-place"
```

Sources: [core/agent.py:107-152](), [core/common.py:5-24](), [core/trpo.py:41-124](), [core/ppo.py:4-27](), [core/a2c.py:4-22]()

---

## Agent (`core/agent.py`)

The `Agent` class wraps the sample collection process. Its `collect_samples()` method spawns `num_threads - 1` worker processes using `multiprocessing.Process`, each running the standalone `collect_samples()` function, then collects the main-thread share itself. Results from all workers are merged via `merge_log()`.

**Key constructor parameters:**

| Parameter | Type | Purpose |
|---|---|---|
| `env` | gym.Env | Environment shared with workers (copied via fork) |
| `policy` | nn.Module | Policy network (moved to CPU before forking) |
| `device` | torch.device | Target device for policy after collection |
| `custom_reward` | callable or None | Overrides env reward (used by GAIL) |
| `running_state` | ZFilter or None | State normalizer applied per step |
| `num_threads` | int | Total threads including main |

The policy is transferred to CPU before spawning workers ([core/agent.py:119]()) because PyTorch shared memory over `fork` requires CPU tensors.

For full details, see [Agent and Sample Collection](#4.1).

Sources: [core/agent.py:107-152]()

---

## Advantage Estimation (`core/common.py`)

`estimate_advantages(rewards, masks, values, gamma, tau, device)` implements **Generalized Advantage Estimation (GAE)**. It performs a single reverse pass over the collected trajectory:

```
delta[i] = reward[i] + gamma * value[i+1] * mask[i] - value[i]
advantage[i] = delta[i] + gamma * tau * advantage[i+1] * mask[i]
```

- `mask` is `0` on terminal transitions and `1` otherwise, which zeros out the bootstrap from the next state at episode boundaries.
- Advantages are **normalized** (zero mean, unit std) before being returned.
- Computation runs on CPU regardless of the training device, then advantages and returns are moved to `device` before being returned ([core/common.py:6](), [core/common.py:23]()).

The function returns `(advantages, returns)` where `returns = values + advantages` (before normalization).

For full details, see [Advantage Estimation](#4.5).

Sources: [core/common.py:5-24]()

---

## Algorithm Step Functions

Each step function accepts the same core data tensors (`states`, `actions`, `returns`, `advantages`) plus network objects and optimizer/hyperparameter arguments. They update `policy_net` and `value_net` in-place and return nothing (except `trpo_step`, which returns a boolean `success` flag from the line search).

**Figure: Step function signatures and their unique parameters**

```mermaid
graph LR
    shared["Shared inputs:\npolicy_net, value_net\nstates, actions\nreturns, advantages\nl2_reg"]

    trpo_step["trpo_step()\n+ max_kl\n+ damping\n+ use_fim\nOptimizer: L-BFGS-B (value)\n         conjugate gradient (policy)"]
    ppo_step["ppo_step()\n+ optimizer_policy\n+ optimizer_value\n+ optim_value_iternum\n+ fixed_log_probs\n+ clip_epsilon\nOptimizer: Adam"]
    a2c_step["a2c_step()\n+ optimizer_policy\n+ optimizer_value\nOptimizer: Adam"]

    shared --> trpo_step
    shared --> ppo_step
    shared --> a2c_step
```

Sources: [core/trpo.py:41](), [core/ppo.py:4](), [core/a2c.py:4]()

### `trpo_step` (`core/trpo.py`)

- **Critic update:** Uses `scipy.optimize.fmin_l_bfgs_b` with `get_value_loss` (up to 25 iterations). L2 weight decay is applied manually inside the loss.
- **Policy update:** Computes the natural gradient via `conjugate_gradients` (10 steps) applied to the Fisher-vector product function (`Fvp_fim` or `Fvp_direct`), then scales the step to satisfy the `max_kl` constraint and performs a `line_search`.
- **Returns:** `True` if the line search accepted the step, `False` otherwise.

See [TRPO Step](#4.2).

Sources: [core/trpo.py:41-124]()

### `ppo_step` (`core/ppo.py`)

- **Critic update:** Runs `optim_value_iternum` gradient steps using `optimizer_value` (Adam). MSE loss plus manual L2 weight decay.
- **Policy update:** Computes the clipped surrogate objective using `fixed_log_probs` (computed before the update loop), applies gradient norm clipping at 40, and steps `optimizer_policy`.
- **Returns:** Nothing.

See [PPO Step](#4.3).

Sources: [core/ppo.py:4-27]()

### `a2c_step` (`core/a2c.py`)

- **Critic update:** Single gradient step with `optimizer_value`. MSE loss plus manual L2 weight decay.
- **Policy update:** Policy loss is `-(log_probs * advantages).mean()`. Gradient norm clipping at 40. Single step with `optimizer_policy`.
- **Returns:** Nothing.

See [A2C Step](#4.4).

Sources: [core/a2c.py:4-22]()

---

## Interface Contracts

All step functions expect tensors that are already on the correct device, already batched (shape `[T, ...]`), and already processed through `estimate_advantages`. The calling script is responsible for:

1. Converting `batch` (a named tuple from `Memory.sample()`) to tensors.
2. Running `value_net` forward to get `values` for advantage estimation.
3. For PPO: computing `fixed_log_probs` before the update epoch loop.

**Figure: Responsibilities split between caller and core/**

```mermaid
flowchart LR
    caller["Caller (examples/)"]
    core["core/ step functions"]

    caller -->|"tensor conversion\nbatch → states/actions/rewards/masks"| core
    caller -->|"value_net forward pass\n→ values"| core
    caller -->|"estimate_advantages()\n→ advantages, returns"| core
    caller -->|"fixed_log_probs (PPO only)"| core
    core -->|"in-place update\npolicy_net, value_net"| caller
```

Sources: [core/agent.py:107-152](), [core/common.py:5-24](), [core/ppo.py:4-27](), [core/trpo.py:41-124](), [core/a2c.py:4-22]()

---

## Dependencies on `utils/`

All `core/` modules import from the `utils/` package (see [Utilities](#6)):

| Import | Used in |
|---|---|
| `to_device` | `core/common.py`, `core/agent.py` |
| `get_flat_params_from`, `set_flat_params_to` | `core/trpo.py` |
| `compute_flat_grad`, `get_flat_grad_from` | `core/trpo.py` |
| `Memory` | `core/agent.py` |
| `tensor`, `zeros`, `ones` | `core/trpo.py`, `core/agent.py` |

Sources: [core/agent.py:1-7](), [core/trpo.py:1-3](), [core/common.py:1-3](), [utils/__init__.py:1-6]()

---

