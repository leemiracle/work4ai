<!-- source: DeepWiki mcp.deepwiki.com · repo Khrylx/PyTorch-RL · page 6 Utilities · fetched 2026-12-07 -->

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/ppo.py](core/ppo.py)
- [utils/__init__.py](utils/__init__.py)
- [utils/math.py](utils/math.py)
- [utils/replay_memory.py](utils/replay_memory.py)
- [utils/tools.py](utils/tools.py)
- [utils/torch.py](utils/torch.py)
- [utils/zfilter.py](utils/zfilter.py)

</details>



This page documents the `utils/` package: its public interface, the five modules it contains, and how each module is consumed by the training scripts and core algorithm implementations. For details on how the state normalizer interacts with sample collection, see [Agent and Sample Collection](#4.1). For how flat parameter utilities support TRPO's natural gradient computation, see [TRPO Step](#4.2).

---

## Package Interface

The package exposes all symbols from its five submodules through a single wildcard re-export in [utils/\_\_init\_\_.py:1-5]().

**Module manifest:**

| Module | File | Primary exports |
|---|---|---|
| PyTorch utilities | `utils/torch.py` | `get_flat_params_from`, `set_flat_params_to`, `compute_flat_grad`, `get_flat_grad_from`, `to_device`, tensor aliases |
| Math utilities | `utils/math.py` | `normal_entropy`, `normal_log_density` |
| Tools | `utils/tools.py` | `assets_dir` |
| State normalization | `utils/zfilter.py` | `RunningStat`, `ZFilter` |
| Experience storage | `utils/replay_memory.py` | `Transition`, `Memory` |

Any consumer can import everything with `from utils import *`, or import individual symbols from the submodule directly.

**Dependency diagram — where each utility module is consumed:**

```mermaid
graph TD
    utiltorch["utils/torch.py"]
    utilmath["utils/math.py"]
    utiltools["utils/tools.py"]
    utilzfilter["utils/zfilter.py"]
    utilmemory["utils/replay_memory.py"]

    trpo["core/trpo.py"]
    ppo["core/ppo.py"]
    a2c["core/a2c.py"]
    common["core/common.py"]
    agent["core/agent.py"]

    trpogym["examples/trpo_gym.py"]
    ppogym["examples/ppo_gym.py"]
    a2cgym["examples/a2c_gym.py"]
    gailgym["gail/gail_gym.py"]
    savetraj["gail/save_expert_traj.py"]

    utiltorch --> trpo
    utiltorch --> ppo
    utiltorch --> a2c
    utiltorch --> common
    utiltorch --> trpogym
    utiltorch --> ppogym
    utiltorch --> a2cgym

    utilmath --> trpo
    utilmath --> ppogym

    utiltools --> trpogym
    utiltools --> ppogym
    utiltools --> a2cgym
    utiltools --> gailgym
    utiltools --> savetraj

    utilzfilter --> trpogym
    utilzfilter --> ppogym
    utilzfilter --> a2cgym
    utilzfilter --> gailgym
    utilzfilter --> savetraj

    utilmemory --> agent
```

Sources: [utils/\_\_init\_\_.py:1-5](), [utils/torch.py:1-74](), [utils/math.py:1-14](), [utils/tools.py:1-5](), [utils/zfilter.py:1-68](), [utils/replay_memory.py:1-30]()

---

## PyTorch Parameter Utilities (`utils/torch.py`)

This module provides flat-vector operations on model parameters. TRPO's conjugate gradient solver and L-BFGS-B optimizer require treating all network parameters as a single contiguous vector; these functions handle the conversion in both directions.

**Function reference:**

| Function | Signature | Purpose |
|---|---|---|
| `get_flat_params_from` | `(model) → Tensor` | Concatenates all `model.parameters()` into one 1-D tensor |
| `set_flat_params_to` | `(model, flat_params)` | Slices `flat_params` back into each parameter's original shape |
| `compute_flat_grad` | `(output, inputs, filter_input_ids, retain_graph, create_graph) → Tensor` | Calls `torch.autograd.grad` and returns gradients as a single flat vector; zeroed for any id in `filter_input_ids` |
| `get_flat_grad_from` | `(inputs, grad_grad=False) → Tensor` | Reads `.grad` (or `.grad.grad` when `grad_grad=True`) from each parameter and concatenates |
| `to_device` | `(*args, device) → list` | Calls `.to(device)` on each tensor argument |

**Tensor type aliases** ([utils/torch.py:4-10]()):

```
tensor, DoubleTensor, FloatTensor, LongTensor, ByteTensor, ones, zeros
```

These are thin aliases for the corresponding `torch.*` names, imported so callers can write `FloatTensor(...)` without qualifying the module.

**`compute_flat_grad` detail:**

When `create_graph=True`, the function automatically sets `retain_graph=True` as well [utils/torch.py:51-52](). This is used by TRPO's Fisher-vector product computation, which needs second-order derivatives (gradient of a gradient). The `filter_input_ids` parameter allows excluding specific parameter indices from differentiation while still producing a zero-filled slot in the output vector for them [utils/torch.py:56-69]().

**Flat parameter flow in TRPO:**

```mermaid
flowchart LR
    model["policy_net\n(nn.Module)"]
    flat["flat_params\n(1-D Tensor)"]
    grad["flat_grad\n(1-D Tensor)"]

    get_flat_params_from["get_flat_params_from()"]
    set_flat_params_to["set_flat_params_to()"]
    compute_flat_grad["compute_flat_grad()"]
    cg["conjugate_gradients()"]
    linesearch["line_search()"]

    model -->|"all .parameters()"| get_flat_params_from --> flat
    flat --> linesearch
    model --> compute_flat_grad --> grad --> cg
    cg -->|"natural gradient step"| flat
    flat --> set_flat_params_to --> model
```

Sources: [utils/torch.py:1-74]()

---

## Math Utilities (`utils/math.py`)

Two functions for Gaussian distribution computations, used by the continuous policy network and TRPO:

| Function | Formula | Use |
|---|---|---|
| `normal_entropy` | `0.5 + 0.5 * log(2πσ²)` | Per-dimension entropy, summed across action dimensions |
| `normal_log_density` | `-(x-μ)²/(2σ²) - 0.5*log(2π) - log_std` | Log-probability of action `x` under N(μ, σ²), summed across action dimensions |

Both functions return a tensor of shape `(batch, 1)` via `.sum(1, keepdim=True)` [utils/math.py:8]() [utils/math.py:14]().

`normal_log_density` takes `log_std` and `std` as separate arguments because both are already computed by the policy network's forward pass, avoiding redundant operations.

Sources: [utils/math.py:1-14]()

---

## Tools (`utils/tools.py`)

A single function:

- **`assets_dir()`** — Returns the absolute path to the `assets/` directory at the repo root [utils/tools.py:4-5](). Computed relative to the location of `tools.py` itself, so it works regardless of the working directory from which a script is launched.

Used by training scripts to build paths for saving and loading model checkpoints and expert trajectories (e.g., `path.join(assets_dir(), 'learned_models', ...)`).

Sources: [utils/tools.py:1-5]()

---

## ZFilter and State Normalization (`utils/zfilter.py`)

For full documentation of `RunningStat` and `ZFilter`, see [ZFilter and Replay Memory](#6.2). A brief summary:

- **`RunningStat`** — Implements Welford's online algorithm to track running mean and variance of a fixed-shape array [utils/zfilter.py:7-42]().
- **`ZFilter`** — Wraps `RunningStat` to normalize observations: subtracts running mean, divides by running std, clips to ±10 [utils/zfilter.py:45-68](). The `fix` flag (set to `True` before evaluation or expert trajectory collection) freezes the statistics so they are not updated by new observations.

Every training script instantiates a `ZFilter` as `running_state` and passes it to the `Agent`. The same instance (with `fix=True`) is used during evaluation passes and serialized alongside the model checkpoint.

Sources: [utils/zfilter.py:1-68]()

---

## Replay Memory (`utils/replay_memory.py`)

For full documentation, see [ZFilter and Replay Memory](#6.2). A brief summary:

- **`Transition`** — A `namedtuple` with fields `state`, `action`, `mask`, `next_state`, `reward` [utils/replay_memory.py:7-8](). `mask` is `0` at episode termination and `1` otherwise, used by advantage estimation to zero out the bootstrapped value at terminal states.
- **`Memory`** — A list-backed store with three methods [utils/replay_memory.py:11-30]():
  - `push(*args)` — Appends a `Transition`.
  - `sample(batch_size=None)` — Returns all transitions (or a random subset) transposed into a single `Transition` of zipped tuples.
  - `append(new_memory)` — Concatenates another `Memory` instance in-place. Used by the `Agent` to merge per-worker memories.

**`Memory` usage in sample collection:**

```mermaid
sequenceDiagram
    participant W as "worker process"
    participant M as "Memory (per-worker)"
    participant MA as "Memory (aggregated)"
    participant AG as "Agent.collect_samples()"

    W ->> M: "push(state, action, mask, next_state, reward)"
    W ->> M: "push(...) × N steps"
    W -->> AG: "return Memory"
    AG ->> MA: "append(worker_memory)"
    MA -->> AG: "merged Memory"
    AG ->> MA: "sample() → Transition of tuples"
```

Sources: [utils/replay_memory.py:1-30]()

---

