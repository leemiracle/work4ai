<!-- source: DeepWiki mcp.deepwiki.com · repo google/brax · page 4 Reinforcement Learning · fetched 2026-11-13 -->

# Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brax/training/agents/ppo/losses.py](brax/training/agents/ppo/losses.py)
- [brax/training/agents/ppo/networks.py](brax/training/agents/ppo/networks.py)
- [brax/training/agents/ppo/train.py](brax/training/agents/ppo/train.py)
- [brax/training/agents/ppo/train_test.py](brax/training/agents/ppo/train_test.py)
- [brax/training/learner.py](brax/training/learner.py)
- [brax/training/networks.py](brax/training/networks.py)
- [docs/release-notes/next-release.md](docs/release-notes/next-release.md)

</details>



This page is a section introduction to the Brax training system located under `brax/training/`. It describes the RL agents provided, the infrastructure they share, and the `learner.py` CLI used to launch training runs. For details on individual algorithms, see [PPO](#4.2), [SAC, ES, ARS, and APG](#4.3), and [Behavior Cloning](#4.5). For the neural network primitives and distributions shared across agents, see [Neural Network Architecture](#4.4). For checkpointing, see [Checkpointing and Model Management](#4.7). For the environment system that training agents consume, see [Environments](#3).

---

## Overview

Brax's training system is a JAX-native, hardware-scalable collection of RL algorithms. All agents are built to run on accelerators via `jax.pmap` or `jax.jit`, and they share a common infrastructure for acting, running statistics, gradient computation, and evaluation. Training runs are launched either programmatically by calling a `train()` function directly, or from the command line using `brax/training/learner.py`.

All `train()` functions share the same return signature:

```
(make_policy, params, metrics)
```

| Return value | Type | Description |
|---|---|---|
| `make_policy` | `Callable` | A factory that creates an inference-time policy function from `params` |
| `params` | tuple | `(normalizer_params, policy_params, ...)` — agent-specific |
| `metrics` | dict | Final evaluation metrics from the last eval run |

---

## Agents

The following table lists all supported algorithms, their location, and their primary training paradigm.

| Agent | Module | Paradigm |
|---|---|---|
| PPO | `brax/training/agents/ppo/train.py` | On-policy actor-critic with clipped surrogate loss |
| SAC | `brax/training/agents/sac/train.py` | Off-policy actor-critic with replay buffer |
| ES | `brax/training/agents/es/train.py` | Population-based evolution strategy |
| ARS | `brax/training/agents/ars/train.py` | Augmented random search |
| APG | `brax/training/agents/apg/train.py` | Analytic policy gradients through differentiable sim |
| BC | `brax/training/agents/bc/train.py` | Behavior cloning / DAgger imitation learning |

PPO is the most commonly used agent and the primary reference implementation. It is marked as the highest-importance module in the codebase.

Sources: [brax/training/learner.py:29-56](), [brax/training/agents/ppo/train.py:1-50]()

---

## Package Layout

**Training system layout** showing the relationship between agents, shared infrastructure, and the CLI entry point:

```mermaid
graph TD
    CLI["learner.py\nmain()"]

    subgraph agents["brax/training/agents/"]
        PPO["ppo/train.py\ntrain()"]
        SAC["sac/train.py\ntrain()"]
        ES["es/train.py\ntrain()"]
        ARS["ars/train.py\ntrain()"]
        APG["apg/train.py\ntrain()"]
        BC["bc/train.py\ntrain()"]
    end

    subgraph per_agent["Per-Agent Components"]
        PPO_N["ppo/networks.py\nPPONetworks\nmake_ppo_networks\nmake_inference_fn"]
        PPO_L["ppo/losses.py\ncompute_ppo_loss\ncompute_gae\nPPONetworkParams"]
        PPO_C["ppo/checkpoint.py"]
        SAC_N["sac/networks.py\nSACNetworks"]
        SAC_L["sac/losses.py"]
        BC_N["bc/networks.py\nBCNetworks"]
        BC_L["bc/losses.py"]
    end

    subgraph shared["Shared Infrastructure (brax/training/)"]
        NETS["networks.py\nMLP, CNN, FeedForwardNetwork\nmake_policy_network\nmake_value_network\nmake_q_network"]
        DIST["distribution.py\nNormalTanhDistribution\nNormalDistribution"]
        ACTING["acting.py\nactor_step\ngenerate_unroll\nEvaluator"]
        STATS["acme/running_statistics.py\ninit_state, update, normalize"]
        REPLAY["replay_buffers.py\nUniformSamplingQueue\nPmapWrapper"]
        GRADS["gradients.py\nloss_and_pgrad"]
        PMAP["pmap.py\nbcast_local_devices\nassert_is_replicated"]
        CKPT["checkpoint.py\nsave, load"]
        LOGGER["logger.py\nEpisodeMetricsLogger"]
    end

    CLI --> PPO
    CLI --> SAC
    CLI --> ES
    CLI --> ARS
    CLI --> APG

    PPO --> PPO_N --> NETS
    PPO --> PPO_L --> PPO_N
    PPO --> PPO_C --> CKPT

    SAC --> SAC_N --> NETS
    SAC --> SAC_L
    SAC --> REPLAY

    BC --> BC_N --> NETS
    BC --> BC_L

    PPO_N --> DIST
    SAC_N --> DIST
    BC_N --> DIST

    PPO --> ACTING
    SAC --> ACTING
    ES --> ACTING
    ARS --> ACTING
    APG --> ACTING

    PPO --> STATS
    SAC --> STATS
    ES --> STATS
    ARS --> STATS
    APG --> STATS
    BC --> STATS

    PPO --> GRADS
    SAC --> GRADS
    APG --> GRADS
    BC --> GRADS

    PPO --> LOGGER
    SAC --> LOGGER
```

Sources: [brax/training/learner.py:29-50](), [brax/training/agents/ppo/train.py:20-45](), [brax/training/agents/ppo/networks.py:1-30](), [brax/training/agents/ppo/losses.py:1-30]()

---

## The `learner.py` CLI

`brax/training/learner.py` is the command-line dispatcher for all training algorithms. It is invoked with `--learner` to select an algorithm and `--env` to choose an environment.

**CLI flag dispatch flow:**

```mermaid
flowchart TD
    A["python learner.py\n--learner ppo\n--env ant\n--backend mjx"]
    B{"_LEARNER.value"}
    PPO_B["ppo.train(...)"]
    SAC_B["sac.train(...)"]
    ES_B["es.train(...)"]
    ARS_B["ars.train(...)"]
    APG_B["apg.train(...)"]
    SAVE["model.save_params(path, params)"]
    VIDEO["env.render(trajectories)\nmedia.write_video(...)"]

    A --> B
    B -- "ppo" --> PPO_B
    B -- "sac" --> SAC_B
    B -- "es" --> ES_B
    B -- "ars" --> ARS_B
    B -- "apg" --> APG_B
    PPO_B --> SAVE
    SAC_B --> SAVE
    ES_B --> SAVE
    ARS_B --> SAVE
    APG_B --> SAVE
    SAVE --> VIDEO
```

Key flags defined in `learner.py`:

| Flag | Default | Description |
|---|---|---|
| `--learner` | `ppo` | Algorithm: `ppo`, `apg`, `es`, `sac`, `ars` |
| `--env` | `ant` | Environment name passed to `get_environment()` or MuJoCo Playground |
| `--backend` | `mjx` | Physics backend: `mjx`, `spring`, `generalized`, `positional` |
| `--total_env_steps` | `50000000` | Total environment steps for training |
| `--num_evals` | `10` | How many times to run evaluation |
| `--num_envs` | `4` | Number of parallel environments |
| `--episode_length` | `1000` | Steps per episode |
| `--logdir` | `""` | Directory for checkpoints and logs |
| `--restoredir` | `None` | Directory from which to restore a checkpoint |

When MuJoCo Playground is installed, `get_env_factory()` can route environment creation through `mjp.dm_control_suite.load`, `mjp.locomotion.load`, or `mjp.manipulation.load` depending on which suite flag is set.

After training, `learner.py` always saves parameters to a `.pkl` file via `model.save_params` and optionally records video rollouts using `env.render` and `media.write_video`.

Sources: [brax/training/learner.py:51-276](), [brax/training/learner.py:279-524]()

---

## Shared Infrastructure

All agents depend on a core set of shared modules. The following table maps each shared component to its role and the module that provides it.

| Component | Module | Key Symbols |
|---|---|---|
| Trajectory collection | `brax/training/acting.py` | `actor_step`, `generate_unroll`, `Evaluator` |
| Observation normalization | `brax/training/acme/running_statistics.py` | `init_state`, `update`, `normalize` |
| Gradient computation | `brax/training/gradients.py` | `loss_and_pgrad` |
| Replay buffers (SAC) | `brax/training/replay_buffers.py` | `UniformSamplingQueue`, `PmapWrapper` |
| Multi-device utilities | `brax/training/pmap.py` | `bcast_local_devices`, `assert_is_replicated`, `synchronize_hosts` |
| Checkpoint I/O | `brax/training/checkpoint.py` | `save`, `load` |
| Metric logging | `brax/training/logger.py` | `EpisodeMetricsLogger` |
| Network primitives | `brax/training/networks.py` | `MLP`, `CNN`, `FeedForwardNetwork`, `make_policy_network`, `make_value_network`, `make_q_network` |
| Action distributions | `brax/training/distribution.py` | `NormalTanhDistribution`, `NormalDistribution`, `ParametricDistribution` |

### Training State Pattern

Each agent defines its own `TrainingState` dataclass (using `@flax.struct.dataclass`) that is replicated across devices. For PPO, this is defined in [brax/training/agents/ppo/train.py:52-59]():

```
TrainingState
  ├── optimizer_state   (optax.OptState)
  ├── params            (PPONetworkParams: policy + value)
  ├── normalizer_params (running_statistics.RunningStatisticsState)
  └── env_steps         (types.UInt64)
```

The training state is placed on all devices with `jax.device_put_replicated` and kept synchronized across the `jax.pmap` training loop.

Sources: [brax/training/agents/ppo/train.py:52-59](), [brax/training/agents/ppo/train.py:664-671]()

---

## Common Training Loop Structure

**Data flow within a single PPO training epoch**, showing how the nested `jax.lax.scan` loops relate to each other:

```mermaid
flowchart TD
    A["training_epoch_with_timing()\nNon-JIT Python host loop"]
    B["training_epoch()\njax.pmap over devices\njax.lax.scan x num_training_steps_per_epoch"]
    C["training_step()\nRollout + SGD update"]
    D["generate_unroll()\nacting.py\njax.lax.scan x unroll_length"]
    E["sgd_step()\njax.lax.scan x num_updates_per_batch"]
    F["minibatch_step()\njax.lax.scan x num_minibatches\ncompute_ppo_loss + optimizer.update"]
    G["running_statistics.update()\nNormalize observations"]
    H["Evaluator.run_evaluation()\nacting.py"]

    A --> B
    B --> C
    C --> D
    D -- "Transition data" --> E
    C --> G
    G --> E
    E --> F
    F -- "metrics" --> B
    B -- "loss_metrics" --> A
    A -- "progress_fn callback" --> H
```

The outer Python loop (in `train()`) iterates `num_evals_after_init` times. Each iteration calls `training_epoch_with_timing`, which compiles `training_epoch` under `jax.pmap`. Within the pmap'd function, `jax.lax.scan` iterates `num_training_steps_per_epoch` times, and each training step itself runs two nested scans: one for collecting rollouts and one for the SGD passes.

Sources: [brax/training/agents/ppo/train.py:555-662](), [brax/training/agents/ppo/train.py:664-698](), [brax/training/agents/ppo/train.py:801-851]()

---

## Network Factory Pattern

Each agent's `train()` function accepts a `network_factory` parameter. This pattern allows the user to swap in custom network architectures without modifying agent code. The factory is called once at the start of training with `(observation_size, action_size, preprocess_observations_fn)` and returns an agent-specific network dataclass.

For PPO, the default factory is `ppo_networks.make_ppo_networks`, which returns a `PPONetworks` dataclass containing:

| Field | Type | Description |
|---|---|---|
| `policy_network` | `FeedForwardNetwork` | MLP policy — maps observations to action distribution logits |
| `value_network` | `FeedForwardNetwork` | MLP value function — maps observations to scalar value |
| `parametric_action_distribution` | `ParametricDistribution` | Wraps sampling, log-prob, and entropy computation |

In `learner.py`, network factories are customized using `functools.partial` before being passed to `train()`. For example, the PPO branch builds a partial factory with `distribution_type`, `noise_std_type`, `activation`, and optional hidden layer sizes before calling `ppo.train`.

Sources: [brax/training/agents/ppo/networks.py:28-150](), [brax/training/agents/ppo/train.py:198-260](), [brax/training/learner.py:341-407]()

---

## Child Pages

The following pages provide full reference documentation for each sub-system:

| Page | Covers |
|---|---|
| [Training Algorithms (4.1)](#4.1) | Learner CLI details, algorithm comparison, common return signature |
| [PPO (4.2)](#4.2) | Full PPO hyperparameter reference, GAE, loss function, training loop |
| [SAC, ES, ARS, and APG (4.3)](#4.3) | Off-policy SAC, evolution strategies, differentiable sim |
| [Neural Network Architecture (4.4)](#4.4) | `MLP`, `CNN`, `FeedForwardNetwork`, distributions, per-agent network dataclasses |
| [Behavior Cloning (4.5)](#4.5) | `BCNetworks`, DAgger loop, imitation loss |
| [Training Utilities (4.6)](#4.6) | `acting.py`, `running_statistics`, `replay_buffers`, `gradients.py`, `pmap.py` |
| [Checkpointing and Model Management (4.7)](#4.7) | orbax save/load, `load_policy`, config serialization |

---

