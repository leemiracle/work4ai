<!-- source: DeepWiki mcp.deepwiki.com · repo Khrylx/PyTorch-RL · page 5 Neural Network Models · fetched 2026-12-07 -->

# Neural Network Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/mlp_critic.py](models/mlp_critic.py)
- [models/mlp_discriminator.py](models/mlp_discriminator.py)
- [models/mlp_policy.py](models/mlp_policy.py)
- [models/mlp_policy_disc.py](models/mlp_policy_disc.py)

</details>



This page describes the network architectures defined in the `models/` directory: their shared structural pattern, construction parameters, and the role each class plays in the training pipeline. For details on how policy networks interface with TRPO, PPO, and A2C algorithm steps, see [Policy Gradient Methods](#2). For how the discriminator is trained inside the GAIL loop, see [GAIL Training](#3.2).

---

## Overview

The `models/` directory contains four `nn.Module` subclasses, one for each functional role in the codebase:

| File | Class | Role |
|---|---|---|
| `models/mlp_policy.py` | `Policy` | Continuous action policy (Gaussian) |
| `models/mlp_policy_disc.py` | `DiscretePolicy` | Discrete action policy (categorical) |
| `models/mlp_critic.py` | `Value` | State value function (critic baseline) |
| `models/mlp_discriminator.py` | `Discriminator` | GAIL expert/agent classifier |

All four classes share the same structural pattern: a stack of fully-connected hidden layers (`affine_layers`) followed by a task-specific output head. The choice between `Policy` and `DiscretePolicy` is made at the top of each training script based on the `is_disc_action` flag or a separate script entry point (e.g., `ppo_gym_disc.py`).

---

## Shared MLP Architecture Pattern

Every model in `models/` is built from the same structural template:

1. A `nn.ModuleList` named `affine_layers` holding one `nn.Linear` per hidden layer.
2. An activation function (`tanh`, `relu`, or `sigmoid`) applied after each hidden layer.
3. A single output head `nn.Linear` with near-zero weight initialization.

**Near-zero output initialization** is applied to all output heads:

```
output_head.weight.data.mul_(0.1)
output_head.bias.data.mul_(0.0)
```

This produces near-zero initial outputs, which stabilizes early training by keeping the policy close to uniform and the value estimate close to zero.

**Architecture diagram:**

```mermaid
flowchart LR
    input["Input x"]
    subgraph affine_layers["affine_layers (ModuleList)"]
        L1["Linear(state_dim, h[0])"]
        A1["activation"]
        L2["Linear(h[0], h[1])"]
        A2["activation"]
    end
    head["Output Head\n(Linear + task-specific transform)"]
    output["Output"]
    input --> L1 --> A1 --> L2 --> A2 --> head --> output
```

Sources: [models/mlp_policy.py:17-26](), [models/mlp_critic.py:15-23](), [models/mlp_discriminator.py:15-23](), [models/mlp_policy_disc.py:17-25]()

---

## Construction Parameters

All four classes accept the same core constructor arguments:

| Parameter | Type | Default | Description |
|---|---|---|---|
| `hidden_size` | `tuple` | `(128, 128)` | Width of each hidden layer |
| `activation` | `str` | `'tanh'` | One of `'tanh'`, `'relu'`, `'sigmoid'` |

`Policy` additionally accepts `log_std` (default `0`) to initialize the `action_log_std` parameter.

The `affine_layers` list is built dynamically from `hidden_size`:

[models/mlp_policy.py:18-21]()

---

## Network Classes

### `Policy` — Continuous Action Policy

**File:** `models/mlp_policy.py`  
**Flag:** `is_disc_action = False`

`Policy` models a **Gaussian distribution** over actions. The MLP backbone produces an `action_mean` vector. A separate learnable parameter `action_log_std` (shape `(1, action_dim)`) represents state-independent log standard deviations.

**`forward(x)` outputs:**

| Return value | Description |
|---|---|
| `action_mean` | Mean of the Gaussian, shape `(batch, action_dim)` |
| `action_log_std` | Log std, broadcast to `(batch, action_dim)` |
| `action_std` | `exp(action_log_std)` |

`select_action(x)` samples from `Normal(action_mean, action_std)` using `torch.normal`.

Additional methods required by the TRPO step (see [TRPO Step](#4.2)):

- `get_kl(x)` — KL divergence from a detached copy of the current policy distribution.
- `get_log_prob(x, actions)` — log density under the current Gaussian, via `normal_log_density` from `utils/math`.
- `get_fim(x)` — returns the inverse covariance diagonal for the FIM-based Fisher-vector product.

Sources: [models/mlp_policy.py:1-70]()

---

### `DiscretePolicy` — Discrete Action Policy

**File:** `models/mlp_policy_disc.py`  
**Flag:** `is_disc_action = True`

`DiscretePolicy` replaces the Gaussian head with a **softmax categorical distribution** over `action_num` actions.

**`forward(x)` output:**

| Return value | Description |
|---|---|
| `action_prob` | Softmax probabilities, shape `(batch, action_num)` |

`select_action(x)` samples an action index via `action_prob.multinomial(1)`.

Additional methods:

- `get_kl(x)` — discrete KL: `sum(p0 * (log(p0) - log(p1)))`.
- `get_log_prob(x, actions)` — `log(prob)` for the chosen action via `.gather`.
- `get_fim(x)` — returns inverse probability vector for the Fisher-vector product.

Sources: [models/mlp_policy_disc.py:1-53]()

---

### `Value` — State Value Function

**File:** `models/mlp_critic.py`

`Value` maps a state to a **scalar estimate** of the state value. Its output head is `value_head = nn.Linear(last_dim, 1)`.

**`forward(x)` output:**

| Return value | Description |
|---|---|
| `value` | Scalar estimate per state, shape `(batch, 1)` |

It is instantiated in all three policy gradient training scripts and passed to `estimate_advantages` and the respective algorithm step functions as the critic baseline. See [Advantage Estimation](#4.5) and [Value Network](#5.2).

Sources: [models/mlp_critic.py:1-30]()

---

### `Discriminator` — GAIL Classifier

**File:** `models/mlp_discriminator.py`

`Discriminator` maps a concatenated `(state, action)` vector to a **probability in (0, 1)** via a sigmoid output. Its output head is named `logic = nn.Linear(last_dim, 1)`.

**`forward(x)` output:**

| Return value | Description |
|---|---|
| `prob` | `sigmoid(logic(x))`, shape `(batch, 1)` |

A value near 1 means the input looks like expert behavior; near 0 means agent behavior. The GAIL training loop uses `-log(D(s,a))` as a surrogate reward signal. See [GAIL Training](#3.2) and [Discriminator Network](#5.3).

Sources: [models/mlp_discriminator.py:1-30]()

---

## Class Relationship Diagram

The diagram below maps each class to its file, output type, and consumer.

```mermaid
flowchart TD
    subgraph models["models/"]
        P["Policy\nmlp_policy.py\nis_disc_action=False"]
        DP["DiscretePolicy\nmlp_policy_disc.py\nis_disc_action=True"]
        V["Value\nmlp_critic.py"]
        D["Discriminator\nmlp_discriminator.py"]
    end

    subgraph consumers["Consumers"]
        TRPO["trpo_step\ncore/trpo.py"]
        PPO["ppo_step\ncore/ppo.py"]
        A2C["a2c_step\ncore/a2c.py"]
        ADV["estimate_advantages\ncore/common.py"]
        GAIL["gail_gym.py\ngail/gail_gym.py"]
        AGENT["Agent\ncore/agent.py"]
    end

    P -->|"action_mean, log_std, std"| TRPO
    P -->|"action_mean, log_std, std"| PPO
    P -->|"action_mean, log_std, std"| A2C
    DP -->|"action_prob (softmax)"| PPO
    DP -->|"action_prob (softmax)"| A2C
    P --> AGENT
    DP --> AGENT
    V -->|"scalar value"| ADV
    V -->|"scalar value"| TRPO
    V -->|"scalar value"| PPO
    V -->|"scalar value"| A2C
    D -->|"sigmoid prob"| GAIL
```

Sources: [models/mlp_policy.py:1-70](), [models/mlp_policy_disc.py:1-53](), [models/mlp_critic.py:1-30](), [models/mlp_discriminator.py:1-30]()

---

## Continuous vs. Discrete Policy Selection

The training scripts select between `Policy` and `DiscretePolicy` at startup. The `is_disc_action` attribute on the policy object is then checked downstream in `core/agent.py` and the algorithm step functions to branch behavior (e.g., whether to sample from a Gaussian or multinomial).

| Training script | Policy class used |
|---|---|
| `examples/trpo_gym.py` | `Policy` |
| `examples/ppo_gym.py` | `Policy` |
| `examples/ppo_gym_disc.py` | `DiscretePolicy` |
| `examples/a2c_gym.py` | `Policy` |
| `gail/gail_gym.py` | `Policy` |

The `is_disc_action` attribute is read inside `core/agent.py` to decide whether to call `select_action` and interpret the result as a continuous vector or a discrete index.

Sources: [models/mlp_policy.py:9](), [models/mlp_policy_disc.py:9]()

---

