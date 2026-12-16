<!-- source: DeepWiki mcp.deepwiki.com · repo Khrylx/PyTorch-RL · page 2 Policy Gradient Methods · fetched 2026-12-07 -->

# Policy Gradient Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/agent.py](core/agent.py)
- [core/common.py](core/common.py)
- [examples/a2c_gym.py](examples/a2c_gym.py)
- [examples/ppo_gym.py](examples/ppo_gym.py)
- [examples/trpo_gym.py](examples/trpo_gym.py)

</details>



This page covers the shared architecture, data flow, and concepts common to the three on-policy policy gradient algorithms implemented in this repository: **TRPO**, **PPO**, and **A2C**. It explains the components they all rely on — the actor-critic model pair, the `ZFilter` state normalizer, the `Agent` sample collector, and generalized advantage estimation — and how they are wired together in the training loop.

For algorithm-specific behavior, see the dedicated subpages: [TRPO](#2.1), [PPO](#2.2), [A2C](#2.3). For the core algorithm step functions themselves, see [Core Components](#4). For the neural network model definitions, see [Neural Network Models](#5).

---

## Implemented Algorithms

All three algorithms are **on-policy** and use the same batch collection, advantage estimation, and evaluation pipeline. They differ only in how they compute and apply parameter updates.

| Algorithm | Entry Script | Update Function | Optimizer |
|---|---|---|---|
| TRPO | `examples/trpo_gym.py` | `core/trpo.py: trpo_step` | L-BFGS-B (critic), natural gradient + line search (policy) |
| PPO | `examples/ppo_gym.py` | `core/ppo.py: ppo_step` | Adam for both actor and critic |
| A2C | `examples/a2c_gym.py` | `core/a2c.py: a2c_step` | Adam for both actor and critic |

---

## Shared Architecture

All three example scripts instantiate the same set of components before entering the training loop.

**Shared Components per Algorithm Script**

```
examples/{algo}_gym.py
├── ZFilter          (utils/zfilter.py)   — running state normalization
├── Policy or DiscretePolicy (models/)   — actor network
├── Value                    (models/)   — critic network
└── Agent            (core/agent.py)     — multiprocessed sample collector
```

### Actor-Critic Model Pair

Each script creates two networks:

- **`policy_net`**: An instance of `Policy` (continuous) or `DiscretePolicy` (discrete), determined at runtime by checking `len(env.action_space.shape) == 0`. See [examples/trpo_gym.py:73-78]() for a representative example.
- **`value_net`**: An instance of `Value`, a scalar-output MLP used as the baseline critic.

Both networks are moved to the target device via `.to(device)`. See [Neural Network Models](#5) for architecture details.

### ZFilter State Normalizer

Every script creates a `ZFilter` instance called `running_state`:

```
running_state = ZFilter((state_dim,), clip=5)
```

[examples/ppo_gym.py:64]()

`ZFilter` tracks a running mean and standard deviation of the observed state values and normalizes each incoming state before it is fed to the policy or stored in the replay buffer. The `clip=5` argument clips normalized values to `[-5, 5]`.

When a model is saved, `running_state` is serialized alongside the networks so that its accumulated statistics are preserved. See [ZFilter and Replay Memory](#6.2) for full details.

---

## Training Loop Pattern

All three algorithms follow the same outer loop structure, defined in each script's `main_loop()` function.

**Training Loop — Common Pattern**

```mermaid
flowchart TD
    A["main_loop()"] --> B["agent.collect_samples(min_batch_size)"]
    B --> C["update_params(batch)"]
    C --> D["estimate_advantages(rewards, masks, values, gamma, tau, device)"]
    D --> E["algo_step(policy_net, value_net, ...)"]
    E --> F["agent.collect_samples(eval_batch_size, mean_action=True)"]
    F --> G["log results"]
    G --> H{"save interval?"}
    H -- "yes" --> I["pickle.dump(policy_net, value_net, running_state)"]
    H -- "no" --> A
    I --> A
```

Sources: [examples/trpo_gym.py:103-128](), [examples/ppo_gym.py:126-151](), [examples/a2c_gym.py:102-127]()

Each iteration of `main_loop()` performs three phases:

1. **Training sample collection**: `agent.collect_samples(min_batch_size)` — stochastic policy, used for the parameter update.
2. **Parameter update**: `update_params(batch)` — calls `estimate_advantages` then the algorithm-specific step function.
3. **Evaluation sample collection**: `agent.collect_samples(eval_batch_size, mean_action=True)` — deterministic policy (mean action only, no noise), used for logging only.

---

## Agent and Sample Collection

The `Agent` class in `core/agent.py` handles all environment interaction. It distributes collection across multiple processes using Python's `multiprocessing` module.

**Multiprocessing Topology**

```mermaid
flowchart LR
    main["Agent.collect_samples()"] --> cpu["to_device(cpu, policy)"]
    cpu --> main_worker["collect_samples(pid=0, queue=None)"]
    cpu --> w1["Process: collect_samples(pid=1, queue)"]
    cpu --> w2["Process: collect_samples(pid=2, queue)"]
    cpu --> wn["Process: collect_samples(pid=N-1, queue)"]
    main_worker --> mem0["Memory (pid=0)"]
    w1 --> q["multiprocessing.Queue"]
    w2 --> q
    wn --> q
    q --> merge["memory.append(worker_memory)"]
    mem0 --> merge
    merge --> batch["memory.sample() → batch"]
    batch --> dev["to_device(device, policy)"]
```

Sources: [core/agent.py:117-152]()

Key behaviors:

- The policy is moved to CPU before spawning workers, since child processes share the CPU copy via fork.
- The main process runs `pid=0` directly (no queue), while `num_threads - 1` worker processes run with `pid > 0`.
- Each worker collects at least `thread_batch_size = min_batch_size // num_threads` steps.
- Worker results are collected from the queue, merged into the main `Memory` object, and logs are combined via `merge_log`.
- After collection, the policy is moved back to the target device.

For `mean_action=True` (eval mode), the policy outputs its mean action (`policy(state_var)[0][0]`) instead of sampling from the distribution via `policy.select_action`. See [core/agent.py:38-41]().

For a deep dive into `Agent` and `collect_samples`, see [Agent and Sample Collection](#4.1).

---

## Generalized Advantage Estimation

After collecting a batch, all three algorithms call `estimate_advantages` from `core/common.py` before invoking their respective step function.

```
advantages, returns = estimate_advantages(rewards, masks, values, gamma, tau, device)
```

This implements GAE (Generalized Advantage Estimation). The function:

1. Moves tensors to CPU for the computation.
2. Iterates backward through the collected steps, computing TD errors (`deltas`) and exponentially-weighted advantage estimates.
3. Normalizes advantages to zero mean and unit variance.
4. Returns both `advantages` and `returns` (= `values + advantages`) on the target device.

The `masks` tensor encodes episode boundaries: `mask = 0` at a terminal step, `1` otherwise. This zeroes out the value bootstrap at episode ends. See [core/common.py:5-24]().

**Shared parameters across all scripts:**

| Parameter | Default | Role |
|---|---|---|
| `--gamma` | `0.99` | Reward discount factor |
| `--tau` | `0.95` | GAE smoothing parameter |
| `--l2-reg` | `1e-3` | L2 regularization on the value network |
| `--min-batch-size` | `2048` | Minimum steps per training batch |
| `--eval-batch-size` | `2048` | Steps collected for evaluation logging |
| `--num-threads` | `4` | Number of parallel collection processes |
| `--max-iter-num` | `500` | Total training iterations |

For full GAE algorithm details, see [Advantage Estimation](#4.5).

---

## update_params() — Common Structure

Each script defines a local `update_params()` function that ties together advantage estimation and the algorithm step. The structure is nearly identical across all three:

**Data flow inside update_params()**

```mermaid
flowchart TD
    B["batch (states, actions, rewards, masks)"] --> T["torch.from_numpy + .to(device)"]
    T --> V["value_net(states) → values"]
    V --> E["estimate_advantages(rewards, masks, values, gamma, tau, device)"]
    E --> ADV["advantages, returns"]
    ADV --> STEP["algo_step(policy_net, value_net, states, actions, returns, advantages, ...)"]
```

Sources: [examples/trpo_gym.py:88-100](), [examples/ppo_gym.py:95-123](), [examples/a2c_gym.py:87-99]()

The `value_net` forward pass inside `update_params` is always wrapped in `torch.no_grad()` since it is used only to bootstrap advantage targets, not to differentiate through. PPO additionally computes `fixed_log_probs` here (the behavior policy log probabilities needed for the importance ratio in the clipped objective). See [PPO](#2.2) for that distinction.

---

## Model Persistence

All scripts save and restore models in the same format: a `pickle` tuple of `(policy_net, value_net, running_state)`.

- **Save path**: `assets/learned_models/{env_name}_{algo}.p`
- **Save trigger**: controlled by `--save-model-interval` (default `0`, meaning disabled).
- **Before saving**: both networks are moved to CPU via `to_device(torch.device('cpu'), policy_net, value_net)` so the checkpoint is device-agnostic.
- **After saving**: networks are moved back to the training device.
- **Loading**: `pickle.load(open(args.model_path, "rb"))` restores all three objects at startup when `--model-path` is provided.

See [examples/trpo_gym.py:118-122]() for a representative save block.

---

## Component Map

The diagram below maps the high-level concepts to the concrete code entities used across all three algorithm scripts.

```mermaid
flowchart TD
    subgraph "examples/"
        trpo["trpo_gym.py"]
        ppo["ppo_gym.py"]
        a2c["a2c_gym.py"]
    end
    subgraph "models/"
        policy["Policy (mlp_policy.py)"]
        disc["DiscretePolicy (mlp_policy_disc.py)"]
        value["Value (mlp_critic.py)"]
    end
    subgraph "core/"
        agent["Agent (agent.py)"]
        collect["collect_samples() (agent.py)"]
        common["estimate_advantages() (common.py)"]
        trpo_step["trpo_step (trpo.py)"]
        ppo_step["ppo_step (ppo.py)"]
        a2c_step["a2c_step (a2c.py)"]
    end
    subgraph "utils/"
        zfilter["ZFilter (zfilter.py)"]
        memory["Memory (replay_memory.py)"]
    end

    trpo --> policy
    trpo --> disc
    trpo --> value
    trpo --> agent
    trpo --> common
    trpo --> trpo_step

    ppo --> policy
    ppo --> disc
    ppo --> value
    ppo --> agent
    ppo --> common
    ppo --> ppo_step

    a2c --> policy
    a2c --> disc
    a2c --> value
    a2c --> agent
    a2c --> common
    a2c --> a2c_step

    agent --> collect
    collect --> memory
    collect --> zfilter
```

Sources: [examples/trpo_gym.py:1-16](), [examples/ppo_gym.py:1-16](), [examples/a2c_gym.py:1-16](), [core/agent.py:1-153](), [core/common.py:1-24]()

---

