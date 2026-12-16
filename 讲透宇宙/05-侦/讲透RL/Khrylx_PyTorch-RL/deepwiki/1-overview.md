<!-- source: DeepWiki mcp.deepwiki.com · repo Khrylx/PyTorch-RL · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/a2c_gym.py](examples/a2c_gym.py)
- [examples/ppo_gym.py](examples/ppo_gym.py)
- [examples/trpo_gym.py](examples/trpo_gym.py)
- [gail/gail_gym.py](gail/gail_gym.py)

</details>



This page describes the purpose, implemented algorithms, design decisions, and directory structure of the **PyTorch-RL** repository. For step-by-step setup and running instructions, see [Getting Started](#1.1). For a detailed breakdown of directory roles, see [Repository Structure](#1.2).

---

## Purpose

PyTorch-RL is a research-oriented implementation of on-policy reinforcement learning algorithms and imitation learning in PyTorch. It provides clean, composable implementations suitable for continuous and discrete control tasks exposed through the OpenAI Gym interface (primarily MuJoCo locomotion environments such as `Hopper-v2`).

---

## Implemented Algorithms

| Algorithm | Type | Entry Point | Key Distinguishing Feature |
|---|---|---|---|
| TRPO | On-policy policy gradient | `examples/trpo_gym.py` | Natural gradient + line search; no Adam optimizer |
| PPO | On-policy policy gradient | `examples/ppo_gym.py` | Clipped surrogate objective; mini-batch epochs |
| A2C | On-policy policy gradient | `examples/a2c_gym.py` | Single-pass update; synchronous advantage actor-critic |
| GAIL | Imitation learning | `gail/gail_gym.py` | Discriminator reward replaces environment reward |

All three policy gradient methods share the same actor-critic architecture, generalized advantage estimation (GAE), and parallel sample collection infrastructure. GAIL is built on top of the PPO update step.

For algorithm-specific documentation, see [Policy Gradient Methods](#2) and [GAIL](#3).

---

## Key Design Decisions

### Multiprocessing Sample Collection

The `Agent` class in `core/agent.py` spawns multiple worker processes (controlled by `--num-threads`) to collect environment transitions in parallel. The main process aggregates results. This achieves approximately 8× speedup over single-threaded collection.

### Fisher Vector Product Optimization

TRPO requires computing the product of the Fisher Information Matrix (FIM) with an arbitrary vector. The implementation in `core/trpo.py` uses a fast FIM-based method via `get_fim` on the policy network, avoiding explicit FIM construction. A blog post by Ankur Handa documents the implementation details referenced in the README.

### ZFilter State Normalization

All training scripts instantiate a `ZFilter` (from `utils/zfilter.py`) as `running_state`. This normalizes observations online using a running mean and variance. The filter's `fix` flag freezes statistics during evaluation and expert trajectory collection.

### Shared Actor-Critic Model Interface

All algorithm step functions (`trpo_step`, `ppo_step`, `a2c_step`) consume the same `policy_net` and `value_net` interface. The policy network exposes `get_log_prob`, `select_action`, `get_fim`, and `get_kl` methods. This allows the example scripts to swap algorithms without changing the model definitions.

---

## Dependencies

| Dependency | Purpose |
|---|---|
| PyTorch 0.4+ | Tensor computation and autograd |
| OpenAI Gym | Environment interface |
| mujoco-py | MuJoCo physics simulation backend |
| NumPy | Array operations in sample collection |
| SciPy | L-BFGS-B optimizer used in TRPO value update |

> **Note:** The default tensor dtype is `torch.float64`, set globally in each training script via `torch.set_default_dtype(dtype)`. See [examples/trpo_gym.py:54-55]().

---

## High-Level Architecture

The following diagram shows how the major components relate at runtime.

**Component Interaction Diagram**

```mermaid
flowchart TD
    ExampleScript["examples/trpo_gym.py\nexamples/ppo_gym.py\nexamples/a2c_gym.py\ngail/gail_gym.py"]

    subgraph Models["models/"]
        PolicyNet["Policy / DiscretePolicy\n(mlp_policy.py / mlp_policy_disc.py)"]
        ValueNet["Value\n(mlp_critic.py)"]
        DiscrimNet["Discriminator\n(mlp_discriminator.py)"]
    end

    subgraph Core["core/"]
        Agent["Agent\n(agent.py)"]
        TRPOStep["trpo_step\n(trpo.py)"]
        PPOStep["ppo_step\n(ppo.py)"]
        A2CStep["a2c_step\n(a2c.py)"]
        GAE["estimate_advantages\n(common.py)"]
    end

    subgraph Utils["utils/"]
        ZFilter["ZFilter\n(zfilter.py)"]
        Memory["Memory\n(replay_memory.py)"]
        TorchUtils["flat param utils\n(torch.py)"]
    end

    GymEnv["gym.Env"]

    ExampleScript --> Agent
    ExampleScript --> PolicyNet
    ExampleScript --> ValueNet
    ExampleScript --> TRPOStep
    ExampleScript --> PPOStep
    ExampleScript --> A2CStep
    ExampleScript --> GAE
    ExampleScript --> ZFilter

    Agent --> GymEnv
    Agent --> Memory
    Agent --> ZFilter
    Agent --> PolicyNet

    TRPOStep --> TorchUtils
    TRPOStep --> PolicyNet
    TRPOStep --> ValueNet

    PPOStep --> PolicyNet
    PPOStep --> ValueNet

    A2CStep --> PolicyNet
    A2CStep --> ValueNet

    ExampleScript --> DiscrimNet
```

Sources: [examples/trpo_gym.py:1-16](), [examples/ppo_gym.py:1-16](), [examples/a2c_gym.py:1-16](), [gail/gail_gym.py:1-18]()

---

## Training Loop Structure

All example scripts follow the same iteration structure:

**Per-Iteration Training Loop**

```mermaid
sequenceDiagram
    participant Script as "main_loop()"
    participant Agent as "Agent.collect_samples()"
    participant UpdateParams as "update_params()"
    participant GAE as "estimate_advantages()"
    participant AlgoStep as "trpo/ppo/a2c_step()"
    participant EvalAgent as "Agent.collect_samples(mean_action=True)"

    Script->>Agent: collect training batch (min_batch_size)
    Agent-->>Script: batch, log
    Script->>UpdateParams: batch
    UpdateParams->>GAE: rewards, masks, values
    GAE-->>UpdateParams: advantages, returns
    UpdateParams->>AlgoStep: states, actions, returns, advantages
    AlgoStep-->>UpdateParams: updated policy_net, value_net
    Script->>EvalAgent: collect eval batch (deterministic)
    EvalAgent-->>Script: log_eval
    Script->>Script: log metrics, optionally save model
```

Sources: [examples/trpo_gym.py:103-128](), [examples/ppo_gym.py:126-151](), [examples/a2c_gym.py:102-127]()

---

## Directory Map

```mermaid
graph TD
    Root["PyTorch-RL/"]
    Root --> Examples["examples/\nOrchestration scripts:\ntrpo_gym.py, ppo_gym.py,\na2c_gym.py, ppo_gym_disc.py"]
    Root --> Core["core/\nAlgorithm logic:\nagent.py, trpo.py,\nppo.py, a2c.py, common.py"]
    Root --> Models["models/\nNetwork definitions:\nmlp_policy.py, mlp_critic.py,\nmlp_policy_disc.py,\nmlp_discriminator.py"]
    Root --> Utils["utils/\nShared utilities:\nzfilter.py, replay_memory.py,\ntorch.py, math.py, tools.py"]
    Root --> GAIL["gail/\nImitation learning:\ngail_gym.py,\nsave_expert_traj.py"]
    Root --> Assets["assets/\nPre-trained models:\nlearned_models/\nexpert_traj/"]
```

| Directory | Contents | Role |
|---|---|---|
| `examples/` | `trpo_gym.py`, `ppo_gym.py`, `a2c_gym.py`, `ppo_gym_disc.py` | Top-level training scripts; handle CLI args, model init, main loop |
| `core/` | `agent.py`, `trpo.py`, `ppo.py`, `a2c.py`, `common.py` | Algorithm implementations; consumed by example scripts |
| `models/` | `mlp_policy.py`, `mlp_critic.py`, `mlp_policy_disc.py`, `mlp_discriminator.py` | PyTorch `nn.Module` definitions |
| `utils/` | `zfilter.py`, `replay_memory.py`, `torch.py`, `math.py`, `tools.py` | Shared utilities re-exported via `utils/__init__.py` |
| `gail/` | `gail_gym.py`, `save_expert_traj.py` | Two-step GAIL pipeline: save expert data, then train |
| `assets/` | `learned_models/`, `expert_traj/` | Serialized model checkpoints and expert trajectory files |

Sources: [README.md:1-36](), [examples/trpo_gym.py:1-16](), [gail/gail_gym.py:1-18]()

---

## Model Serialization

Trained models are saved as Python pickle files containing a tuple of `(policy_net, value_net, running_state)`. This preserves the `ZFilter` statistics alongside the networks. The save path convention is `assets/learned_models/{env_name}_{algo}.p`.

See [examples/trpo_gym.py:118-122]() for the save pattern:

```
pickle.dump((policy_net, value_net, running_state),
            open(os.path.join(assets_dir(), 'learned_models/{}_trpo.p'.format(args.env_name)), 'wb'))
```

Loading follows the same pattern: `policy_net, value_net, running_state = pickle.load(open(args.model_path, "rb"))`.

Sources: [examples/trpo_gym.py:73-82](), [examples/ppo_gym.py:73-82](), [examples/a2c_gym.py:69-76]()

---

