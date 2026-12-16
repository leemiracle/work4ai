# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/learned_models/Hopper-v2_ppo.p](assets/learned_models/Hopper-v2_ppo.p)
- [examples/a2c_gym.py](examples/a2c_gym.py)
- [examples/ppo_gym.py](examples/ppo_gym.py)
- [examples/trpo_gym.py](examples/trpo_gym.py)

</details>



This page covers the practical steps needed to install dependencies, configure the runtime environment, and execute the training scripts for the first time. It also explains how to load pre-trained models and how the checkpoint format works.

For a conceptual overview of what algorithms are implemented and how the codebase is organized, see [Overview](#1) and [Repository Structure](#1.2).

---

## Dependencies

The repository targets **PyTorch 0.4**. For PyTorch 0.3, a separate branch is available in the upstream repository.

| Dependency | Purpose |
|---|---|
| `torch` (0.4) | Neural network computation |
| `gym` | RL environment API |
| `mujoco-py` | MuJoCo physics simulator bindings (required for locomotion environments such as `Hopper-v2`) |
| `numpy` | Array operations in sample collection and advantage estimation |

Sources: [README.md:1-10]()

---

## Environment Variable: `OMP_NUM_THREADS`

Before running any training script, set:

```bash
export OMP_NUM_THREADS=1
```

PyTorch spawns additional OpenMP threads when performing tensor operations. When combined with Python's `multiprocessing` (which the `Agent` class uses for parallel sample collection), this can degrade performance significantly — especially on Linux. Setting `OMP_NUM_THREADS=1` prevents PyTorch from over-subscribing CPU cores inside worker processes.

For more detail on the multiprocessing topology, see [Agent and Sample Collection](#4.1).

Sources: [README.md:9-12]()

---

## Running the Example Scripts

All training scripts live in the `examples/` directory. Each script is self-contained and accepts arguments via `argparse`.

**Training pipeline (per iteration):**

```mermaid
flowchart LR
    A["collect_samples\n(training, stochastic)"] --> B["update_params\n(algorithm step)"]
    B --> C["collect_samples\n(eval, mean_action=True)"]
    C --> D["log to stdout"]
    D --> E{"save_model_interval?"}
    E -- "yes" --> F["pickle.dump to\nassets/learned_models/"]
    E -- "no" --> A
    F --> A
```

Sources: [examples/trpo_gym.py:103-128](), [examples/ppo_gym.py:126-151](), [examples/a2c_gym.py:102-127]()

### TRPO

```bash
python examples/trpo_gym.py --env-name Hopper-v2
```

Sources: [examples/trpo_gym.py:18-52]()

### PPO

```bash
python examples/ppo_gym.py --env-name Hopper-v2
```

Sources: [examples/ppo_gym.py:18-52]()

### A2C

```bash
python examples/a2c_gym.py --env-name Hopper-v2
```

Sources: [examples/a2c_gym.py:18-48]()

---

## Command-Line Arguments

### Common Arguments (all three scripts)

| Argument | Default | Description |
|---|---|---|
| `--env-name` | `Hopper-v2` | Gym environment ID |
| `--model-path` | `None` | Path to a pre-trained `.p` checkpoint file |
| `--render` | `False` | Render the environment during training collection |
| `--log-std` | `0.0` | Initial log standard deviation for the continuous policy |
| `--gamma` | `0.99` | Discount factor for advantage estimation |
| `--tau` | `0.95` | GAE parameter (λ) |
| `--l2-reg` | `1e-3` | L2 regularization coefficient for value network |
| `--num-threads` | `4` | Number of parallel worker processes for sample collection |
| `--seed` | `1` | Random seed for `numpy`, `torch`, and `env` |
| `--min-batch-size` | `2048` | Minimum number of environment steps per update |
| `--eval-batch-size` | `2048` | Steps collected for deterministic evaluation per iteration |
| `--max-iter-num` | `500` | Total number of training iterations |
| `--log-interval` | `1` | Iterations between stdout log lines |
| `--save-model-interval` | `0` | Save checkpoint every N iterations (0 = disabled) |
| `--gpu-index` | `0` | CUDA device index |

Sources: [examples/trpo_gym.py:18-52](), [examples/ppo_gym.py:18-52](), [examples/a2c_gym.py:18-48]()

### TRPO-Specific Arguments

| Argument | Default | Description |
|---|---|---|
| `--max-kl` | `1e-2` | Maximum KL divergence constraint per update step |
| `--damping` | `1e-2` | Damping coefficient for the conjugate gradient solver |

Sources: [examples/trpo_gym.py:33-36]()

### PPO-Specific Arguments

| Argument | Default | Description |
|---|---|---|
| `--learning-rate` | `3e-4` | Adam learning rate for both policy and value optimizers |
| `--clip-epsilon` | `0.2` | Clipping range for the PPO surrogate objective |

Sources: [examples/ppo_gym.py:33-36]()

> **Note:** A2C does not expose a `--learning-rate` argument; it uses a hardcoded learning rate of `0.01` for both `optimizer_policy` and `optimizer_value`. See [examples/a2c_gym.py:80-81]().

---

## Loading a Pre-Trained Model

Pass `--model-path` pointing to a pickle file. The checkpoint format is a Python tuple `(policy_net, value_net, running_state)`.

**Loading path in all example scripts:**

```
if args.model_path is None:
    # initialize fresh networks
else:
    policy_net, value_net, running_state = pickle.load(open(args.model_path, "rb"))
```

The `running_state` is a `ZFilter` instance that carries the online mean and variance statistics accumulated during training. Loading it alongside the networks ensures state observations are normalized consistently with what the policy was trained on. See [ZFilter and Replay Memory](#6.2) for details.

Sources: [examples/trpo_gym.py:73-80](), [examples/ppo_gym.py:73-80](), [examples/a2c_gym.py:69-76]()

---

## Saving Models

When `--save-model-interval N` is set (N > 0), the script saves a checkpoint every N iterations. Before pickling, the networks are moved to CPU with `to_device`; after saving, they are moved back to the training device.

**Save paths by algorithm:**

| Script | Save path |
|---|---|
| `trpo_gym.py` | `assets/learned_models/{env_name}_trpo.p` |
| `ppo_gym.py` | `assets/learned_models/{env_name}_ppo.p` |
| `a2c_gym.py` | `assets/learned_models/{env_name}_a2c.p` |

The path root is resolved by `assets_dir()` from `utils/tools.py`.

Sources: [examples/trpo_gym.py:118-122](), [examples/ppo_gym.py:141-145](), [examples/a2c_gym.py:117-121]()

---

## Model and Device Initialization Flow

The following diagram traces how command-line arguments translate to the concrete objects that the training loop operates on.

```mermaid
flowchart TD
    A["--env-name"] --> B["gym.make(env_name)"]
    B --> C["state_dim\nis_disc_action"]
    C --> D{"--model-path\nprovided?"}
    D -- "no" --> E{"is_disc_action?"}
    E -- "yes" --> F["DiscretePolicy(state_dim, n_actions)"]
    E -- "no" --> G["Policy(state_dim, action_dim, log_std)"]
    F --> H["Value(state_dim)"]
    G --> H
    D -- "yes" --> I["pickle.load(model_path)\n→ policy_net, value_net, running_state"]
    H --> J["policy_net.to(device)\nvalue_net.to(device)"]
    I --> J
    J --> K["Agent(env, policy_net, device,\nrunning_state, num_threads)"]
    A2["--gpu-index"] --> L["torch.device('cuda', index)\nor torch.device('cpu')"]
    L --> J
```

Sources: [examples/trpo_gym.py:54-85](), [examples/ppo_gym.py:54-92](), [examples/a2c_gym.py:50-84]()

---

## GAIL Quick Start

GAIL requires two sequential steps: save expert trajectories from a pre-trained policy, then run imitation learning.

```bash
# Step 1: record expert demonstrations
python gail/save_expert_traj.py --model-path assets/learned_models/Hopper-v2_ppo.p

# Step 2: train with GAIL
python gail/gail_gym.py --env-name Hopper-v2 \
    --expert-traj-path assets/expert_traj/Hopper-v2_expert_traj.p
```

For a detailed explanation of each step, see [Saving Expert Trajectories](#3.1) and [GAIL Training](#3.2).

Sources: [README.md:31-35]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [core/a2c.py](core/a2c.py)
- [core/agent.py](core/agent.py)
- [core/ppo.py](core/ppo.py)
- [core/trpo.py](core/trpo.py)
- [models/mlp_policy.py](models/mlp_policy.py)
- [utils/__init__.py](utils/__init__.py)
- [utils/math.py](utils/math.py)
- [utils/tools.py](utils/tools.py)
- [utils/torch.py](utils/torch.py)

</details>



This page describes the physical layout of the PyTorch-RL repository: what each top-level directory contains, the role of every module within it, and how the directories relate to each other at call time. For details on what any individual component *does*, see the linked subsections in the table of contents (e.g., algorithm logic is covered in [Policy Gradient Methods](#2), core utilities in [Core Components](#4), and model architectures in [Neural Network Models](#5)).

---

## Top-Level Directory Map

```
PyTorch-RL/
├── examples/          # Entry-point scripts (one per algorithm)
├── core/              # Algorithm step functions and sample collection
├── models/            # Neural network definitions (policy, value, discriminator)
├── utils/             # Shared math, parameter, and memory utilities
├── gail/              # GAIL-specific scripts (save trajectories, run imitation)
└── assets/            # Serialized model checkpoints and expert trajectories
    ├── learned_models/
    └── expert_traj/
```

Sources: [README.md:1-36]()

---

## Directory Reference

| Directory | Primary Role | Key Files |
|---|---|---|
| `examples/` | Training entry points; parse args, build models, run the main loop | `trpo_gym.py`, `ppo_gym.py`, `ppo_gym_disc.py`, `a2c_gym.py` |
| `core/` | Stateless algorithm steps and sample collection | `agent.py`, `trpo.py`, `ppo.py`, `a2c.py`, `common.py` |
| `models/` | `nn.Module` subclasses for policy, value, and discriminator networks | `mlp_policy.py`, `mlp_critic.py`, `mlp_discriminator.py`, `mlp_policy_disc.py` |
| `utils/` | Flat-parameter ops, ZFilter normalizer, replay memory, math helpers | `torch.py`, `zfilter.py`, `replay_memory.py`, `math.py`, `tools.py` |
| `gail/` | Expert trajectory collection and imitation learning training | `save_expert_traj.py`, `gail_gym.py` |
| `assets/` | Serialized checkpoints (`.p` files); read/written at runtime | `learned_models/`, `expert_traj/` |

Sources: [README.md:1-36](), [utils/__init__.py:1-5](), [utils/tools.py:1-5]()

---

## Dependency Graph Between Directories

**Diagram: Inter-directory import relationships**

```mermaid
graph TD
    examples["examples/\n(entry points)"]
    gail["gail/\n(GAIL scripts)"]
    core["core/\n(algorithm steps)"]
    models["models/\n(nn.Module classes)"]
    utils["utils/\n(shared utilities)"]
    assets["assets/\n(serialized files)"]

    examples -->|"imports Agent, *_step, estimate_advantages"| core
    examples -->|"imports Policy, Value"| models
    examples -->|"imports ZFilter, Memory, torch utils"| utils
    examples -->|"reads/writes .p checkpoints"| assets

    gail -->|"imports Agent, ppo_step, estimate_advantages"| core
    gail -->|"imports Policy, Value, Discriminator"| models
    gail -->|"imports ZFilter, Memory, torch utils"| utils
    gail -->|"reads learned_models/, writes expert_traj/"| assets

    core -->|"imports get_flat_params_from, set_flat_params_to, etc."| utils
    models -->|"imports normal_log_density, normal_entropy"| utils
```

Sources: [core/agent.py:1-6](), [core/trpo.py:1-3](), [core/ppo.py:1-2](), [core/a2c.py:1-2](), [models/mlp_policy.py:1-3](), [utils/__init__.py:1-5]()

---

## `examples/` — Training Entry Points

Each file in `examples/` is a self-contained training script for one algorithm variant. It owns:

- Command-line argument parsing
- Environment construction and `ZFilter` initialisation
- `Policy` and `Value` instantiation
- `Agent` construction
- The outer training loop (sample → estimate advantages → update)
- Checkpoint save/load logic

| File | Algorithm | Action Space |
|---|---|---|
| `examples/trpo_gym.py` | TRPO | Continuous |
| `examples/ppo_gym.py` | PPO | Continuous |
| `examples/ppo_gym_disc.py` | PPO | Discrete |
| `examples/a2c_gym.py` | A2C | Continuous |

None of the optimization math lives in `examples/`. Each script delegates to a corresponding function in `core/`.

Sources: [README.md:19-22]()

---

## `core/` — Algorithm Implementations

**Diagram: `core/` modules and their exported symbols**

```mermaid
graph LR
    agent["core/agent.py"]
    trpo["core/trpo.py"]
    ppo["core/ppo.py"]
    a2c["core/a2c.py"]
    common["core/common.py"]

    agent -->|"class Agent\ncollect_samples()\nmerge_log()"| callers["examples/ and gail/"]
    trpo -->|"trpo_step()\nconjugate_gradients()\nline_search()"| callers
    ppo -->|"ppo_step()"| callers
    a2c -->|"a2c_step()"| callers
    common -->|"estimate_advantages()"| callers
```

| Module | Exported Symbols | Responsibility |
|---|---|---|
| `core/agent.py` | `Agent`, `collect_samples()`, `merge_log()` | Multiprocess sample collection |
| `core/trpo.py` | `trpo_step()`, `conjugate_gradients()`, `line_search()` | Natural gradient update with line search |
| `core/ppo.py` | `ppo_step()` | Clipped surrogate objective update |
| `core/a2c.py` | `a2c_step()` | Single-pass advantage actor-critic update |
| `core/common.py` | `estimate_advantages()` | Generalized Advantage Estimation (GAE) |

All `*_step` functions are stateless: they receive tensors and network references, perform one parameter update, and return. State (optimizers, running statistics) is owned by the calling script.

Sources: [core/agent.py:10-152](), [core/trpo.py:41-124](), [core/ppo.py:4-27](), [core/a2c.py:4-22]()

---

## `models/` — Neural Network Definitions

**Diagram: Model classes and their consumers**

```mermaid
graph LR
    mlp_policy["models/mlp_policy.py\nclass Policy"]
    mlp_policy_disc["models/mlp_policy_disc.py\n(discrete Policy variant)"]
    disc_mlp_policy["models/disc_mlp_policy.py\n(discrete Policy variant)"]
    mlp_critic["models/mlp_critic.py\nclass Value"]
    mlp_discriminator["models/mlp_discriminator.py\nclass Discriminator"]

    mlp_policy -->|"used by trpo_gym.py\nppo_gym.py\na2c_gym.py"| ex["examples/"]
    mlp_policy_disc -->|"used by ppo_gym_disc.py"| ex
    disc_mlp_policy -->|"used by ppo_gym_disc.py"| ex
    mlp_critic -->|"used by all examples/ and gail/"| ex
    mlp_discriminator -->|"used by gail/gail_gym.py"| gail["gail/"]
```

| File | Class | Output | Used For |
|---|---|---|---|
| `models/mlp_policy.py` | `Policy` | Gaussian `(mean, log_std, std)` | Continuous action policies |
| `models/mlp_policy_disc.py` | *(discrete variant)* | Softmax probabilities | Discrete action policies |
| `models/disc_mlp_policy.py` | *(discrete variant)* | Softmax probabilities | Discrete action policies |
| `models/mlp_critic.py` | `Value` | Scalar state value | Baseline for advantage estimation |
| `models/mlp_discriminator.py` | `Discriminator` | Sigmoid score ∈ (0, 1) | GAIL expert/agent classifier |

All models share a common MLP backbone: a `ModuleList` of `nn.Linear` layers (`affine_layers`) followed by an activation, then a task-specific output head. Output layer weights are initialized near zero (`mul_(0.1)`) to produce small initial actions.

Sources: [models/mlp_policy.py:6-69]()

---

## `utils/` — Shared Utilities

`utils/__init__.py` re-exports everything from all five submodules so callers can write `from utils import *`.

**Diagram: `utils/` submodules and their key symbols**

```mermaid
graph TD
    init["utils/__init__.py\n(re-exports all)"]

    torchpy["utils/torch.py"]
    mathpy["utils/math.py"]
    toolspy["utils/tools.py"]
    zfilterpy["utils/zfilter.py"]
    replaypy["utils/replay_memory.py"]

    torchpy -->|"get_flat_params_from()\nset_flat_params_to()\ncompute_flat_grad()\nget_flat_grad_from()\nto_device()\ntensor type aliases"| init
    mathpy -->|"normal_log_density()\nnormal_entropy()"| init
    toolspy -->|"assets_dir()"| init
    zfilterpy -->|"RunningStat\nZFilter"| init
    replaypy -->|"Transition\nMemory"| init
```

| Module | Key Symbols | Consumer |
|---|---|---|
| `utils/torch.py` | `get_flat_params_from`, `set_flat_params_to`, `compute_flat_grad`, `to_device` | `core/trpo.py` (conjugate gradient, L-BFGS-B) |
| `utils/math.py` | `normal_log_density`, `normal_entropy` | `models/mlp_policy.py` |
| `utils/tools.py` | `assets_dir()` | Any script reading from `assets/` |
| `utils/zfilter.py` | `RunningStat`, `ZFilter` | All `examples/` scripts as `running_state` |
| `utils/replay_memory.py` | `Transition`, `Memory` | `core/agent.py` inside `collect_samples()` |

Sources: [utils/__init__.py:1-5](), [utils/torch.py:1-74](), [utils/math.py:1-14](), [utils/tools.py:1-5]()

---

## `gail/` — Imitation Learning Scripts

| File | Role |
|---|---|
| `gail/save_expert_traj.py` | Loads a pre-trained `Policy`, runs it deterministically, serializes `(state, action)` pairs to `assets/expert_traj/` |
| `gail/gail_gym.py` | Loads expert trajectories and a `Discriminator`; interleaves discriminator BCELoss training with PPO policy updates using discriminator reward |

Both scripts depend on `core/`, `models/`, and `utils/` in the same pattern as the `examples/` scripts.

Sources: [README.md:31-35]()

---

## `assets/` — Serialized Artifacts

| Subdirectory | Content | Written By | Read By |
|---|---|---|---|
| `assets/learned_models/` | Pickled `(policy, running_state)` tuples, e.g., `Hopper-v2_ppo.p` | `examples/ppo_gym.py` (save) | `gail/save_expert_traj.py` (load) |
| `assets/expert_traj/` | Pickled lists of `(state, action)` arrays, e.g., `Hopper-v2_expert_traj.p` | `gail/save_expert_traj.py` | `gail/gail_gym.py` |

The path to `assets/` is resolved programmatically by `assets_dir()` in [utils/tools.py:4-5](), which anchors to the file's own location so the repo can be run from any working directory.

---

## How `examples/` Connects to `core/` and `models/`

The following sequence shows the call relationships for a typical PPO training iteration:

**Diagram: PPO training loop call flow (file-level)**

```mermaid
sequenceDiagram
    participant ex as "examples/ppo_gym.py"
    participant ag as "core/agent.py (Agent)"
    participant cm as "core/common.py"
    participant pp as "core/ppo.py"
    participant mn as "models/mlp_policy.py (Policy)"
    participant mv as "models/mlp_critic.py (Value)"

    ex->>ag: "agent.collect_samples(min_batch_size)"
    ag->>mn: "policy.select_action(state)"
    ag-->>ex: "batch, log"
    ex->>cm: "estimate_advantages(value_net, ...)"
    cm->>mv: "value_net(states)"
    cm-->>ex: "advantages, returns"
    ex->>pp: "ppo_step(policy_net, value_net, ...)"
    pp->>mn: "policy_net.get_log_prob(states, actions)"
    pp->>mv: "value_net(states)"
```

Sources: [core/agent.py:107-152](), [core/ppo.py:4-27](), [models/mlp_policy.py:39-55]()

---

# Page: Policy Gradient Methods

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

# Page: TRPO

# TRPO

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/agent.py](core/agent.py)
- [core/common.py](core/common.py)
- [core/trpo.py](core/trpo.py)
- [examples/trpo_gym.py](examples/trpo_gym.py)
- [models/mlp_policy.py](models/mlp_policy.py)

</details>



This page documents the end-to-end TRPO training pipeline: the orchestration script `examples/trpo_gym.py`, all command-line arguments, and the mechanics of `update_params()` and `trpo_step()`. For the shared concepts (actor-critic architecture, GAE, `ZFilter`, `Agent`) that all policy gradient methods use, see [Policy Gradient Methods](#2). For a technical deep-dive into `trpo_step`, `conjugate_gradients`, and `line_search` in isolation, see [TRPO Step](#4.2).

---

## Overview of the Training Pipeline

TRPO is the most algorithmically distinct of the three on-policy methods in this repo. Unlike PPO and A2C—which use Adam—TRPO computes a **natural policy gradient** using the Fisher Information Matrix and enforces a **KL-divergence constraint** via backtracking line search. The critic is updated with **L-BFGS-B** instead of Adam.

**Training pipeline overview:**

```mermaid
flowchart TD
    A["main_loop()"] --> B["agent.collect_samples(min_batch_size)"]
    B --> C["batch, log"]
    C --> D["update_params(batch)"]
    D --> E["estimate_advantages()"]
    E --> F["trpo_step()"]
    F --> G1["L-BFGS-B: update value_net"]
    F --> G2["conjugate_gradients: compute stepdir"]
    G2 --> G3["line_search: update policy_net"]
    A --> H["agent.collect_samples(eval_batch_size, mean_action=True)"]
    H --> I["log_eval (deterministic evaluation)"]
```

Sources: [examples/trpo_gym.py:103-125]()

---

## Command-Line Arguments

The script is invoked directly: `python examples/trpo_gym.py [args]`.

| Argument | Default | Description |
|---|---|---|
| `--env-name` | `Hopper-v2` | Gym environment ID |
| `--model-path` | `None` | Path to a pickled `(policy_net, value_net, running_state)` tuple to resume from |
| `--render` | `False` | Render the environment during collection |
| `--log-std` | `0.0` | Initial `action_log_std` for the continuous `Policy` |
| `--gamma` | `0.99` | Discount factor for GAE |
| `--tau` | `0.95` | GAE λ parameter |
| `--l2-reg` | `1e-3` | L2 weight decay applied to the value network in L-BFGS-B |
| `--max-kl` | `1e-2` | Maximum allowed KL divergence per policy update |
| `--damping` | `1e-2` | Tikhonov damping added to Fisher-vector products |
| `--num-threads` | `4` | Number of parallel sample-collection workers |
| `--seed` | `1` | RNG seed for NumPy, PyTorch, and Gym |
| `--min-batch-size` | `2048` | Minimum timesteps collected before each update |
| `--eval-batch-size` | `2048` | Timesteps collected for deterministic evaluation |
| `--max-iter-num` | `500` | Total number of training iterations |
| `--log-interval` | `1` | Frequency (in iterations) for printing logs |
| `--save-model-interval` | `0` | Frequency for saving a checkpoint; `0` disables saving |
| `--gpu-index` | `0` | Which CUDA device to use (ignored if no GPU) |

Sources: [examples/trpo_gym.py:18-52]()

---

## Initialization

At startup, the script:

1. **Creates the Gym environment** and inspects `env.action_space.shape` to set `is_disc_action`.
2. **Instantiates `running_state`** as a `ZFilter` with `clip=5`, applied to every state observation.
3. **Builds networks**: if `--model-path` is not set, creates a fresh `Policy` (continuous) or `DiscretePolicy` (discrete) and a `Value` network. If a path is given, all three objects are deserialized from a pickle file together.
4. **Creates the `Agent`**, passing `env`, `policy_net`, `device`, `running_state`, and `num_threads`.

```mermaid
flowchart LR
    envcheck["is_disc_action check"] --> P["Policy(state_dim, action_dim)"]
    envcheck --> DP["DiscretePolicy(state_dim, n)"]
    P --> PN["policy_net"]
    DP --> PN
    V["Value(state_dim)"] --> VN["value_net"]
    ZF["ZFilter((state_dim,), clip=5)"] --> RS["running_state"]
    PN --> AG["Agent(env, policy_net, device, running_state, num_threads)"]
    VN --> trpo["trpo_step()"]
    RS --> AG
```

Sources: [examples/trpo_gym.py:60-85]()

---

## The Main Loop

Each iteration of `main_loop()` performs three steps:

1. **Collect training samples** — `agent.collect_samples(min_batch_size)` runs the stochastic policy across `num_threads` parallel workers until at least `min_batch_size` timesteps are gathered.
2. **Update parameters** — `update_params(batch)` estimates advantages and runs the TRPO update.
3. **Evaluate** — `agent.collect_samples(eval_batch_size, mean_action=True)` runs the *deterministic* policy (using the distribution mean instead of sampling) to produce an unbiased performance estimate.

The log printed each iteration includes `train_R_avg`, `eval_R_avg`, `T_sample`, `T_update`, and `T_eval`.

Model checkpointing (when `--save-model-interval > 0`) moves both networks to CPU, pickles the triple `(policy_net, value_net, running_state)` to `assets/learned_models/{env_name}_trpo.p`, then moves the networks back to the training device.

Sources: [examples/trpo_gym.py:103-128]()

---

## `update_params(batch)`

This function converts the raw `batch` (a named-tuple of numpy arrays from `Memory.sample()`) into tensors and orchestrates the TRPO update.

**Step-by-step:**

```mermaid
sequenceDiagram
    participant UP as "update_params()"
    participant VN as "value_net"
    participant EA as "estimate_advantages()"
    participant TS as "trpo_step()"

    UP->>VN: "forward(states) [no_grad]"
    VN-->>UP: "values"
    UP->>EA: "rewards, masks, values, gamma, tau, device"
    EA-->>UP: "advantages, returns"
    UP->>TS: "policy_net, value_net, states, actions, returns, advantages, max_kl, damping, l2_reg"
    TS-->>UP: "success (bool)"
```

1. **Tensor conversion** — `states`, `actions`, `rewards`, and `masks` are converted from numpy arrays to `torch.float64` tensors on the target device.
2. **Baseline evaluation** — `value_net(states)` is called under `torch.no_grad()` to get current value estimates.
3. **Advantage estimation** — `estimate_advantages(rewards, masks, values, gamma, tau, device)` computes GAE advantages and discounted returns. See [Advantage Estimation](#4.5).
4. **TRPO update** — `trpo_step(...)` updates both networks. See below.

Sources: [examples/trpo_gym.py:88-100]()

---

## `trpo_step()`: How the Update Works

`trpo_step` in [core/trpo.py]() performs two sequential updates: first the critic (value network), then the actor (policy network).

### Critic Update: L-BFGS-B

The value network is updated by minimizing MSE loss plus L2 weight decay, using SciPy's `fmin_l_bfgs_b` optimizer. The objective is:

```
value_loss = mean((value_net(states) - returns)²) + l2_reg * sum(param²)
```

`get_value_loss` is a closure that sets the flat parameter vector into `value_net`, computes the loss, calls `.backward()`, and returns `(loss_value, flat_gradient)` as required by `fmin_l_bfgs_b`. The optimizer runs for up to 25 iterations.

This is the key difference from PPO and A2C, which use Adam for the value network.

Sources: [core/trpo.py:43-62]()

### Policy Update: Natural Gradient + Line Search

The policy update avoids gradient descent entirely in favor of a natural gradient step constrained by a KL budget.

**Policy update flow:**

```mermaid
flowchart TD
    A["compute get_loss() and its gradient loss_grad"] --> B["conjugate_gradients(Fvp, -loss_grad, 10)"]
    B --> C["stepdir"]
    C --> D["scale stepdir to satisfy max_kl constraint → fullstep"]
    D --> E["line_search(policy_net, get_loss, prev_params, fullstep, expected_improve)"]
    E --> F["set_flat_params_to(policy_net, new_params)"]
```

**Key quantities:**

| Symbol | Code | Meaning |
|---|---|---|
| `loss` | `get_loss()` | Importance-weighted policy loss: `-mean(advantages * exp(log_π - log_π_old))` |
| `loss_grad` | flat gradient of `loss` | Direction of steepest descent in parameter space |
| `Fvp` | `Fvp_fim` or `Fvp_direct` | Fisher-vector product operator (F·v) |
| `stepdir` | output of `conjugate_gradients` | Natural gradient direction: F⁻¹ · loss_grad |
| `lm` | `sqrt(max_kl / (0.5 * sₜFsₜ))` | Scalar to scale `stepdir` to exactly hit the KL budget |
| `fullstep` | `stepdir * lm` | Proposed full Newton step |

Sources: [core/trpo.py:64-123]()

#### Fisher-Vector Product (`Fvp`)

Two implementations are provided, selected by the `use_fim` flag (default `True`):

- **`Fvp_fim`** — Uses the analytic Fisher Information Matrix from `policy_net.get_fim(states)`. Avoids a full Hessian computation by exploiting the diagonal structure of the Gaussian policy's FIM. More efficient.
- **`Fvp_direct`** — Computes `Hessian(KL) · v` via two passes of `torch.autograd.grad` with `create_graph=True`. More general but slower.

Both implementations add `v * damping` at the end (Tikhonov regularization) to keep the Fisher matrix well-conditioned. The `--damping` argument controls this term.

Sources: [core/trpo.py:75-108]()

#### Conjugate Gradients

`conjugate_gradients(Avp_f, b, nsteps=10)` solves `F·x = b` iteratively without ever materializing the full Fisher matrix. It terminates early if the residual `r·r < 1e-10`.

Sources: [core/trpo.py:6-22]()

#### Line Search

`line_search` performs backtracking with geometric step sizes `[1, 0.5, 0.25, ...]` (up to 10 backtracks). A step is accepted when:

```
actual_improvement / expected_improvement > 0.1
```

If no step is accepted, the policy parameters are left unchanged.

Sources: [core/trpo.py:25-38]()

---

## How TRPO Differs from PPO and A2C

| Property | TRPO | PPO | A2C |
|---|---|---|---|
| Policy optimizer | Natural gradient + line search | Adam (clipped surrogate) | Adam |
| Value optimizer | L-BFGS-B | Adam (multi-epoch loop) | Adam |
| KL enforcement | Hard constraint via `max_kl` | Soft via `clip_epsilon` | None |
| Update frequency | Once per batch | Multiple mini-batch epochs | Once per batch |
| Higher-order gradients | Yes (FIM or KL Hessian) | No | No |
| Relevant step function | `trpo_step` | `ppo_step` | `a2c_step` |

The absence of an Adam optimizer in TRPO means there are no optimizer state dictionaries to save or restore — only the flat parameter vectors of `policy_net` and `value_net` matter.

Sources: [core/trpo.py:41-124](), [examples/trpo_gym.py:88-100]()

---

## Module Dependency Map

```mermaid
flowchart TD
    TG["examples/trpo_gym.py"] --> AG["core/agent.py: Agent"]
    TG --> TS["core/trpo.py: trpo_step"]
    TG --> CM["core/common.py: estimate_advantages"]
    TG --> PL["models/mlp_policy.py: Policy"]
    TG --> PD["models/mlp_policy_disc.py: DiscretePolicy"]
    TG --> VL["models/mlp_critic.py: Value"]
    TG --> UT["utils: ZFilter, to_device, assets_dir"]
    TS --> CG["core/trpo.py: conjugate_gradients"]
    TS --> LS["core/trpo.py: line_search"]
    TS --> FP["utils/torch.py: get_flat_params_from, set_flat_params_to, compute_flat_grad"]
    TS --> SO["scipy.optimize.fmin_l_bfgs_b"]
    PL --> FIM["Policy.get_fim()"]
    PL --> KL["Policy.get_kl()"]
    PL --> LP["Policy.get_log_prob()"]
    FIM --> TS
    KL --> TS
    LP --> TS
```

Sources: [examples/trpo_gym.py:1-16](), [core/trpo.py:1-5](), [models/mlp_policy.py:57-69]()

---

# Page: PPO

# PPO

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/agent.py](core/agent.py)
- [core/common.py](core/common.py)
- [core/ppo.py](core/ppo.py)
- [examples/ppo_gym.py](examples/ppo_gym.py)
- [models/mlp_policy.py](models/mlp_policy.py)
- [utils/__init__.py](utils/__init__.py)
- [utils/math.py](utils/math.py)
- [utils/tools.py](utils/tools.py)

</details>



This page documents the Proximal Policy Optimization (PPO) training pipeline implemented in this repository. It covers the orchestration script `examples/ppo_gym.py`, the `update_params` training loop, the mini-batch epoch structure, and the `ppo_step` function in `core/ppo.py`.

For the low-level mechanics of the `ppo_step` function in isolation, see [PPO Step](#4.3). For the `Agent` sample collector used here, see [Agent and Sample Collection](#4.1). For advantage estimation, see [Advantage Estimation](#4.5). For the TRPO and A2C algorithms, which share the same actor-critic structure, see [TRPO](#2.1) and [A2C](#2.3).

---

## Entry Point

The primary script is `examples/ppo_gym.py`. It handles both continuous and discrete action spaces using a single script, selecting the policy network class based on the environment's action space at startup.

A discrete-action variant is also referenced in the codebase (`DiscretePolicy` from `models/mlp_policy_disc.py`), but the environment type detection inside `ppo_gym.py` is sufficient to handle both cases automatically via the `is_disc_action` flag [examples/ppo_gym.py:63]().

---

## Command-Line Arguments

| Argument | Default | Description |
|---|---|---|
| `--env-name` | `Hopper-v2` | Gym environment name |
| `--model-path` | _(none)_ | Path to a pre-trained model pickle; if omitted, initializes fresh networks |
| `--render` | `False` | Render the environment during training sample collection |
| `--log-std` | `0.0` | Initial log standard deviation for the continuous policy |
| `--gamma` | `0.99` | Discount factor for reward |
| `--tau` | `0.95` | GAE lambda parameter for advantage estimation |
| `--l2-reg` | `1e-3` | L2 regularization coefficient applied to value network weights |
| `--learning-rate` | `3e-4` | Adam learning rate for both policy and value optimizers |
| `--clip-epsilon` | `0.2` | PPO probability ratio clipping bound |
| `--num-threads` | `4` | Number of parallel worker processes for sample collection |
| `--seed` | `1` | Random seed for NumPy, PyTorch, and the environment |
| `--min-batch-size` | `2048` | Minimum number of environment steps collected per iteration |
| `--eval-batch-size` | `2048` | Steps collected during deterministic evaluation per iteration |
| `--max-iter-num` | `500` | Total number of training iterations |
| `--log-interval` | `1` | How often (in iterations) to print training statistics |
| `--save-model-interval` | `0` | Save model every N iterations; `0` disables saving |
| `--gpu-index` | `0` | CUDA device index |

Sources: [examples/ppo_gym.py:18-52]()

---

## Training Pipeline

**PPO Training Loop (`main_loop` → `update_params`)**

```mermaid
flowchart TD
    A["main_loop()"] --> B["agent.collect_samples(min_batch_size)"]
    B --> C["batch, log"]
    C --> D["update_params(batch, i_iter)"]
    D --> E["estimate_advantages()"]
    E --> F["advantages, returns"]
    F --> G["Shuffle + mini-batch split\n(optim_epochs=10, optim_batch_size=64)"]
    G --> H["ppo_step() per mini-batch"]
    H --> I["policy_net updated (Adam)"]
    H --> J["value_net updated (Adam)"]
    D --> K["agent.collect_samples(eval_batch_size,\nmean_action=True)"]
    K --> L["log_eval (deterministic reward)"]
    L --> M["Log / save model"]
    M --> A
```

Sources: [examples/ppo_gym.py:126-151]()

---

## Network Setup

At startup, `ppo_gym.py` constructs two networks and two Adam optimizers:

- **`policy_net`**: `Policy(state_dim, action_dim)` for continuous actions, or `DiscretePolicy(state_dim, n_actions)` for discrete actions [examples/ppo_gym.py:73-80]()
- **`value_net`**: `Value(state_dim)` — scalar output critic [examples/ppo_gym.py:78]()
- **`optimizer_policy`**: `torch.optim.Adam` over `policy_net.parameters()` [examples/ppo_gym.py:84]()
- **`optimizer_value`**: `torch.optim.Adam` over `value_net.parameters()` [examples/ppo_gym.py:85]()

The `is_disc_action` flag is set by checking whether the environment's action space has shape `(0,)` (i.e., `Discrete`) [examples/ppo_gym.py:63]().

Two constants are hardcoded in the script:

```
optim_epochs = 10
optim_batch_size = 64
```

These control the number of passes through the collected batch and the size of each mini-batch fed to `ppo_step` [examples/ppo_gym.py:88-89]().

---

## `update_params` Function

The `update_params` function at [examples/ppo_gym.py:95-123]() performs the following steps:

1. **Convert batch to tensors** — stacks `state`, `action`, `reward`, and `mask` arrays from the collected `batch` into `float64` tensors on the target device.

2. **Compute baseline values and fixed log-probs** — runs `value_net` and `policy_net.get_log_prob` under `torch.no_grad()` to obtain the pre-update value estimates and the reference log-probabilities `fixed_log_probs`. These are frozen and used as the denominator in the PPO probability ratio throughout all mini-batch updates.

3. **Estimate advantages** — calls `estimate_advantages(rewards, masks, values, gamma, tau, device)` from `core/common.py` to compute GAE advantages and target returns.

4. **Mini-batch PPO update loop** — iterates `optim_epochs` times. Each epoch:
   - Randomly shuffles all data with `np.random.shuffle`
   - Splits into mini-batches of size `optim_batch_size`
   - Calls `ppo_step(...)` once per mini-batch

Sources: [examples/ppo_gym.py:95-123]()

---

## Mini-Batch Epoch Loop

**Data flow through the mini-batch update**

```mermaid
flowchart LR
    RAW["Raw batch\n(states, actions,\nrewards, masks)"] --> FLP["fixed_log_probs\nvalues\n(frozen, no_grad)"]
    RAW --> ADV["estimate_advantages()\n→ advantages, returns"]
    FLP --> LOOP
    ADV --> LOOP

    subgraph LOOP["optim_epochs=10 iterations"]
        SH["Shuffle indices\nnp.random.shuffle(perm)"] --> SPLIT["Split into mini-batches\noptim_batch_size=64"]
        SPLIT --> STEP["ppo_step(\n  policy_net, value_net,\n  optimizer_policy, optimizer_value,\n  optim_value_iternum=1,\n  states_b, actions_b,\n  returns_b, advantages_b,\n  fixed_log_probs_b,\n  clip_epsilon, l2_reg\n)"]
    end
```

The number of mini-batches per epoch is `ceil(N / 64)` where `N` is the total number of collected steps [examples/ppo_gym.py:108]().

Sources: [examples/ppo_gym.py:107-123]()

---

## `ppo_step` Function

`ppo_step` in `core/ppo.py` performs one update of both the policy and value networks given a single mini-batch.

**Critic update:**

The value loss is MSE between predicted values and target returns, plus L2 weight decay applied manually over all value network parameters:

```
value_loss = mean((value_net(states) - returns)²)
           + l2_reg * Σ param²
```

[core/ppo.py:8-16]()

**Policy update (clipped surrogate objective):**

```
ratio  = exp(log_prob_new - log_prob_fixed)
surr1  = ratio * advantages
surr2  = clamp(ratio, 1 - ε, 1 + ε) * advantages
loss   = -mean(min(surr1, surr2))
```

Gradient norms are clipped to 40 before the optimizer step [core/ppo.py:26]().

[core/ppo.py:18-27]()

---

## `ppo_step` Internals Diagram

**`ppo_step` code-level data flow**

```mermaid
flowchart TD
    IN1["states_b"] --> VP["value_net(states_b)\n→ values_pred"]
    IN2["returns_b"] --> VL["value_loss = MSE + L2_reg"]
    VP --> VL
    VL --> OV["optimizer_value.zero_grad()\n.backward() / .step()"]

    IN1 --> LP["policy_net.get_log_prob(states_b, actions_b)\n→ log_probs"]
    IN3["actions_b"] --> LP
    LP --> R["ratio = exp(log_probs - fixed_log_probs)"]
    IN4["fixed_log_probs_b"] --> R
    IN5["advantages_b"] --> S1["surr1 = ratio * advantages"]
    R --> S1
    R --> S2["surr2 = clamp(ratio, 1-ε, 1+ε) * advantages"]
    IN5 --> S2
    S1 --> PL["policy_surr = -min(surr1, surr2).mean()"]
    S2 --> PL
    PL --> OP["optimizer_policy.zero_grad()\n.backward()\nclip_grad_norm_(40)\n.step()"]
```

Sources: [core/ppo.py:1-27]()

---

## Continuous vs. Discrete Action Spaces

The `ppo_gym.py` script supports both action space types without requiring separate scripts. The distinction is made at model construction time.

| Property | Continuous | Discrete |
|---|---|---|
| Network class | `Policy` (mlp_policy.py) | `DiscretePolicy` (mlp_policy_disc.py) |
| `is_disc_action` | `False` | `True` |
| Action distribution | Gaussian (parameterized by `log_std`) | Categorical (softmax output) |
| Action selection | `policy_net.select_action(state_var)` → sampled from normal | `policy_net.select_action(state_var)` → multinomial sample |
| `get_log_prob` | `normal_log_density` from `utils/math.py` | Log of softmax probability |
| `--log-std` arg | Meaningful (sets initial std) | Ignored |

The `is_disc_action` flag controls how actions are cast in `core/agent.py`: discrete actions are cast to `int`, continuous actions to `np.float64` [core/agent.py:42]().

For a full reference on the policy network internals, see [Policy Networks](#5.1).

Sources: [examples/ppo_gym.py:63-85](), [core/agent.py:42]()

---

## Model Saving and Loading

When `--model-path` is provided, the script unpickles a `(policy_net, value_net, running_state)` tuple directly [examples/ppo_gym.py:80]().

When `--save-model-interval > 0`, the same tuple is serialized to `assets/learned_models/{env_name}_ppo.p` at the configured interval. The networks are moved to CPU before pickling and restored to the GPU afterward [examples/ppo_gym.py:141-145]().

The `running_state` is a `ZFilter` instance that maintains running mean and variance for state normalization. It is saved with the model so that a loaded policy can normalize states identically to how it was trained. See [ZFilter and Replay Memory](#6.2) for details.

Sources: [examples/ppo_gym.py:141-145](), [examples/ppo_gym.py:64]()

---

## Evaluation Pass

Each iteration ends with a deterministic evaluation call:

```python
_, log_eval = agent.collect_samples(args.eval_batch_size, mean_action=True)
```

The `mean_action=True` flag causes `collect_samples` in `core/agent.py` to use `policy(state_var)[0][0]` (the mean of the distribution) rather than `policy.select_action(...)`, eliminating stochastic exploration noise [core/agent.py:38-41](). The `log_eval['avg_reward']` from this pass is printed as `eval_R_avg` and reflects true policy performance without exploration variance.

Sources: [examples/ppo_gym.py:133-139](), [core/agent.py:38-41]()

---

# Page: A2C

# A2C

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/a2c.py](core/a2c.py)
- [core/agent.py](core/agent.py)
- [core/common.py](core/common.py)
- [examples/a2c_gym.py](examples/a2c_gym.py)
- [models/mlp_policy.py](models/mlp_policy.py)

</details>



This page documents the A2C (Advantage Actor-Critic) training pipeline as implemented in this repository. It covers the entry-point script `examples/a2c_gym.py`, all command-line arguments, the single-pass parameter update, and how the `a2c_step` function fits into the training loop.

For the low-level mechanics of the `a2c_step` function (loss formulas, gradient clipping), see [A2C Step](#4.4). For the sample collector used by this script, see [Agent and Sample Collection](#4.1). For PPO and TRPO, which share the same actor-critic backbone and GAE estimation, see [PPO](#2.2) and [TRPO](#2.1).

---

## Overview

A2C is an on-policy actor-critic algorithm. Each iteration collects a batch of environment experience, estimates advantages using Generalized Advantage Estimation (GAE), then performs a **single gradient update** to both the policy network and the value network. There is no mini-batch epoch loop (unlike PPO) and no natural gradient / line search (unlike TRPO).

**Training pipeline diagram**

```mermaid
flowchart TD
    A["main_loop()"] --> B["agent.collect_samples(min_batch_size)"]
    B --> C["batch, log"]
    A --> D["update_params(batch)"]
    D --> E["estimate_advantages(rewards, masks, values, gamma, tau, device)"]
    E --> F["advantages, returns"]
    D --> G["a2c_step(policy_net, value_net, optimizer_policy, optimizer_value, ...)"]
    G --> H["value_net update (MSE + L2 reg)"]
    G --> I["policy_net update (negative log-prob * advantage)"]
    A --> J["agent.collect_samples(eval_batch_size, mean_action=True)"]
    J --> K["log_eval"]
    A --> L["logging / model save"]
```

Sources: [examples/a2c_gym.py:102-127]()

---

## Command-Line Arguments

The script is launched as `python examples/a2c_gym.py [args]`.

| Argument | Type | Default | Description |
|---|---|---|---|
| `--env-name` | str | `Hopper-v2` | Gym environment name |
| `--model-path` | str | `None` | Path to a pre-trained model pickle to resume from |
| `--render` | flag | `False` | Render the environment during training collection |
| `--log-std` | float | `0.0` | Initial log standard deviation for the continuous policy |
| `--gamma` | float | `0.99` | Discount factor for GAE |
| `--tau` | float | `0.95` | GAE smoothing parameter (λ) |
| `--l2-reg` | float | `1e-3` | L2 regularization coefficient for the value network |
| `--num-threads` | int | `4` | Number of parallel worker processes for sample collection |
| `--seed` | int | `1` | Random seed |
| `--min-batch-size` | int | `2048` | Minimum timesteps collected per update |
| `--eval-batch-size` | int | `2048` | Timesteps collected for deterministic evaluation |
| `--max-iter-num` | int | `500` | Total number of training iterations |
| `--log-interval` | int | `1` | Print log every N iterations |
| `--save-model-interval` | int | `0` | Save model every N iterations (0 = never) |
| `--gpu-index` | int | `0` | CUDA device index |

Sources: [examples/a2c_gym.py:18-48]()

---

## Initialization

**Environment and state normalization**

The script inspects `env.action_space.shape` to determine whether the task has a discrete or continuous action space:

```
is_disc_action = len(env.action_space.shape) == 0
```

A `ZFilter` with `clip=5` is created as `running_state` to normalize incoming observations online. See [ZFilter and Replay Memory](#6.2) for details.

**Network construction**

| Condition | Policy network | Value network |
|---|---|---|
| `is_disc_action` is `True` | `DiscretePolicy(state_dim, env.action_space.n)` | `Value(state_dim)` |
| `is_disc_action` is `False` | `Policy(state_dim, env.action_space.shape[0], log_std=args.log_std)` | `Value(state_dim)` |
| `--model-path` provided | loaded from pickle | loaded from pickle |

Both networks are moved to the target device immediately after construction.

**Optimizers**

Both policy and value networks use `Adam` with a fixed learning rate of `0.01`:

- `optimizer_policy = torch.optim.Adam(policy_net.parameters(), lr=0.01)`
- `optimizer_value = torch.optim.Adam(value_net.parameters(), lr=0.01)`

Unlike TRPO (which uses L-BFGS-B for the critic and a natural gradient step for the policy), A2C uses first-order Adam for both.

Sources: [examples/a2c_gym.py:56-84]()

---

## Training Loop

Each iteration of `main_loop()` performs these steps in sequence:

```mermaid
sequenceDiagram
    participant ML as "main_loop()"
    participant AG as "Agent.collect_samples()"
    participant UP as "update_params()"
    participant EA as "estimate_advantages()"
    participant A2C as "a2c_step()"
    participant AG2 as "Agent.collect_samples(mean_action=True)"

    ML->>AG: "collect_samples(min_batch_size)"
    AG-->>ML: "batch, log"
    ML->>UP: "update_params(batch)"
    UP->>EA: "estimate_advantages(rewards, masks, values, gamma, tau, device)"
    EA-->>UP: "advantages, returns"
    UP->>A2C: "a2c_step(...)"
    A2C-->>UP: "(critic updated, policy updated)"
    ML->>AG2: "collect_samples(eval_batch_size, mean_action=True)"
    AG2-->>ML: "_, log_eval"
    ML->>ML: "log / save model"
```

Sources: [examples/a2c_gym.py:102-127]()

### Step 1 — Sample Collection

```python
batch, log = agent.collect_samples(args.min_batch_size, render=args.render)
```

`Agent.collect_samples` distributes `min_batch_size` timesteps across `num_threads` worker processes, merges their `Memory` buffers, and returns a single `batch` namedtuple. See [Agent and Sample Collection](#4.1).

### Step 2 — Parameter Update (`update_params`)

[examples/a2c_gym.py:87-99]()

1. Stack raw numpy arrays from `batch` into tensors and move them to `device`.
2. Compute `values = value_net(states)` under `torch.no_grad()`.
3. Call `estimate_advantages(rewards, masks, values, args.gamma, args.tau, device)` to get `advantages` and `returns`. See [Advantage Estimation](#4.5).
4. Call `a2c_step(...)` — a single forward-backward pass that updates both networks.

There is **no epoch loop** and **no mini-batch splitting**: the entire collected batch is used in one gradient step.

### Step 3 — Evaluation

```python
_, log_eval = agent.collect_samples(args.eval_batch_size, mean_action=True)
```

Passing `mean_action=True` makes the policy use its mean output (no noise), giving a deterministic performance estimate separate from the noisy training rollouts.

### Step 4 — Logging and Saving

The log line printed every `--log-interval` iterations includes:

| Field | Meaning |
|---|---|
| `T_sample` | Wall time for training sample collection |
| `T_update` | Wall time for `update_params` |
| `T_eval` | Wall time for deterministic evaluation collection |
| `train_R_min/max/avg` | Episode reward statistics from training rollouts |
| `eval_R_avg` | Average episode reward from deterministic rollouts |

When `save_model_interval > 0` and the iteration is a multiple of that interval, the script serializes `(policy_net, value_net, running_state)` to `assets/learned_models/{env_name}_a2c.p`. Both networks are moved to CPU before pickling, then back to `device` afterwards.

Sources: [examples/a2c_gym.py:102-127]()

---

## The `a2c_step` Function

`a2c_step` lives in `core/a2c.py` and performs one complete actor-critic gradient update.

**Component relationships**

```mermaid
flowchart LR
    subgraph "update_params() in a2c_gym.py"
        UP["states, actions, returns, advantages"]
    end
    subgraph "core/a2c.py"
        A2C["a2c_step(policy_net, value_net,\noptimizer_policy, optimizer_value,\nstates, actions, returns, advantages, l2_reg)"]
        CRITIC["value_net forward\nMSE loss + L2 reg\noptimizer_value.step()"]
        ACTOR["policy_net.get_log_prob()\nneg log-prob * advantages\nclip_grad_norm_(40)\noptimizer_policy.step()"]
        A2C --> CRITIC
        A2C --> ACTOR
    end
    UP --> A2C
```

**Update order:** The critic is updated first, then the policy.

| Step | Operation | Formula |
|---|---|---|
| Critic forward | `value_net(states)` | predicted values |
| Critic loss | MSE + L2 regularization | `(values_pred - returns)² + l2_reg * Σ‖θ‖²` |
| Critic backward | `optimizer_value.step()` | Adam step |
| Policy log-prob | `policy_net.get_log_prob(states, actions)` | `log π(a|s)` |
| Policy loss | Negative weighted log-prob | `−mean(log π(a|s) * advantages)` |
| Gradient clipping | `clip_grad_norm_(policy_net.parameters(), 40)` | max norm = 40 |
| Policy backward | `optimizer_policy.step()` | Adam step |

For the full implementation details, see [A2C Step](#4.4).

Sources: [core/a2c.py:1-23](), [examples/a2c_gym.py:87-99]()

---

## Key Differences from PPO and TRPO

| Feature | A2C | PPO | TRPO |
|---|---|---|---|
| Script | `examples/a2c_gym.py` | `examples/ppo_gym.py` | `examples/trpo_gym.py` |
| Core update | `a2c_step` | `ppo_step` | `trpo_step` |
| Policy optimizer | Adam (lr=0.01) | Adam | Natural gradient + line search |
| Value optimizer | Adam (lr=0.01) | Adam | L-BFGS-B |
| Mini-batch epochs | No | Yes (`optim_epochs`) | No |
| Clip objective | No | Yes (`clip_epsilon`) | No (KL constraint) |
| Gradient clipping | Yes (norm=40) | Yes (norm=40) | No |

Sources: [examples/a2c_gym.py:80-99](), [core/a2c.py:1-23]()

---

# Page: Generative Adversarial Imitation Learning (GAIL)

# Generative Adversarial Imitation Learning (GAIL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/expert_traj/Hopper-v2_expert_traj.p](assets/expert_traj/Hopper-v2_expert_traj.p)
- [assets/learned_models/Hopper-v2_ppo.p](assets/learned_models/Hopper-v2_ppo.p)
- [gail/gail_gym.py](gail/gail_gym.py)
- [gail/save_expert_traj.py](gail/save_expert_traj.py)

</details>



## Purpose and Scope

This page describes GAIL as implemented in the `gail/` directory of this repository. It covers the end-to-end pipeline: collecting expert demonstrations, training the discriminator, and running policy optimization against the discriminator reward. The GAIL implementation reuses the PPO policy update core (see [PPO](#2.2)) and the agent/sample collection infrastructure (see [Agent and Sample Collection](#4.1)).

For details on the discriminator network architecture, see [Discriminator Network](#5.3). For the PPO update step used inside the GAIL loop, see [PPO Step](#4.3).

---

## Conceptual Overview

GAIL trains a policy to imitate expert behavior without access to a reward signal from the environment. Instead, it trains a **discriminator** to distinguish between state-action pairs from the expert and from the learned policy, and uses the discriminator's output as a surrogate reward.

The pipeline has two distinct phases:

**Phase 1 — Expert Trajectory Collection**
Run a pre-trained policy deterministically to record state-action pairs.

**Phase 2 — Imitation Learning**
Train a discriminator alongside a PPO policy. The discriminator's output replaces the environment reward.

**Training Loop (GAIL)**

```mermaid
flowchart TD
    A["Agent collects trajectories\n(using expert_reward)"] --> B["update_params()"]
    B --> C["estimate_advantages()"]
    B --> D["Update Discriminator\n(BCELoss, 1 iteration)"]
    B --> E["PPO mini-batch update\n(10 epochs, batch=64)"]
    D --> F["discrim_net outputs"]
    F --> G["expert_reward = -log(D(s,a))"]
    G --> A
```

Sources: [gail/gail_gym.py:109-148]()

---

## Phase 1: Saving Expert Trajectories

**Script:** `gail/save_expert_traj.py`

### What it does

1. Loads a pre-trained `policy_net`, its associated `value_net` (unused), and the `running_state` (`ZFilter`) from a pickle file at `--model-path`.
2. Sets `running_state.fix = True` to freeze the normalizer statistics — no updates to the running mean/variance occur during collection.
3. Runs the policy **deterministically** by taking the mean action (`policy_net(state_var)[0][0]`) rather than sampling.
4. Appends concatenated `[state, action]` vectors to `expert_traj` at every timestep.
5. Stops when the total step count reaches `--max-expert-state-num`.
6. Saves `(expert_traj, running_state)` as a `.p` pickle file to `assets/expert_traj/`.

### Key implementation details

| Detail | Code reference |
|---|---|
| Load pre-trained model | [gail/save_expert_traj.py:33]() |
| Freeze `ZFilter` | [gail/save_expert_traj.py:34]() |
| Mean (deterministic) action | [gail/save_expert_traj.py:51]() |
| Append `[state, action]` | [gail/save_expert_traj.py:60]() |
| Serialize output | [gail/save_expert_traj.py:77]() |

### Command-line arguments

| Argument | Default | Description |
|---|---|---|
| `--env-name` | `Hopper-v2` | Gym environment name |
| `--model-path` | *(required)* | Path to the pre-trained policy pickle |
| `--render` | `False` | Render environment during collection |
| `--seed` | `1` | Random seed |
| `--max-expert-state-num` | `50000` | Max total steps to collect |

### Output format

The output file is a tuple `(expert_traj, running_state)` where:
- `expert_traj` is a NumPy array of shape `(N, state_dim + action_dim)` — each row is a concatenated state-action pair.
- `running_state` is the frozen `ZFilter` instance that was used during collection. It is reloaded in Phase 2 to ensure consistent state normalization.

Sources: [gail/save_expert_traj.py:1-77]()

---

## Phase 2: GAIL Training

**Script:** `gail/gail_gym.py`

### Initialization

The script initializes three networks and three Adam optimizers:

```mermaid
flowchart LR
    subgraph "Networks"
        PN["policy_net\n(Policy or DiscretePolicy)"]
        VN["value_net\n(Value)"]
        DN["discrim_net\n(Discriminator)"]
    end
    subgraph "Optimizers"
        OP["optimizer_policy\n(Adam, lr=3e-4)"]
        OV["optimizer_value\n(Adam, lr=3e-4)"]
        OD["optimizer_discrim\n(Adam, lr=3e-4)"]
    end
    PN --- OP
    VN --- OV
    DN --- OD
```

The discriminator input dimension is `state_dim + action_dim` [gail/gail_gym.py:81]().

The expert trajectory and its associated `ZFilter` are loaded from the pickle file, and `running_state.fix = True` is set immediately to keep the normalizer frozen throughout training [gail/gail_gym.py:94-95]().

Sources: [gail/gail_gym.py:75-95]()

---

### The Discriminator Reward

The `expert_reward` function computes the surrogate reward used in place of the environment reward:

```
expert_reward(state, action) = -log( D(state ⊕ action) )
```

where `D` is `discrim_net` and `⊕` denotes horizontal concatenation.

[gail/gail_gym.py:98-101]()

This reward is highest when the discriminator classifies the state-action pair as expert-like (output close to 0 under the labeling convention used here — see discriminator update below for label assignments).

The `expert_reward` function is passed to the `Agent` as `custom_reward` [gail/gail_gym.py:105-106](). When set, the `Agent` calls this function instead of recording the environment reward. For full details on how `Agent` handles `custom_reward`, see [Agent and Sample Collection](#4.1).

Sources: [gail/gail_gym.py:98-106]()

---

### GPU / CPU Transfer Pattern

The discriminator must be on CPU during sample collection because the `Agent` workers run on CPU. Before and after each call to `agent.collect_samples()`, the discriminator is explicitly moved:

- `discrim_net.to(torch.device('cpu'))` before collection
- `discrim_net.to(device)` before parameter updates

This pattern applies to both the training collection pass and the evaluation pass [gail/gail_gym.py:154-164]().

Sources: [gail/gail_gym.py:151-165]()

---

### Parameter Update: `update_params()`

Each iteration calls `update_params(batch, i_iter)`, which performs three sequential steps:

**Step 1 — Advantage Estimation**

States, actions, rewards (discriminator rewards), and masks are extracted from the batch. Value estimates and fixed log-probabilities are computed under `torch.no_grad()`. `estimate_advantages()` is called to compute GAE advantages and returns.

[gail/gail_gym.py:110-119]()

**Step 2 — Discriminator Update (1 iteration)**

Labels follow the convention that **agent** samples are labeled `1` and **expert** samples are labeled `0`. The loss is:

```
L_discrim = BCE(D(s_agent, a_agent), 1) + BCE(D(s_expert, a_expert), 0)
```

This trains `D` to output `1` for agent behavior and `0` for expert behavior, making `-log(D(s,a))` a high reward when the agent fools the discriminator into outputting near `0`.

[gail/gail_gym.py:122-130]()

**Step 3 — PPO Policy Update (10 epochs, mini-batches of 64)**

Data is shuffled and split into mini-batches. `ppo_step()` is called on each mini-batch with `clip_epsilon` and `l2_reg` from the command-line arguments.

[gail/gail_gym.py:132-148]()

---

### Full Iteration Flow

```mermaid
sequenceDiagram
    participant ML as "main_loop()"
    participant AG as "agent (Agent)"
    participant DN as "discrim_net"
    participant UP as "update_params()"
    participant PPO as "ppo_step()"

    ML->>DN: "to(cpu)"
    ML->>AG: "collect_samples(min_batch_size)"
    AG-->>ML: "batch, log"
    ML->>DN: "to(device)"
    ML->>UP: "update_params(batch)"
    UP->>DN: "discriminator update (BCELoss)"
    UP->>PPO: "ppo_step() x optim_epochs x mini-batches"
    ML->>DN: "to(cpu)"
    ML->>AG: "collect_samples(eval_batch_size, mean_action=True)"
    AG-->>ML: "_, log_eval"
    ML->>DN: "to(device)"
    ML->>ML: "log and save"
```

Sources: [gail/gail_gym.py:151-177]()

---

### Command-line Arguments

| Argument | Default | Description |
|---|---|---|
| `--env-name` | `Hopper-v2` | Gym environment name |
| `--expert-traj-path` | *(required)* | Path to the expert trajectory pickle |
| `--render` | `False` | Render during sample collection |
| `--log-std` | `0.0` | Initial log std for continuous policy |
| `--gamma` | `0.99` | Discount factor for GAE |
| `--tau` | `0.95` | GAE parameter |
| `--l2-reg` | `1e-3` | L2 regularization weight for value net |
| `--learning-rate` | `3e-4` | Adam learning rate for all three networks |
| `--clip-epsilon` | `0.2` | PPO surrogate objective clip range |
| `--num-threads` | `4` | Number of agent worker threads |
| `--seed` | `1` | Random seed |
| `--min-batch-size` | `2048` | Steps per training collection pass |
| `--eval-batch-size` | `2048` | Steps per evaluation pass |
| `--max-iter-num` | `500` | Total number of training iterations |
| `--log-interval` | `1` | Iterations between log prints |
| `--save-model-interval` | `0` | Iterations between model saves (0 = off) |
| `--gpu-index` | `0` | CUDA device index |

Sources: [gail/gail_gym.py:20-54]()

---

### Model Saving

When `--save-model-interval > 0`, the tuple `(policy_net, value_net, discrim_net)` is pickled to `assets/learned_models/{env_name}_gail.p` [gail/gail_gym.py:171-174](). All three networks are moved to CPU before serialization and restored to `device` afterwards.

---

## Running GAIL End-to-End

```bash
# Step 1: Save expert trajectories from a pre-trained PPO model
python gail/save_expert_traj.py --model-path assets/learned_models/Hopper-v2_ppo.p

# Step 2: Run GAIL imitation learning
python gail/gail_gym.py --env-name Hopper-v2 \
    --expert-traj-path assets/expert_traj/Hopper-v2_expert_traj.p
```

Sources: [README.md:32-35]()

---

## Relationship Between Components

```mermaid
flowchart TD
    subgraph "Phase 1: save_expert_traj.py"
        PM["assets/learned_models/*.p\n(policy_net, value_net, running_state)"]
        SET["save_expert_traj.py\nmean action rollout"]
        ET["assets/expert_traj/*_expert_traj.p\n(expert_traj ndarray, running_state)"]
        PM --> SET --> ET
    end

    subgraph "Phase 2: gail_gym.py"
        ET2["assets/expert_traj/*_expert_traj.p"]
        GG["gail_gym.py"]
        AG2["Agent\ncollect_samples()"]
        ER["expert_reward()\n= -log(D(s,a))"]
        DN2["discrim_net\n(Discriminator)"]
        PPO2["ppo_step()\npolicy_net + value_net"]
        ET2 --> GG
        GG --> AG2
        AG2 -->|"custom_reward"| ER
        ER --> DN2
        DN2 -->|"BCELoss update"| DN2
        GG --> PPO2
    end

    ET --> ET2
```

Sources: [gail/save_expert_traj.py:33-77](), [gail/gail_gym.py:94-106]()

---

# Page: Saving Expert Trajectories

# Saving Expert Trajectories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/expert_traj/Hopper-v2_expert_traj.p](assets/expert_traj/Hopper-v2_expert_traj.p)
- [assets/learned_models/Hopper-v2_ppo.p](assets/learned_models/Hopper-v2_ppo.p)
- [gail/save_expert_traj.py](gail/save_expert_traj.py)
- [utils/replay_memory.py](utils/replay_memory.py)
- [utils/zfilter.py](utils/zfilter.py)

</details>



## Purpose and Scope

This page documents `gail/save_expert_traj.py`, the first step in the two-step GAIL pipeline. It explains how the script loads a pre-trained policy, runs it deterministically to collect state-action transitions, freezes the state normalizer, and serializes the result for use by the GAIL training loop.

For the second step — how these trajectories are consumed during training — see [GAIL Training](#3.2). For background on the overall GAIL pipeline, see [Generative Adversarial Imitation Learning (GAIL)](#3). For the `ZFilter` and `RunningStat` classes referenced throughout this page, see [ZFilter and Replay Memory](#6.2).

---

## Overview

GAIL requires a dataset of expert demonstrations before any imitation training can begin. `gail/save_expert_traj.py` produces this dataset by rolling out a pre-trained policy and recording every `(state, action)` pair. The frozen `ZFilter` normalizer is saved alongside the trajectory data so that the GAIL training script can apply the exact same normalization to agent observations.

**Data flow summary:**

```mermaid
flowchart LR
    pretrained["pretrained model\n(assets/*.p)"]
    script["save_expert_traj.py"]
    env["gym.Env"]
    output["assets/expert_traj/\n{env_name}_expert_traj.p"]

    pretrained -->|"pickle.load"| script
    env -->|"state, reward, done"| script
    script -->|"pickle.dump\n(expert_traj, running_state)"| output
```

Sources: [gail/save_expert_traj.py:1-77]()

---

## Command-Line Arguments

| Argument | Type | Default | Description |
|---|---|---|---|
| `--env-name` | `str` | `"Hopper-v2"` | Gym environment ID to run |
| `--model-path` | `str` | *(required)* | Path to the pre-trained model pickle file |
| `--render` | `flag` | `False` | Render the environment during collection |
| `--seed` | `int` | `1` | Random seed for env and torch |
| `--max-expert-state-num` | `int` | `50000` | Stop collection after this many timesteps |

Sources: [gail/save_expert_traj.py:12-23]()

---

## Loading the Pre-Trained Model

The script expects the model file to be a pickle containing a 3-tuple:

```
(policy_net, value_net, running_state)
```

This matches the format produced by the standard TRPO/PPO training scripts when they checkpoint. The value network is discarded here (bound to `_`):

[gail/save_expert_traj.py:33-34]()

```
policy_net, _, running_state = pickle.load(open(args.model_path, "rb"))
running_state.fix = True
```

Setting `running_state.fix = True` is critical. It prevents the `ZFilter` from updating its running mean and variance during trajectory collection, ensuring states are normalized with the same statistics that the policy was trained with. The frozen normalizer is also saved to the output file so the GAIL training script can reuse it.

Sources: [gail/save_expert_traj.py:33-34](), [utils/zfilter.py:57-68]()

---

## Trajectory Collection Loop

The collection loop iterates over episodes until the total step count reaches `max_expert_state_num`.

**Control flow diagram:**

```mermaid
flowchart TD
    start["main_loop()"]
    reset["env.reset()\nrunning_state(state)"]
    fwd["policy_net(state_var)\nextract mean action [0][0]"]
    step["env.step(action)"]
    record["expert_traj.append\nnp.hstack([state, action])"]
    check_done{"done or\nnum_steps >= max"}
    check_total{"num_steps >= max"}
    end_ep["next episode"]
    finish["break outer loop"]

    start --> reset
    reset --> fwd
    fwd --> step
    step --> record
    record --> check_done
    check_done -->|"yes"| check_total
    check_done -->|"no"| fwd
    check_total -->|"yes"| finish
    check_total -->|"no"| end_ep
    end_ep --> reset
```

Sources: [gail/save_expert_traj.py:38-73]()

### Deterministic Action Selection

The script explicitly uses the **mean action** rather than sampling stochastically:

[gail/save_expert_traj.py:49-51]()

```python
state_var = tensor(state).unsqueeze(0).to(dtype)
# choose mean action
action = policy_net(state_var)[0][0].detach().numpy()
# choose stochastic action (commented out)
# action = policy_net.select_action(state_var)[0].cpu().numpy()
```

`policy_net(state_var)` returns a tuple; index `[0]` is the mean of the Gaussian distribution, and `[0]` again removes the batch dimension. Using the mean eliminates noise, producing smoother, higher-quality demonstrations. `detach()` prevents gradient tracking since no backprop is needed here.

### Action Type Handling

[gail/save_expert_traj.py:54]()

```python
action = int(action) if is_disc_action else action.astype(np.float64)
```

`is_disc_action` is `True` when `env.action_space.shape == ()` (scalar action space, i.e., discrete). For continuous environments the action is kept as `float64` to match the environment expectation.

### State Normalization

Both the current state and next state are passed through `running_state` before use:

[gail/save_expert_traj.py:45-46](), [gail/save_expert_traj.py:56]()

Because `running_state.fix = True`, the `ZFilter.__call__` method skips the `rs.push(x)` update and only applies the frozen normalization transform (`demean`, `destd`, clip).

Sources: [gail/save_expert_traj.py:38-72](), [utils/zfilter.py:59-68]()

---

## Output Format

After the loop terminates, the list of per-step arrays is stacked into a 2D numpy array:

[gail/save_expert_traj.py:76-77]()

```python
expert_traj = np.stack(expert_traj)
pickle.dump(
    (expert_traj, running_state),
    open(os.path.join(assets_dir(), 'expert_traj/{}_expert_traj.p'.format(args.env_name)), 'wb')
)
```

| Field | Shape | dtype | Description |
|---|---|---|---|
| `expert_traj` | `(N, state_dim + action_dim)` | `float64` | Concatenated state-action pairs per timestep |
| `running_state` | — | `ZFilter` | Frozen normalizer with statistics from training |

Each row `expert_traj[i]` is `np.hstack([state, action])` for one timestep. The state occupies columns `0:state_dim` and the action occupies columns `state_dim:`.

The file is saved to `assets/expert_traj/{env_name}_expert_traj.p`. For example, for `Hopper-v2` the output is `assets/expert_traj/Hopper-v2_expert_traj.p`.

Sources: [gail/save_expert_traj.py:60](), [gail/save_expert_traj.py:76-77]()

---

## Code Entity Map

```mermaid
flowchart LR
    subgraph "gail/save_expert_traj.py"
        args["args\n(argparse.Namespace)"]
        running_state_var["running_state\n(ZFilter, fix=True)"]
        policy_net_var["policy_net\n(Policy)"]
        expert_traj_var["expert_traj\nlist -> np.ndarray"]
        main_loop["main_loop()"]
    end

    subgraph "utils/zfilter.py"
        ZFilter["ZFilter.__call__\n(normalizes, no update when fix=True)"]
        RunningStat["RunningStat\n(frozen mean/std)"]
    end

    subgraph "assets/expert_traj/"
        output_file["{env_name}_expert_traj.p"]
    end

    args -->|"max_expert_state_num\nenv_name\nmodel_path"| main_loop
    main_loop -->|"normalizes states"| ZFilter
    ZFilter --> RunningStat
    main_loop -->|"forward pass"| policy_net_var
    main_loop -->|"appends np.hstack"| expert_traj_var
    expert_traj_var -->|"pickle.dump\n(expert_traj, running_state)"| output_file
    running_state_var --> ZFilter
```

Sources: [gail/save_expert_traj.py:1-77](), [utils/zfilter.py:45-68]()

---

## Relationship to ZFilter

The `ZFilter` object serves a dual role:

1. **During pre-training**: Its running statistics are updated continuously as the agent interacts with the environment.
2. **During expert collection**: `fix = True` freezes the statistics so the normalizer applies the same transform that the policy experienced at training time. This is necessary for the policy to observe the same distribution of normalized states it was trained on.

```mermaid
sequenceDiagram
    participant S as "save_expert_traj.py"
    participant ZF as "ZFilter (running_state)"
    participant P as "policy_net"
    participant E as "gym.Env"

    S->>ZF: "fix = True"
    loop "per step"
        E-->>S: "raw state"
        S->>ZF: "__call__(state, update=True)"
        Note over ZF: "update skipped (fix=True)\napplies frozen mean/std/clip"
        ZF-->>S: "normalized state"
        S->>P: "forward(state_var)"
        P-->>S: "mean action [0][0]"
        S->>E: "env.step(action)"
        S->>S: "expert_traj.append(hstack([state, action]))"
    end
    S->>S: "pickle.dump((expert_traj, running_state))"
```

Sources: [gail/save_expert_traj.py:33-77](), [utils/zfilter.py:57-68]()

---

# Page: GAIL Training

# GAIL Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/agent.py](core/agent.py)
- [core/common.py](core/common.py)
- [core/ppo.py](core/ppo.py)
- [gail/gail_gym.py](gail/gail_gym.py)
- [models/mlp_discriminator.py](models/mlp_discriminator.py)
- [utils/__init__.py](utils/__init__.py)
- [utils/math.py](utils/math.py)
- [utils/tools.py](utils/tools.py)

</details>



This page documents `gail/gail_gym.py`, the main training script for Generative Adversarial Imitation Learning (GAIL). It covers how expert trajectories are loaded, how the discriminator reward replaces the environment reward, and how discriminator training is interleaved with PPO policy updates.

- For how expert trajectories are collected and saved in the first place, see [Saving Expert Trajectories](#3.1).
- For the PPO step used internally here, see [PPO Step](#4.3).
- For the `Discriminator` network architecture, see [Discriminator Network](#5.3).
- For `Agent` and sample collection, see [Agent and Sample Collection](#4.1).

---

## Overview

GAIL replaces the environment reward signal with a learned discriminator signal. The discriminator is trained to distinguish between state-action pairs from the expert and from the agent. The agent is then trained with PPO using the discriminator's output as a reward signal — encouraging it to produce state-action pairs that look like the expert's.

**Training Pipeline Diagram**

```mermaid
flowchart TD
    A["Load expert_traj\n(pickle file)"] --> B["Freeze running_state\n(fix=True)"]
    B --> C["Initialize:\npolicy_net, value_net, discrim_net"]
    C --> D["main_loop()"]
    D --> E["agent.collect_samples()\nwith expert_reward as custom_reward"]
    E --> F["update_params(batch, i_iter)"]
    F --> G["Discriminator Update\n(BCELoss)"]
    F --> H["PPO mini-batch Update\n(ppo_step x optim_epochs)"]
    G --> I["agent.collect_samples(mean_action=True)\nEvaluation"]
    H --> I
    I --> D
```

Sources: [gail/gail_gym.py:151-177]()

---

## Initialization

### Networks and Optimizers

Three networks are constructed and moved to the target device together via `to_device`:

| Object | Class | File | Input Dimension |
|---|---|---|---|
| `policy_net` | `Policy` or `DiscretePolicy` | `models/mlp_policy.py`, `models/mlp_policy_disc.py` | `state_dim` |
| `value_net` | `Value` | `models/mlp_critic.py` | `state_dim` |
| `discrim_net` | `Discriminator` | `models/mlp_discriminator.py` | `state_dim + action_dim` |

The discriminator takes the concatenated state-action vector as input. For continuous actions `action_dim = env.action_space.shape[0]`; for discrete actions `action_dim = 1`.

Each network has its own Adam optimizer at the same learning rate (`--learning-rate`):

- `optimizer_policy` — updates `policy_net`
- `optimizer_value` — updates `value_net`
- `optimizer_discrim` — updates `discrim_net`

The loss function for the discriminator is `nn.BCELoss()` stored in `discrim_criterion`.

Sources: [gail/gail_gym.py:75-87]()

### Loading Expert Trajectories

```
expert_traj, running_state = pickle.load(open(args.expert_traj_path, "rb"))
running_state.fix = True
```

The pickle file at `--expert-traj-path` is expected to contain a tuple of `(expert_traj, running_state)` — the format produced by `gail/save_expert_traj.py`. Setting `running_state.fix = True` freezes the `ZFilter` statistics so they are not updated during GAIL training; the normalizer is used in read-only mode.

`expert_traj` is a NumPy array of shape `(N, state_dim + action_dim)` where each row is a concatenated state-action pair from the expert.

Sources: [gail/gail_gym.py:93-95]()

---

## The Discriminator Reward

```python
def expert_reward(state, action):
    state_action = tensor(np.hstack([state, action]), dtype=dtype)
    with torch.no_grad():
        return -math.log(discrim_net(state_action)[0].item())
```

`expert_reward` is passed to `Agent` as the `custom_reward` callable. On each environment step during sample collection, the agent calls this function instead of using the raw environment reward.

The formula `−log(D(s,a))` derives from the GAIL objective: D outputs a probability that the state-action pair came from the **agent** (not the expert). A well-imitating agent produces pairs that look expert-like, pushing `D(s,a)` toward 0, which makes `-log(D(s,a))` large (positive reward). A poor agent produces pairs that D easily classifies as agent-like (D near 1), giving near-zero reward.

> **Note:** `discrim_net` is moved to CPU before `agent.collect_samples()` is called (because the Agent's workers run on CPU), then moved back to the target device afterward. See [gail/gail_gym.py:154-156]().

Sources: [gail/gail_gym.py:98-106]()

---

## `update_params` — The Core Update Step

Called once per iteration with the collected batch. It performs two sequential updates.

**update_params internals**

```mermaid
flowchart LR
    subgraph "Inputs"
        B["batch\n(states, actions, rewards, masks)"]
    end
    subgraph "1_Preparation"
        C["Stack tensors\nfrom batch"]
        D["value_net(states)\nno_grad → values"]
        E["policy_net.get_log_prob()\nno_grad → fixed_log_probs"]
        F["estimate_advantages()\n→ advantages, returns"]
    end
    subgraph "2_Discriminator_Update"
        G["discrim_net(agent_state_actions)\n→ g_o"]
        H["discrim_net(expert_state_actions)\n→ e_o"]
        I["BCELoss(g_o, ones)\n+ BCELoss(e_o, zeros)\n→ discrim_loss"]
        J["optimizer_discrim.step()"]
    end
    subgraph "3_PPO_Update"
        K["optim_epochs=10 outer loops"]
        L["shuffle + mini-batch\noptim_batch_size=64"]
        M["ppo_step()\nfor each mini-batch"]
    end
    B --> C --> D --> E --> F
    F --> G --> I --> J
    F --> H --> I
    J --> K --> L --> M
```

Sources: [gail/gail_gym.py:109-148]()

### Step 1 — Discriminator Update

[gail/gail_gym.py:121-130]()

The discriminator is trained once per iteration with `BCELoss`:

- **Agent samples:** `g_o = discrim_net(concat(states, actions))`, target is `ones` (agent class = 1)
- **Expert samples:** `e_o = discrim_net(expert_traj)`, target is `zeros` (expert class = 0)

```
discrim_loss = BCELoss(g_o, ones) + BCELoss(e_o, zeros)
```

This trains the discriminator to output 1 for agent-generated state-action pairs and 0 for expert pairs. The sign convention is consistent with `expert_reward`, where a low discriminator output (agent looks like expert) yields a high reward.

### Step 2 — PPO Policy Update

[gail/gail_gym.py:132-148]()

| Hyperparameter | Value | Source |
|---|---|---|
| `optim_epochs` | `10` | hard-coded |
| `optim_batch_size` | `64` | hard-coded |
| `clip_epsilon` | `--clip-epsilon` | arg (default 0.2) |
| `l2_reg` | `--l2-reg` | arg (default 1e-3) |

For each of 10 epochs:
1. The full batch indices are shuffled randomly.
2. Mini-batches of size 64 are extracted.
3. `ppo_step()` is called on each mini-batch with `optim_value_iternum=1`.

The rewards fed into `estimate_advantages` are the discriminator rewards (collected via `expert_reward`), not raw environment rewards.

---

## `main_loop` — Iteration Structure

```mermaid
sequenceDiagram
    participant ML as "main_loop()"
    participant DNet as "discrim_net"
    participant Ag as "agent (Agent)"
    participant UP as "update_params()"

    loop "i_iter in range(max_iter_num)"
        ML->>DNet: ".to(cpu)"
        ML->>Ag: "collect_samples(min_batch_size)"
        Note over Ag: "uses expert_reward as custom_reward"
        ML->>DNet: ".to(device)"
        ML->>UP: "update_params(batch, i_iter)"
        Note over UP: "discriminator + PPO update"
        ML->>DNet: ".to(cpu)"
        ML->>Ag: "collect_samples(eval_batch_size, mean_action=True)"
        Note over Ag: "deterministic policy for evaluation"
        ML->>DNet: ".to(device)"
        ML->>ML: "log + optional model save"
    end
```

Sources: [gail/gail_gym.py:151-177]()

Each iteration:
1. `discrim_net` is moved to CPU so the worker processes spawned by `Agent.collect_samples()` can access it (all worker computation runs on CPU).
2. Training trajectories are collected using the stochastic policy with `expert_reward` as the reward signal.
3. `discrim_net` is moved back to device for the update step.
4. `update_params` runs the discriminator and PPO updates.
5. The cycle repeats for evaluation with `mean_action=True` (deterministic policy, no exploration noise).

---

## Model Saving

When `--save-model-interval > 0` and `(i_iter + 1) % save_model_interval == 0`:

All three networks (`policy_net`, `value_net`, `discrim_net`) are moved to CPU, pickled together as a tuple, and saved to:

```
assets/learned_models/{env_name}_gail.p
```

Then all three are moved back to the target device.

Sources: [gail/gail_gym.py:171-174]()

---

## Logging

Each logged iteration prints:

| Field | Meaning |
|---|---|
| `T_sample` | Wall time for `collect_samples()` |
| `T_update` | Wall time for `update_params()` |
| `train_discrim_R_avg` | Average discriminator reward during training collection (`log['avg_c_reward']`) |
| `train_R_avg` | Average raw environment reward during training (`log['avg_reward']`) |
| `eval_discrim_R_avg` | Average discriminator reward during deterministic evaluation |
| `eval_R_avg` | Average raw environment reward during deterministic evaluation |

`avg_c_reward` is computed by `collect_samples` in `core/agent.py` as `total_c_reward / num_steps` when a `custom_reward` function is provided.

Sources: [gail/gail_gym.py:167-169](), [core/agent.py:78-81]()

---

## Command-Line Arguments

| Argument | Default | Description |
|---|---|---|
| `--env-name` | `Hopper-v2` | Gym environment ID |
| `--expert-traj-path` | *(required)* | Path to the pickled expert trajectory file |
| `--render` | `False` | Render environment during training collection |
| `--log-std` | `0.0` | Initial log std for continuous policy |
| `--gamma` | `0.99` | Discount factor for advantage estimation |
| `--tau` | `0.95` | GAE λ parameter |
| `--l2-reg` | `1e-3` | L2 regularization weight for value network |
| `--learning-rate` | `3e-4` | Adam learning rate for all three optimizers |
| `--clip-epsilon` | `0.2` | PPO clipping epsilon |
| `--num-threads` | `4` | Number of parallel sample collection workers |
| `--seed` | `1` | Random seed |
| `--min-batch-size` | `2048` | Minimum steps per training iteration |
| `--eval-batch-size` | `2048` | Minimum steps per evaluation pass |
| `--max-iter-num` | `500` | Total number of training iterations |
| `--log-interval` | `1` | Print log every N iterations |
| `--save-model-interval` | `0` | Save model every N iterations (0 = disabled) |
| `--gpu-index` | `0` | CUDA device index |

Sources: [gail/gail_gym.py:20-54]()

---

# Page: Core Components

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

# Page: Agent and Sample Collection

# Agent and Sample Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/agent.py](core/agent.py)
- [utils/replay_memory.py](utils/replay_memory.py)
- [utils/torch.py](utils/torch.py)
- [utils/zfilter.py](utils/zfilter.py)

</details>



This page documents `core/agent.py`: the `Agent` class and the standalone `collect_samples()` function, which together implement the multiprocessed environment rollout loop used by all training scripts (TRPO, PPO, A2C, GAIL). For details on how `ZFilter`/`running_state` works, see [ZFilter and Replay Memory](#6.2). For how the collected batch is consumed by algorithm update functions, see [Core Components](#4).

---

## Overview

Every training loop in this repository follows the same pattern: collect a batch of environment transitions, estimate advantages, then update the policy. The `Agent` class encapsulates the collection step. It spawns `num_threads - 1` worker processes, has the main process collect its own share, then merges all results into a single `batch` and `log`.

**Key responsibilities:**

| Responsibility | Where handled |
|---|---|
| Spawning worker processes | `Agent.collect_samples()` |
| Running episodes and storing transitions | `collect_samples()` (module-level function) |
| Replacing env reward with custom reward | `collect_samples()` via `custom_reward` callback |
| Aggregating per-worker stats | `merge_log()` |
| Moving policy to/from CPU for safe pickling | `Agent.collect_samples()` via `to_device()` |

Sources: [core/agent.py:1-153]()

---

## Module-Level: `collect_samples()`

`collect_samples` is a plain function (not a method) so it can be the `target` of a `multiprocessing.Process`.

**Signature:**

```
collect_samples(pid, queue, env, policy, custom_reward,
                mean_action, render, running_state, min_batch_size)
```

### Execution flow

**Figure 1 – collect_samples() control flow**

```mermaid
flowchart TD
    A["collect_samples() called"] --> B{"pid > 0?"}
    B -->|"yes (worker)"| C["Seed torch and env\nwith pid-derived seeds"]
    B -->|"no (main)"| D["Skip seeding"]
    C --> E["Initialize Memory, log counters"]
    D --> E
    E --> F{"num_steps < min_batch_size?"}
    F -->|"yes"| G["env.reset()"]
    G --> H{"running_state set?"}
    H -->|"yes"| I["state = running_state(state)"]
    H -->|"no"| J["use raw state"]
    I --> K["Episode loop (max 10000 steps)"]
    J --> K
    K --> L{"mean_action?"}
    L -->|"yes"| M["action = policy(state_var)[0][0]"]
    L -->|"no"| N["action = policy.select_action(state_var)[0]"]
    M --> O["env.step(action)"]
    N --> O
    O --> P{"custom_reward set?"}
    P -->|"yes"| Q["reward = custom_reward(state, action)"]
    P -->|"no"| R["use env reward"]
    Q --> S["memory.push(state, action, mask, next_state, reward)"]
    R --> S
    S --> T{"done?"}
    T -->|"yes"| U["break episode loop"]
    T -->|"no"| K
    U --> F
    F -->|"no"| V["Build log dict"]
    V --> W{"queue is None?"}
    W -->|"yes (main process)"| X["return memory, log"]
    W -->|"no (worker)"| Y["queue.put([pid, memory, log])"]
```

Sources: [core/agent.py:10-87]()

### Per-episode state update

The `running_state` (a `ZFilter` instance) is applied to both the initial state and every `next_state` as the episode progresses. When `running_state` is not `None`, it updates its running mean/variance statistics on each call (unless `fix=True`).

[core/agent.py:31-46]()

### Action selection modes

| `mean_action` value | Code path | Effect |
|---|---|---|
| `False` (default) | `policy.select_action(state_var)[0].numpy()` | Stochastic: samples from the policy distribution |
| `True` | `policy(state_var)[0][0].numpy()` | Deterministic: uses the distribution mean |

`mean_action=True` is used for evaluation runs and expert trajectory collection (see [Saving Expert Trajectories](#3.1)).

[core/agent.py:37-41]()

### Custom reward override

When a `custom_reward` callable is provided (used by GAIL), the environment reward is completely replaced:

```
reward = custom_reward(state, action)
```

The original environment reward (`reward_episode`) is still accumulated separately for logging, but the reward stored in `Memory` is the custom one.

[core/agent.py:48-52](), [core/agent.py:56]()

### What goes into `Memory`

Each transition is stored as a `Transition` namedtuple with five fields:

| Field | Source |
|---|---|
| `state` | Normalized `state` (after `running_state`) |
| `action` | Output of policy (int for discrete, float64 array for continuous) |
| `mask` | `0` if `done`, else `1` — used for bootstrapping in advantage estimation |
| `next_state` | Normalized `next_state` |
| `reward` | Custom reward if set, else environment reward |

[core/agent.py:42-56](), [utils/replay_memory.py:7-8]()

### Log fields produced per worker

| Key | Meaning |
|---|---|
| `num_steps` | Total environment steps collected |
| `num_episodes` | Total episodes completed |
| `total_reward` | Sum of undiscounted episode returns |
| `avg_reward` | `total_reward / num_episodes` |
| `max_reward` / `min_reward` | Episode return extremes |
| `total_c_reward` | (GAIL only) Sum of custom rewards |
| `avg_c_reward` | (GAIL only) `total_c_reward / num_steps` |
| `max_c_reward` / `min_c_reward` | (GAIL only) Custom reward extremes |

[core/agent.py:72-83]()

---

## `merge_log()`

`merge_log(log_list)` takes a list of per-worker log dicts and aggregates them into a single log.

**Aggregation rules:**

| Field | Aggregation |
|---|---|
| `total_reward` | Sum |
| `num_episodes` | Sum |
| `num_steps` | Sum |
| `avg_reward` | `total_reward / num_episodes` (recomputed) |
| `max_reward` | Max across workers |
| `min_reward` | Min across workers |
| `total_c_reward` | Sum |
| `avg_c_reward` | `total_c_reward / num_steps` (recomputed) |
| `max_c_reward` | Max across workers |
| `min_c_reward` | Min across workers |

[core/agent.py:90-104]()

---

## The `Agent` Class

### Constructor

```
Agent(env, policy, device, custom_reward=None, running_state=None, num_threads=1)
```

| Parameter | Type | Purpose |
|---|---|---|
| `env` | gym.Env | Environment instance shared with main-process worker |
| `policy` | nn.Module | Policy network |
| `device` | torch.device | Device to restore policy to after collection |
| `custom_reward` | callable or None | Reward override (e.g., GAIL discriminator) |
| `running_state` | ZFilter or None | State normalizer |
| `num_threads` | int | Total number of parallel collectors (1 = no workers) |

[core/agent.py:107-115]()

### `collect_samples()` Method

**Signature:**

```
Agent.collect_samples(min_batch_size, mean_action=False, render=False)
```

**Returns:** `(batch, log)` where `batch` is a `Transition` namedtuple of zipped lists, and `log` is the merged statistics dict.

**Figure 2 – Multiprocessing topology of Agent.collect_samples()**

```mermaid
flowchart LR
    subgraph "Main Process"
        AP["Agent.collect_samples()"]
        MP["collect_samples(pid=0, queue=None, ...)"]
        Q["multiprocessing.Queue"]
        MEM["Memory (main)"]
        MERGE["memory.append(worker_memory)\nmemory.sample()\nmerge_log(log_list)"]
    end

    subgraph "Worker 1 (pid=1)"
        W1["collect_samples(pid=1, queue, ...)"]
        MEM1["Memory (worker 1)"]
    end

    subgraph "Worker N-1 (pid=N-1)"
        WN["collect_samples(pid=N-1, queue, ...)"]
        MEMN["Memory (worker N-1)"]
    end

    AP -->|"to_device(cpu, policy)"| AP
    AP --> MP
    AP -->|"Process(target=collect_samples)"| W1
    AP -->|"Process(target=collect_samples)"| WN
    MP --> MEM
    W1 --> MEM1
    WN --> MEMN
    MEM1 -->|"queue.put([pid, memory, log])"| Q
    MEMN -->|"queue.put([pid, memory, log])"| Q
    Q -->|"queue.get() x (num_threads-1)"| MERGE
    MEM --> MERGE
    MERGE -->|"to_device(device, policy)"| AP
```

Sources: [core/agent.py:117-152]()

### Step-by-step execution

1. **CPU transfer** — `to_device(torch.device('cpu'), self.policy)` moves the policy to CPU before forking. This is required because PyTorch tensors on CUDA cannot be shared safely across `fork`-based processes.

2. **Batch size division** — `thread_batch_size = int(math.floor(min_batch_size / self.num_threads))`. Each worker (including the main process) is assigned this many steps. The total collected may slightly exceed `min_batch_size` because each worker runs until it reaches or exceeds `thread_batch_size` (the inner loop collects complete episodes).

3. **Worker launch** — `num_threads - 1` `multiprocessing.Process` instances are created and started, each targeting the module-level `collect_samples` function with `pid = i+1`.

4. **Main-process collection** — The main process calls `collect_samples(0, None, ...)`. Passing `None` as the queue causes the function to `return memory, log` directly rather than enqueue.

5. **Barrier (queue drain)** — `queue.get()` is called once per spawned worker. Results are stored by `pid` index so ordering is deterministic regardless of completion order.

6. **Memory merge** — All worker `Memory` objects are appended into the main-process `Memory` via `memory.append(worker_memory)`. Then `memory.sample()` (with no `batch_size`) returns all transitions as a single `Transition` namedtuple of tuples.

7. **Log merge** — If `num_threads > 1`, `merge_log([log] + worker_logs)` produces the aggregated statistics.

8. **Device restore** — `to_device(self.device, self.policy)` moves the policy back to the original device for the update step.

9. **Extra log fields** — After merge, `sample_time`, `action_mean`, `action_min`, and `action_max` are appended to `log`.

[core/agent.py:117-152]()

### Post-collection log fields added by `Agent`

| Key | Value |
|---|---|
| `sample_time` | Wall-clock seconds for the entire collection call |
| `action_mean` | Per-dimension mean of all actions in batch |
| `action_min` | Per-dimension minimum of all actions in batch |
| `action_max` | Per-dimension maximum of all actions in batch |

[core/agent.py:147-151]()

---

## Data Flow: End-to-End

**Figure 3 – Data flow from environment to training batch**

```mermaid
flowchart TD
    ENV["env.step(action)"] -->|"next_state, reward, done"| RS
    RS["running_state(state)\n(ZFilter)"] -->|"normalized state"| PUSH
    CR{"custom_reward\nset?"} -->|"yes"| CRF["custom_reward(state, action)"]
    CR -->|"no"| PUSH
    CRF --> PUSH
    ENV -->|"env reward (logging only if custom_reward set)"| PUSH
    PUSH["memory.push(state, action, mask, next_state, reward)\n(Memory)"] --> TRANS
    TRANS["Transition namedtuple\n(state, action, mask, next_state, reward)"]
    TRANS -->|"memory.sample()"| BATCH["batch: Transition of tuples"]
    BATCH -->|"used by"| ADV["estimate_advantages()\n(core/common.py)"]
    ADV -->|"used by"| UPD["trpo_step / ppo_step / a2c_step"]
```

Sources: [core/agent.py:29-87](), [utils/replay_memory.py:1-30]()

---

## Seeding Behavior

Worker processes (pid > 0) derive their random seeds from their pid:

- **PyTorch:** `torch.manual_seed(torch.randint(0, 5000, (1,)) * pid)`
- **Gym env (`np_random`):** Seeded with `env.np_random.randint(5000) * pid` if the attribute exists, with a fallback for wrapped envs via `env.env.np_random`.

The main process (pid = 0) is not re-seeded, preserving whatever seed the caller set.

[core/agent.py:12-17]()

---

## `OMP_NUM_THREADS` Setting

At module import time, `core/agent.py` sets:

```python
os.environ["OMP_NUM_THREADS"] = "1"
```

This prevents OpenMP (used internally by PyTorch and numpy) from spawning additional threads per process, which would cause thread oversubscription when multiple worker processes are active.

[core/agent.py:7]()

---

## Related Components

| Component | Location | Relationship |
|---|---|---|
| `Memory` / `Transition` | `utils/replay_memory.py` | Stores transitions; `Agent` merges and samples from it |
| `ZFilter` | `utils/zfilter.py` | Passed as `running_state`; normalizes states in-place |
| `to_device` | `utils/torch.py` | Moves policy between CPU and target device |
| `estimate_advantages` | `core/common.py` | Consumes the `batch` returned by `Agent.collect_samples()` |
| GAIL discriminator | `gail/gail_gym.py` | Provides the `custom_reward` callable |

---

# Page: TRPO Step

# TRPO Step

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/trpo.py](core/trpo.py)
- [models/mlp_policy.py](models/mlp_policy.py)
- [utils/torch.py](utils/torch.py)

</details>



This page is the technical reference for `core/trpo.py`, which implements the Trust Region Policy Optimization (TRPO) parameter update. It covers the critic's L-BFGS-B update, the natural gradient computation via conjugate gradients, the two Fisher-vector product (Fvp) implementations, and the backtracking line search. For how `trpo_step` is invoked within the training loop, see [TRPO (2.1)](#2.1). For the flat parameter utility functions (`get_flat_params_from`, `set_flat_params_to`, `compute_flat_grad`) used throughout this module, see [PyTorch Parameter Utilities (6.1)](#6.1). For the policy network methods (`get_fim`, `get_kl`, `get_log_prob`) called by the Fvp implementations, see [Policy Networks (5.1)](#5.1).

---

## Public Interface

`core/trpo.py` exposes three callable functions:

| Function | Signature | Role |
|---|---|---|
| `trpo_step` | `(policy_net, value_net, states, actions, returns, advantages, max_kl, damping, l2_reg, use_fim=True)` | Top-level update for one iteration |
| `conjugate_gradients` | `(Avp_f, b, nsteps, rdotr_tol=1e-10)` | Iterative CG solver for `Ax = b` |
| `line_search` | `(model, f, x, fullstep, expected_improve_full, max_backtracks=10, accept_ratio=0.1)` | Backtracking line search over the policy step |

Only `trpo_step` is called by external code (the training script). The other two functions are internal helpers.

Sources: [core/trpo.py:1-124]()

---

## High-Level Control Flow

**`trpo_step` call graph**

```mermaid
flowchart TD
    caller["examples/trpo_gym.py\nupdate_params()"]
    ts["trpo_step(policy_net, value_net,\nstates, actions, returns,\nadvantages, max_kl, damping,\nl2_reg, use_fim)"]
    critic["Critic Update\nget_value_loss(flat_params)\nvia scipy.optimize.fmin_l_bfgs_b"]
    policy["Policy Update"]
    fvp["Fvp_fim(v)\nor Fvp_direct(v)"]
    cg["conjugate_gradients(Fvp, -loss_grad, 10)"]
    ls["line_search(policy_net, get_loss,\nprev_params, fullstep, expected_improve)"]

    caller --> ts
    ts --> critic
    ts --> policy
    policy --> fvp
    policy --> cg
    cg --> fvp
    policy --> ls
```

Sources: [core/trpo.py:41-124]()

---

## Critic Update (L-BFGS-B)

The value network is updated first, before any policy change.

The inner function `get_value_loss` [core/trpo.py:45-57]() serves as the objective for `scipy.optimize.fmin_l_bfgs_b`. Each call to `get_value_loss`:

1. Deserializes a flat NumPy parameter vector into `value_net` via `set_flat_params_to`.
2. Clears all existing gradients manually (L-BFGS-B calls this function repeatedly).
3. Computes the MSE loss: `(values_pred - returns).pow(2).mean()`.
4. Adds L2 weight decay: sums `param.pow(2) * l2_reg` over all parameters.
5. Calls `.backward()` and returns `(loss_scalar, flat_gradient_numpy)`.

`fmin_l_bfgs_b` is run for up to 25 iterations [core/trpo.py:59-61](). After optimization, the best found parameters are written back into `value_net` with `set_flat_params_to`.

> **Why L-BFGS-B for the critic?** TRPO uses a second-order method for the critic because it converges faster per sample than Adam for the value function. The policy update, however, requires the constrained natural gradient step (see below), which is incompatible with standard optimizers.

Sources: [core/trpo.py:43-62]()

---

## Policy Update

The policy update proceeds in four stages:

### 1. Compute Fixed Log-Probabilities

Before any gradient step, the current policy's log-probabilities are recorded under `torch.no_grad()` [core/trpo.py:65-66](). These become the denominator in the importance-sampling ratio.

### 2. Define the Surrogate Loss

`get_loss` [core/trpo.py:68-72]() computes the surrogate objective:

```
loss = mean( -advantages * exp(log_probs - fixed_log_probs) )
```

This is the negative of the importance-weighted advantage. The `volatile` argument controls whether gradients are tracked, allowing the same function to be called both for gradient computation and during line search evaluation.

### 3. Compute the Natural Gradient Direction

```mermaid
flowchart LR
    gl["get_loss()"]
    grad["loss_grad = flat gradient\nof loss w.r.t. policy params"]
    cg["conjugate_gradients(Fvp, -loss_grad, 10)\n→ stepdir"]
    shs["shs = 0.5 * stepdir·Fvp(stepdir)"]
    lm["lm = sqrt(max_kl / shs)"]
    fs["fullstep = stepdir * lm"]

    gl --> grad --> cg --> shs --> lm --> fs
```

- `loss_grad` is the flat gradient vector of the surrogate loss [core/trpo.py:111-112]().
- `conjugate_gradients` solves `F * stepdir ≈ -loss_grad` where `F` is the Fisher information matrix applied via one of the two Fvp implementations.
- `shs` (step Hessian scalar) normalizes the step to meet the KL constraint: `stepdir` is scaled by `lm = sqrt(max_kl / shs)` so that the quadratic KL approximation equals `max_kl` [core/trpo.py:115-117]().

### 4. Backtracking Line Search

```
expected_improve = -loss_grad · fullstep
success, new_params = line_search(policy_net, get_loss, prev_params, fullstep, expected_improve)
set_flat_params_to(policy_net, new_params)
```

The line search halves the step size up to `max_backtracks=10` times until `actual_improve / expected_improve > accept_ratio` (0.1 by default) [core/trpo.py:25-38](). If no acceptable step is found, parameters revert to `prev_params`.

Sources: [core/trpo.py:64-122]()

---

## Fisher-Vector Product (Fvp) Implementations

The conjugate gradient loop requires repeated multiplication of a vector `v` by the Fisher information matrix `F`. Two implementations are provided, selected by the `use_fim` argument to `trpo_step`.

### Comparison

| Property | `Fvp_fim` | `Fvp_direct` |
|---|---|---|
| **Source of F** | Analytic FIM from `policy_net.get_fim()` | Hessian of KL via `policy_net.get_kl()` |
| **Autodiff passes** | Two forward-mode passes over the mean Jacobian | Two backward passes through the KL |
| **Handles `log_std`** | Explicit correction for the std parameters | Implicit via KL Hessian |
| **Default** | Yes (`use_fim=True`) | No |
| **Damping** | `JTMJv / N + damping * v` | `flat_grad_grad_kl + damping * v` |

Both implementations add a damping term `v * damping` to regularize the Fisher matrix and keep the CG system well-conditioned.

### `Fvp_fim` (FIM-Based)

[core/trpo.py:75-92]()

This uses the identity `F·v = J^T M J v`, where `J` is the Jacobian of the policy's output mean with respect to its parameters and `M` is the diagonal inverse covariance.

Steps:
1. `policy_net.get_fim(states)` returns `(M, mu, info)` — the diagonal of the inverse covariance matrix, the mean action vector, and metadata including `std_id` and `std_index`.
2. A tangent vector trick computes `J·v` efficiently: introduce an auxiliary variable `t`, compute `Jt = ∂(mu·t)/∂θ` with `create_graph=True`, then differentiate `Jt·v` with respect to `t` to obtain `J·v`.
3. `M * (J·v)` scales by the inverse covariance.
4. `J^T · (M·Jv)` is the final FIM-vector product, averaged over the batch.
5. For continuous policies (`is_disc_action=False`), the `log_std` parameters are not covered by the mean Jacobian, so a correction `+2 * v[std_index:...]` is added at the `std_index` slice.
6. `filter_input_ids` excludes `std_id` from the Jacobian computation, since the mean is independent of `log_std`.

### `Fvp_direct` (Direct KL)

[core/trpo.py:95-106]()

This computes the Fisher-vector product as the Hessian of the KL divergence applied to `v`:

1. `policy_net.get_kl(states)` computes KL from the fixed distribution (detached current parameters) to the current distribution.
2. The first-order gradient `flat_grad_kl` is computed with `create_graph=True` to retain the computation graph.
3. The scalar `kl_v = flat_grad_kl · v` is differentiated again to obtain the Hessian-vector product `∂²KL/∂θ² · v`.

This method is mathematically cleaner but slower because it requires two full backward passes through the policy network.

---

## `conjugate_gradients`

[core/trpo.py:6-22]()

Standard iterative conjugate gradient algorithm. Solves `A·x = b` without forming `A` explicitly, using only matrix-vector products via `Avp_f`.

```
x₀ = 0
r₀ = b,  p₀ = b
for i in range(nsteps):
    α = (rᵢ·rᵢ) / (pᵢ · A·pᵢ)
    xᵢ₊₁ = xᵢ + α·pᵢ
    rᵢ₊₁ = rᵢ - α·A·pᵢ
    β = (rᵢ₊₁·rᵢ₊₁) / (rᵢ·rᵢ)
    pᵢ₊₁ = rᵢ₊₁ + β·pᵢ
    if rᵢ₊₁·rᵢ₊₁ < rdotr_tol: break
```

`trpo_step` calls this with `nsteps=10`. The tolerance `rdotr_tol=1e-10` exits early if the residual is sufficiently small.

Sources: [core/trpo.py:6-22]()

---

## `line_search`

[core/trpo.py:25-38]()

Backtracking line search over the policy parameters.

| Parameter | Default | Meaning |
|---|---|---|
| `max_backtracks` | `10` | Maximum number of step halvings |
| `accept_ratio` | `0.1` | Minimum ratio of actual to expected improvement |

The step fractions tried are `[1.0, 0.5, 0.25, ..., 0.5^9]`. At each fraction:

1. Candidate parameters `x_new = x + stepfrac * fullstep` are written to the model.
2. `f(True)` evaluates the surrogate loss without gradient tracking.
3. `actual_improve = fval - fval_new` (reduction in loss).
4. `expected_improve = expected_improve_full * stepfrac` (linear scaling of the full-step prediction).
5. If `ratio = actual_improve / expected_improve > 0.1`, return `(True, x_new)`.

If no step passes the ratio test, returns `(False, x)` — the original parameters.

Sources: [core/trpo.py:25-38]()

---

## Flat Parameter Utilities

TRPO requires operating on the entire parameter vector as a single flat tensor. The following functions from `utils/torch.py` are used throughout `core/trpo.py`:

| Function | Used For |
|---|---|
| `get_flat_params_from(model)` | Snapshot policy parameters before line search; initialize L-BFGS-B |
| `set_flat_params_to(model, flat_params)` | Apply candidate parameters during line search and after L-BFGS-B |
| `compute_flat_grad(output, inputs, ...)` | Compute Jacobian rows in `Fvp_fim`; supports `create_graph` for higher-order derivatives |
| `get_flat_grad_from(value_net.parameters())` | Extract gradient vector for L-BFGS-B |

The `filter_input_ids` argument to `compute_flat_grad` is used in `Fvp_fim` to zero out the gradient contribution of `action_log_std` (parameter index `std_id`), since the policy mean does not depend on it.

Sources: [utils/torch.py:17-74](), [core/trpo.py:75-92]()

---

## Policy Network Contract

`trpo_step` calls three methods on `policy_net`. Any policy network passed to `trpo_step` must implement:

| Method | Returns | Used In |
|---|---|---|
| `get_log_prob(states, actions)` | `Tensor[N]` — log π(a\|s) | `get_loss`, fixed log-prob baseline |
| `get_fim(states)` | `(M, mu, info)` — diagonal inv-cov, means, metadata | `Fvp_fim` |
| `get_kl(states)` | `Tensor[N]` — per-sample KL to detached self | `Fvp_direct` |

The attribute `policy_net.is_disc_action` (bool) governs whether `Fvp_fim` applies the `log_std` correction and whether `filter_input_ids` excludes the std parameter.

The continuous `Policy` class in `models/mlp_policy.py` implements all three methods. See [Policy Networks (5.1)](#5.1) for details.

Sources: [core/trpo.py:66-92](), [models/mlp_policy.py:44-69]()

---

# Page: PPO Step

# PPO Step

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/ppo.py](core/ppo.py)
- [models/mlp_policy.py](models/mlp_policy.py)
- [utils/__init__.py](utils/__init__.py)
- [utils/math.py](utils/math.py)
- [utils/tools.py](utils/tools.py)
- [utils/torch.py](utils/torch.py)

</details>



This page is a technical reference for `core/ppo.py`, which implements the Proximal Policy Optimization update logic used by the PPO and GAIL training pipelines. It covers the `ppo_step` function's exact computations, parameter contracts, and the order of operations for critic and actor updates.

For the higher-level PPO training loop that calls this function (mini-batch epoch loop, command-line arguments, optimizer construction), see [PPO](#2.2). For the analogous TRPO update that uses a natural gradient and line search instead of clipping, see [TRPO Step](#4.2). For the A2C update, see [A2C Step](#4.4).

---

## Function Signature

The entire module `core/ppo.py` exposes a single function:

[core/ppo.py:4-5]()

```
ppo_step(policy_net, value_net, optimizer_policy, optimizer_value,
         optim_value_iternum, states, actions, returns, advantages,
         fixed_log_probs, clip_epsilon, l2_reg)
```

All inputs are tensors or scalar hyperparameters. The function performs one PPO update step in-place on both networks and returns nothing.

### Parameter Reference

| Parameter | Type | Description |
|---|---|---|
| `policy_net` | `nn.Module` | Actor network; must expose `get_log_prob(states, actions)` |
| `value_net` | `nn.Module` | Critic network; called as `value_net(states)` |
| `optimizer_policy` | `torch.optim.Optimizer` | Adam optimizer bound to `policy_net.parameters()` |
| `optimizer_value` | `torch.optim.Optimizer` | Adam optimizer bound to `value_net.parameters()` |
| `optim_value_iternum` | `int` | Number of gradient steps taken on the critic per call |
| `states` | `Tensor` | Batch of states collected by the `Agent` |
| `actions` | `Tensor` | Batch of actions taken during collection |
| `returns` | `Tensor` | Discounted cumulative returns (targets for critic) |
| `advantages` | `Tensor` | GAE-estimated advantages (see [Advantage Estimation](#4.5)) |
| `fixed_log_probs` | `Tensor` | Log-probabilities under the **old** policy, computed before the update |
| `clip_epsilon` | `float` | Clipping radius around ratio 1.0 (typically 0.2) |
| `l2_reg` | `float` | L2 regularization coefficient for value network weights |

---

## Execution Flow

**PPO Step Execution Flow**

```mermaid
flowchart TD
    A["ppo_step called"] --> B["Critic update loop\n(optim_value_iternum iterations)"]
    B --> C["value_net(states)\n→ values_pred"]
    C --> D["MSE loss:\n(values_pred - returns).pow(2).mean()"]
    D --> E["L2 weight decay:\n+= param.pow(2).sum() * l2_reg\nfor each param in value_net"]
    E --> F["optimizer_value.zero_grad()\nvalue_loss.backward()\noptimizer_value.step()"]
    F -->|"repeat optim_value_iternum times"| B
    F --> G["Policy update (single pass)"]
    G --> H["policy_net.get_log_prob(states, actions)\n→ log_probs"]
    H --> I["ratio = exp(log_probs - fixed_log_probs)"]
    I --> J["surr1 = ratio * advantages"]
    I --> K["surr2 = clamp(ratio, 1-ε, 1+ε) * advantages"]
    J --> L["policy_surr = -min(surr1, surr2).mean()"]
    K --> L
    L --> M["optimizer_policy.zero_grad()\npolicy_surr.backward()"]
    M --> N["clip_grad_norm_(policy_net.parameters(), 40)"]
    N --> O["optimizer_policy.step()"]
```

Sources: [core/ppo.py:1-28]()

---

## Critic Update

[core/ppo.py:7-16]()

The critic is updated `optim_value_iternum` times per call to `ppo_step`. Running multiple gradient steps on the value network per policy step allows the critic to track the improved policy more closely.

**Loss computation:**

1. **MSE regression loss** — `value_loss = (values_pred - returns).pow(2).mean()`
   The critic is trained to predict the discounted return targets produced by `estimate_advantages` (see [Advantage Estimation](#4.5)).

2. **Manual L2 regularization** — applied directly by iterating over `value_net.parameters()` and adding `param.pow(2).sum() * l2_reg` to the scalar loss. This is not handled by the optimizer's `weight_decay` argument; it is computed inline before the backward pass.

The gradient update uses `optimizer_value`, which is an Adam optimizer constructed by the calling script.

---

## Policy Update

[core/ppo.py:18-27]()

The policy is updated exactly once per `ppo_step` call, regardless of `optim_value_iternum`.

### Clipped Surrogate Objective

The PPO clipped surrogate is computed as follows:

**Step 1 — Probability ratio:**

```
ratio = exp(log_probs - fixed_log_probs)
```

`log_probs` comes from the current policy (`policy_net.get_log_prob`). `fixed_log_probs` are the log-probabilities computed from the **old** policy before the update began, passed in by the caller. The exponential of the difference gives the importance weight `π_new(a|s) / π_old(a|s)`.

**Step 2 — Two surrogate terms:**

| Variable | Formula |
|---|---|
| `surr1` | `ratio * advantages` |
| `surr2` | `clamp(ratio, 1 - clip_epsilon, 1 + clip_epsilon) * advantages` |

**Step 3 — PPO objective:**

```
policy_surr = -min(surr1, surr2).mean()
```

Taking the minimum of the clipped and unclipped surrogate prevents the policy from taking updates that are too large in either direction. The negation converts the maximization objective into a minimization loss for gradient descent.

### Gradient Norm Clipping

After `policy_surr.backward()`, `torch.nn.utils.clip_grad_norm_` is applied with a hard maximum norm of **40** before `optimizer_policy.step()`. This prevents gradient explosions in the policy network without otherwise altering the direction of the gradient.

---

## Data Flow Diagram

**Data Flow into ppo_step**

```mermaid
flowchart LR
    Agent["Agent\ncollect_samples()"] -->|"states, actions"| ppo["ppo_step()"]
    estAdv["estimate_advantages()"] -->|"advantages, returns"| ppo
    OldPolicy["old policy\nget_log_prob()"] -->|"fixed_log_probs"| ppo
    ppo -->|"backward + step"| policy_net["policy_net\n(Policy)"]
    ppo -->|"backward + step"| value_net["value_net\n(Value)"]
    optimizer_policy["optimizer_policy\n(Adam)"] --> ppo
    optimizer_value["optimizer_value\n(Adam)"] --> ppo
```

Sources: [core/ppo.py:1-28](), [core/common.py](), [core/agent.py]()

---

## Relationship to Policy Network Interface

`ppo_step` calls `policy_net.get_log_prob(states, actions)` to obtain the current policy's log-probabilities. This method is defined on the continuous `Policy` class in [models/mlp_policy.py:53-55]() and on equivalent discrete policy classes. The method computes `normal_log_density` using the network's current mean and log-std outputs.

The `fixed_log_probs` passed to `ppo_step` are pre-computed by the calling script using the same `get_log_prob` method, called on the policy **before** the inner epoch loop begins, so they remain constant across all mini-batch updates within one data collection cycle.

For details on the `Policy` and `Value` network architectures, see [Policy Networks](#5.1) and [Value Network](#5.2).

---

## Hyperparameter Summary

| Hyperparameter | Where set | Role |
|---|---|---|
| `clip_epsilon` | Caller (e.g., `ppo_gym.py`) | Radius of the probability ratio clipping region |
| `l2_reg` | Caller | Manual L2 weight penalty coefficient for value network |
| `optim_value_iternum` | Caller | Number of critic gradient steps per `ppo_step` call |
| Gradient clip norm (`40`) | Hardcoded in `ppo_step` | Maximum L2 norm of policy gradient before optimizer step |

Sources: [core/ppo.py:4-27]()

---

# Page: A2C Step

# A2C Step

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/a2c.py](core/a2c.py)
- [core/ppo.py](core/ppo.py)
- [utils/__init__.py](utils/__init__.py)
- [utils/math.py](utils/math.py)
- [utils/tools.py](utils/tools.py)

</details>



This page is a technical reference for `core/a2c.py`, which implements the single-pass actor-critic update used by the A2C training pipeline. It covers the `a2c_step` function's parameter contract, the critic update, the policy loss formulation, and gradient clipping.

For the orchestration script that calls `a2c_step` in a training loop, see the A2C pipeline page [2.3](#2.3). For the analogous clipped-surrogate update used by PPO, see [4.3](#4.3). For how advantages passed into this function are computed, see [4.5](#4.5).

---

## Function Signature

[core/a2c.py:4-4]()

```
a2c_step(policy_net, value_net, optimizer_policy, optimizer_value,
         states, actions, returns, advantages, l2_reg)
```

| Parameter | Type | Description |
|---|---|---|
| `policy_net` | `nn.Module` | Actor network; must expose `get_log_prob(states, actions)` |
| `value_net` | `nn.Module` | Critic network; maps states to scalar value estimates |
| `optimizer_policy` | `torch.optim.Optimizer` | Adam optimizer for the policy network |
| `optimizer_value` | `torch.optim.Optimizer` | Adam optimizer for the value network |
| `states` | `Tensor` | Batch of observed states |
| `actions` | `Tensor` | Batch of actions taken |
| `returns` | `Tensor` | Discounted return targets for the critic |
| `advantages` | `Tensor` | GAE advantage estimates, normalized before being passed in |
| `l2_reg` | `float` | L2 regularization coefficient applied to value network parameters |

Unlike `ppo_step`, there is no `fixed_log_probs`, `clip_epsilon`, or `optim_value_iternum` parameter. The A2C update is a single pass with no importance-ratio clipping and no multi-iteration value loop.

Sources: [core/a2c.py:4-4](), [core/ppo.py:4-5]()

---

## Execution Flow

**Figure: a2c_step execution flow**

```mermaid
flowchart TD
    A["a2c_step called"] --> B["Critic forward pass\nvalue_net(states)"]
    B --> C["Compute value_loss\n(MSE + L2 penalty)"]
    C --> D["optimizer_value.zero_grad()"]
    D --> E["value_loss.backward()"]
    E --> F["optimizer_value.step()"]
    F --> G["Policy forward pass\npolicy_net.get_log_prob(states, actions)"]
    G --> H["Compute policy_loss\n-(log_probs * advantages).mean()"]
    H --> I["optimizer_policy.zero_grad()"]
    I --> J["policy_loss.backward()"]
    J --> K["clip_grad_norm_(policy_net, 40)"]
    K --> L["optimizer_policy.step()"]
```

Sources: [core/a2c.py:6-22]()

---

## Critic Update

[core/a2c.py:6-14]()

The value network is updated first. The base loss is mean squared error between the predicted values and the discounted returns:

```
value_loss = (value_net(states) - returns)² .mean()
```

L2 weight decay is then added by iterating over every parameter tensor and accumulating the sum of squared weights scaled by `l2_reg`:

```
for param in value_net.parameters():
    value_loss += param.pow(2).sum() * l2_reg
```

This manual L2 term is equivalent to weight decay on the Adam optimizer but is added directly to the loss rather than via the optimizer's `weight_decay` argument. There is **no loop** over multiple value update iterations—unlike PPO's `optim_value_iternum` pattern, the critic is updated exactly once per call.

Sources: [core/a2c.py:6-14]()

---

## Policy Update

[core/a2c.py:16-22]()

The policy gradient loss is the negative log-probability of the taken actions, weighted by the advantage estimates:

```
policy_loss = -(log_probs * advantages).mean()
```

This is the standard REINFORCE-style loss with a learned baseline. There is no importance sampling ratio and no clipping—it is a direct on-policy gradient step.

**Figure: policy_loss computation**

```mermaid
flowchart LR
    states["states"] --> getlogprob["policy_net.get_log_prob\n(states, actions)"]
    actions["actions"] --> getlogprob
    getlogprob --> logprobs["log_probs"]
    advantages["advantages\n(GAE, normalized)"] --> multiply["log_probs * advantages"]
    logprobs --> multiply
    multiply --> negate["negate + mean\npolicy_loss"]
```

After the backward pass, gradients are clipped by global norm before the optimizer step:

```
torch.nn.utils.clip_grad_norm_(policy_net.parameters(), 40)
```

The maximum gradient norm of `40` is the same constant used in `ppo_step`.

Sources: [core/a2c.py:16-22](), [core/ppo.py:26-26]()

---

## Update Order

The critic is updated **before** the actor in a single sequential pass. This ordering means the value network incorporates the latest batch's return targets before the policy gradient is computed. Both networks receive independent gradient flows—the `value_loss.backward()` and `policy_loss.backward()` calls are separate and do not interact.

```mermaid
sequenceDiagram
    participant Caller as "examples/a2c_gym.py"
    participant Fn as "a2c_step"
    participant VNet as "value_net"
    participant PNet as "policy_net"

    Caller->>Fn: "a2c_step(...)"
    Fn->>VNet: "forward(states)"
    VNet-->>Fn: "values_pred"
    Fn->>VNet: "value_loss.backward()"
    Fn->>VNet: "optimizer_value.step()"
    Fn->>PNet: "get_log_prob(states, actions)"
    PNet-->>Fn: "log_probs"
    Fn->>PNet: "policy_loss.backward()"
    Fn->>PNet: "clip_grad_norm_(..., 40)"
    Fn->>PNet: "optimizer_policy.step()"
    Fn-->>Caller: "return"
```

Sources: [core/a2c.py:6-22]()

---

## Comparison with PPO Step

| Aspect | `a2c_step` | `ppo_step` |
|---|---|---|
| Policy loss | `-(log_probs * advantages).mean()` | Clipped surrogate `min(ratio·Adv, clip(ratio)·Adv)` |
| Importance ratio | None | `exp(log_probs - fixed_log_probs)` |
| Clip parameter | None | `clip_epsilon` |
| Value update iterations | 1 (fixed) | `optim_value_iternum` (configurable) |
| Value L2 regularization | Manual loop | Manual loop (identical pattern) |
| Gradient clipping | `40` (norm) | `40` (norm) |
| Extra inputs | — | `fixed_log_probs`, `clip_epsilon`, `optim_value_iternum` |

Sources: [core/a2c.py:1-22](), [core/ppo.py:1-27]()

---

## Interface Requirements

`a2c_step` places one requirement on `policy_net` beyond a standard `nn.Module`:

- **`get_log_prob(states, actions) → Tensor`** — returns the log-probability of `actions` under the current policy distribution for each state in the batch.

This method is defined on the continuous `Policy` class and its discrete variants described in [5.1](#5.1). The `value_net` only needs a standard `forward(states)` pass returning scalar predictions, as described in [5.2](#5.2).

Sources: [core/a2c.py:17-17]()

---

# Page: Advantage Estimation

# Advantage Estimation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/common.py](core/common.py)
- [examples/trpo_gym.py](examples/trpo_gym.py)
- [utils/torch.py](utils/torch.py)

</details>



This page documents the `estimate_advantages` function in [core/common.py:1-24](), which implements Generalized Advantage Estimation (GAE) for all on-policy training scripts. It covers the algorithm, the reverse-pass implementation, the role of `gamma` and `tau`, advantage normalization, and the CPU↔device transfer pattern.

For context on how this function is consumed inside each training algorithm, see the algorithm pages: [TRPO](#2.1), [PPO](#2.2), and [A2C](#2.3). For details on the value network that provides the `values` input, see [Value Network](#5.2).

---

## What It Does

`estimate_advantages` takes a flat batch of transitions collected from one or more episodes and produces two outputs:

| Output | Shape | Meaning |
|---|---|---|
| `advantages` | `[T, 1]` | Normalized GAE advantage estimates $\hat{A}_t$ |
| `returns` | `[T, 1]` | Target values for training the critic: $V(s_t) + \hat{A}_t$ |

These are passed directly to the policy update functions (`trpo_step`, `ppo_step`, `a2c_step`) at each training iteration.

---

## Inputs

[core/common.py:5-6]()

| Parameter | Type | Description |
|---|---|---|
| `rewards` | `Tensor [T, 1]` | Per-step rewards from the environment |
| `masks` | `Tensor [T, 1]` | `1.0` at non-terminal steps, `0.0` at episode-terminal steps |
| `values` | `Tensor [T, 1]` | Critic estimates $V(s_t)$, computed with `torch.no_grad()` before calling |
| `gamma` | `float` | Discount factor (default `0.99`) |
| `tau` | `float` | GAE smoothing parameter $\lambda$ (default `0.95`) |
| `device` | `torch.device` | Target device to move results to before returning |

The `masks` tensor is the key mechanism for handling episode boundaries within a multi-episode batch. When a step is terminal, `masks[i] = 0`, which zeroes out the bootstrap value and the previous advantage, effectively resetting the GAE accumulation for the next episode.

---

## The GAE Algorithm

Generalized Advantage Estimation (Schulman et al., 2015) interpolates between Monte Carlo returns (`tau=1`) and one-step TD (`tau=0`). The estimator is:

$$\hat{A}_t = \sum_{l=0}^{\infty} (\gamma \tau)^l \delta_{t+l}^V$$

where the TD error is:

$$\delta_t^V = r_t + \gamma V(s_{t+1}) - V(s_t)$$

The recursive form used in the code is:

$$\delta_t = r_t + \gamma \cdot V(s_{t+1}) \cdot \text{mask}_t - V(s_t)$$
$$\hat{A}_t = \delta_t + \gamma \tau \cdot \hat{A}_{t+1} \cdot \text{mask}_t$$

This recursive form is evaluated in a **single reverse pass** through the batch, making it O(T) in time and O(T) in space.

---

## Reverse-Pass Implementation

**Diagram: Reverse-Pass TD Accumulation**

```mermaid
flowchart RL
    T["i = T-1 (last step)"]
    Tm1["i = T-2"]
    Tm2["i = T-3"]
    dots["..."]
    zero["i = 0 (first step)"]

    T -->|"prev_value, prev_advantage"| Tm1
    Tm1 -->|"prev_value, prev_advantage"| Tm2
    Tm2 --> dots
    dots --> zero
```

Sources: [core/common.py:11-18]()

The iteration state is carried by two scalar accumulators:

- `prev_value` — initialized to `0`, updated to `values[i, 0]` each step
- `prev_advantage` — initialized to `0`, updated to `advantages[i, 0]` each step

At each index `i` (going from `T-1` down to `0`):

```
deltas[i]     = rewards[i] + gamma * prev_value * masks[i] - values[i]
advantages[i] = deltas[i]  + gamma * tau * prev_advantage * masks[i]
```

[core/common.py:13-15]()

When `masks[i] = 0` (a terminal transition), both `prev_value` and `prev_advantage` are effectively zeroed by the multiplication, restarting the accumulation for the preceding episode.

---

## Returns Computation and Advantage Normalization

After the reverse pass, returns are computed as:

```
returns = values + advantages
```

[core/common.py:20]()

This is the standard target for critic training: the GAE return estimate serves as the regression target for $V(s_t)$.

Advantages are then normalized to zero mean and unit variance:

```
advantages = (advantages - advantages.mean()) / advantages.std()
```

[core/common.py:21]()

Normalization is done across the entire collected batch (all episodes combined). This stabilizes policy gradient updates by preventing large-magnitude advantages from dominating gradient steps.

---

## CPU Transfer Pattern

[core/common.py:6](), [core/common.py:23]()

All three input tensors are moved to CPU at the start of the function, regardless of where they originate:

```python
rewards, masks, values = to_device(torch.device('cpu'), rewards, masks, values)
```

The reverse loop runs entirely on CPU. After normalization, both outputs are moved to the caller-specified `device`:

```python
advantages, returns = to_device(device, advantages, returns)
```

This pattern avoids the overhead of running a scalar-step loop on GPU (which would serialize GPU operations) and keeps the loop logic simple.

**Diagram: Tensor Data Flow through `estimate_advantages`**

```mermaid
flowchart LR
    subgraph "Caller (e.g. trpo_gym.py)"
        V["value_net(states)\n→ values (device)"]
        R["batch.reward\n→ rewards (device)"]
        M["batch.mask\n→ masks (device)"]
    end

    subgraph "estimate_advantages (core/common.py)"
        CPU["to_device(cpu)\nrewards, masks, values"]
        LOOP["Reverse loop:\ndeltas, advantages"]
        NORM["Normalize advantages\nreturns = values + advantages"]
        DEVOUT["to_device(device)\nadvantages, returns"]
    end

    subgraph "Algorithm Step Functions"
        TRPO["trpo_step()"]
        PPO["ppo_step()"]
        A2C["a2c_step()"]
    end

    V --> CPU
    R --> CPU
    M --> CPU
    CPU --> LOOP
    LOOP --> NORM
    NORM --> DEVOUT
    DEVOUT --> TRPO
    DEVOUT --> PPO
    DEVOUT --> A2C
```

Sources: [core/common.py:1-24](), [examples/trpo_gym.py:93-100]()

---

## How Callers Invoke It

All three on-policy training scripts follow the same pattern before calling their respective step functions. From `trpo_gym.py`:

[examples/trpo_gym.py:93-100]()

```
values = value_net(states)                                 # critic forward pass, no grad
advantages, returns = estimate_advantages(
    rewards, masks, values, args.gamma, args.tau, device   # gamma=0.99, tau=0.95 by default
)
trpo_step(..., returns, advantages, ...)
```

The `values` tensor is always computed inside `torch.no_grad()` before being passed in, since `estimate_advantages` does not backpropagate through the value network.

---

## Parameter Sensitivity

| Parameter | Low value | High value |
|---|---|---|
| `gamma` | Short-horizon discounting, less credit to future rewards | Near-undiscounted returns, more variance |
| `tau` | Approaches one-step TD (low variance, high bias) | Approaches Monte Carlo returns (high variance, low bias) |

The two parameters interact: `gamma * tau` is the effective decay rate of the GAE sum. The default values `gamma=0.99, tau=0.95` are standard starting points for MuJoCo locomotion tasks.

Sources: [examples/trpo_gym.py:28-30](), [core/common.py:5-24]()

---

# Page: Neural Network Models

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

# Page: Policy Networks

# Policy Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/trpo.py](core/trpo.py)
- [models/mlp_policy.py](models/mlp_policy.py)
- [models/mlp_policy_disc.py](models/mlp_policy_disc.py)

</details>



This page documents the policy network classes defined in `models/mlp_policy.py` and `models/mlp_policy_disc.py`. These networks implement the actor in the actor-critic architecture and expose a shared interface consumed by the algorithm cores (`trpo_step`, `ppo_step`, `a2c_step`).

For the value network (critic), see [Value Network](#5.2). For how these networks are instantiated and used during training, see [TRPO](#2.1), [PPO](#2.2), and [A2C](#2.3). For the algorithm cores that call these networks, see [Core Components](#4).

---

## Policy Network Overview

The repository provides two policy network variants depending on whether the action space is continuous or discrete.

| Class | File | Action Space | Distribution |
|---|---|---|---|
| `Policy` | `models/mlp_policy.py` | Continuous (Box) | Gaussian |
| `DiscretePolicy` | `models/mlp_policy_disc.py` | Discrete | Categorical (softmax + multinomial) |

Both classes extend `nn.Module` and expose an identical method interface, which allows the algorithm cores to call them interchangeably. The `is_disc_action` boolean attribute signals which variant is in use.

**Diagram: Policy Network Class Map**

```mermaid
classDiagram
    class Policy {
        +is_disc_action = False
        +affine_layers ModuleList
        +action_mean Linear
        +action_log_std Parameter
        +forward(x)
        +select_action(x)
        +get_log_prob(x, actions)
        +get_kl(x)
        +get_fim(x)
    }
    class DiscretePolicy {
        +is_disc_action = True
        +affine_layers ModuleList
        +action_head Linear
        +forward(x)
        +select_action(x)
        +get_log_prob(x, actions)
        +get_kl(x)
        +get_fim(x)
    }
    class nn_Module {
    }
    nn_Module <|-- Policy : "models/mlp_policy.py"
    nn_Module <|-- DiscretePolicy : "models/mlp_policy_disc.py"
```

Sources: [models/mlp_policy.py:1-71](), [models/mlp_policy_disc.py:1-53]()

---

## Shared Interface Contract

All algorithm cores interact with a policy network only through the following methods. Both `Policy` and `DiscretePolicy` implement all of them.

| Method | Signature | Returns | Used By |
|---|---|---|---|
| `forward` | `(x)` | distribution parameters | internal |
| `select_action` | `(x)` | sampled action tensor | `Agent`, `collect_samples` |
| `get_log_prob` | `(x, actions)` | log π(a\|s) per sample | `trpo_step`, `ppo_step`, `a2c_step` |
| `get_kl` | `(x)` | KL divergence per sample | `trpo_step` (Fvp_direct) |
| `get_fim` | `(x)` | Fisher info diagonal M, mean/probs, info dict | `trpo_step` (Fvp_fim) |

The `is_disc_action` attribute is read by `trpo_step` to control which branches of `Fvp_fim` to execute (e.g., whether to add the `std` correction term to `JTMJv`).

**Diagram: Interface Contract Between Policy Networks and Algorithm Cores**

```mermaid
flowchart LR
    Agent["core/agent.py\nAgent.collect_samples()"] -->|"select_action(x)"| PN["policy_net\nPolicy or DiscretePolicy"]
    trpo["core/trpo.py\ntrpo_step()"] -->|"get_log_prob()\nget_kl()\nget_fim()\nis_disc_action"| PN
    ppo["core/ppo.py\nppo_step()"] -->|"get_log_prob()"| PN
    a2c["core/a2c.py\na2c_step()"] -->|"get_log_prob()"| PN
```

Sources: [core/trpo.py:64-92](), [models/mlp_policy.py:39-69](), [models/mlp_policy_disc.py:34-52]()

---

## MLP Architecture

Both classes share the same MLP backbone pattern.

**Construction** (`hidden_size` defaults to `(128, 128)`):

1. Build `affine_layers`: a `nn.ModuleList` of `nn.Linear` layers matching the `hidden_size` tuple.
2. Attach an output head (details differ by variant — see below).
3. Initialize output head weights with a `0.1` multiplier and zero bias to keep initial actions near zero.

**Forward pass** (shared backbone):

```
input x (batch, state_dim)
  → activation(Linear_1(x))
  → activation(Linear_2(x))
  → ...
  → output head
```

The activation function is selected by name at construction time (`'tanh'`, `'relu'`, or `'sigmoid'`; default is `'tanh'`).

Sources: [models/mlp_policy.py:7-37](), [models/mlp_policy_disc.py:7-32]()

---

## Continuous Policy (`Policy`)

**File:** `models/mlp_policy.py`

### Construction Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `state_dim` | int | — | Input dimension |
| `action_dim` | int | — | Output dimension |
| `hidden_size` | tuple | `(128, 128)` | Hidden layer widths |
| `activation` | str | `'tanh'` | Nonlinearity |
| `log_std` | float | `0` | Initial value for `action_log_std` |

### Output Head

- `action_mean`: `nn.Linear(last_dim, action_dim)` — the mean of the Gaussian.
- `action_log_std`: `nn.Parameter(torch.ones(1, action_dim) * log_std)` — a **state-independent** learned log standard deviation, shared across all states in the batch via `expand_as`.

[models/mlp_policy.py:23-27]()

### `forward(x)`

Returns a 3-tuple: `(action_mean, action_log_std, action_std)`.

- `action_log_std` is broadcast to match the batch size of `action_mean`.
- `action_std = exp(action_log_std)`.

[models/mlp_policy.py:29-37]()

### `select_action(x)`

Samples from `Normal(action_mean, action_std)` using `torch.normal`. Used by `Agent` during environment rollouts.

[models/mlp_policy.py:39-42]()

### `get_log_prob(x, actions)`

Computes the log probability of `actions` under the Gaussian distribution. Delegates to `normal_log_density` from `utils/math.py`.

[models/mlp_policy.py:53-55]()

### `get_kl(x)`

Computes the per-sample KL divergence between the **current** distribution and its **detached** copy (i.e., KL between π_θ and π_θ_old, where old is the current params before a step). This is used by `trpo_step`'s `Fvp_direct` to compute the Hessian-vector product via automatic differentiation.

Formula (sum over action dimensions):

```
KL = log(σ₁/σ₀) + (σ₀² + (μ₀ - μ₁)²) / (2σ₁²) - 0.5
```

[models/mlp_policy.py:44-51]()

### `get_fim(x)`

Returns the diagonal of the Fisher information matrix (FIM) in a form consumable by `Fvp_fim` in `trpo_step`.

- `M` (cov_inv): `exp(action_log_std)^(-2)` repeated for each sample — the inverse diagonal covariance, shape `(batch * action_dim,)`.
- `mu`: the action means, shape `(batch, action_dim)`.
- `info`: a dict with `std_id` (parameter index of `action_log_std` in `named_parameters()`) and `std_index` (flat parameter offset of `action_log_std`).

The `std_id` and `std_index` are used by `Fvp_fim` to filter out `action_log_std` from certain Jacobian computations and to apply the `2v` correction term for the std parameters.

[models/mlp_policy.py:57-69]()

---

## Discrete Policy (`DiscretePolicy`)

**File:** `models/mlp_policy_disc.py`

### Construction Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `state_dim` | int | — | Input dimension |
| `action_num` | int | — | Number of discrete actions |
| `hidden_size` | tuple | `(128, 128)` | Hidden layer widths |
| `activation` | str | `'tanh'` | Nonlinearity |

There is no `log_std` parameter — discrete actions have no variance parameter.

### Output Head

- `action_head`: `nn.Linear(last_dim, action_num)` followed by `torch.softmax(..., dim=1)` in `forward`.

[models/mlp_policy_disc.py:23-25]()

### `forward(x)`

Returns `action_prob`: a `(batch, action_num)` tensor of probabilities summing to 1 per sample.

[models/mlp_policy_disc.py:27-32]()

### `select_action(x)`

Samples one action index per sample using `action_prob.multinomial(1)`.

[models/mlp_policy_disc.py:34-37]()

### `get_log_prob(x, actions)`

Looks up the log probability of each taken action using `gather`:

```python
torch.log(action_prob.gather(1, actions.long().unsqueeze(1)))
```

[models/mlp_policy_disc.py:45-47]()

### `get_kl(x)`

Computes KL(π_old ‖ π_new) where `π_old` is the detached copy of the current output:

```
KL = Σ p₀ * (log p₀ - log p₁)
```

[models/mlp_policy_disc.py:39-43]()

### `get_fim(x)`

Returns the inverse action probabilities as the FIM diagonal:

- `M`: `action_prob^(-1)` flattened, shape `(batch * action_num,)`.
- `action_prob` as the mean output.
- Empty `info` dict `{}` — no `std_id` needed.

Because `is_disc_action = True`, `trpo_step`'s `Fvp_fim` skips the `std` correction branch when processing this policy.

[models/mlp_policy_disc.py:49-52](), [core/trpo.py:76-92]()

---

## Forward Pass Comparison

**Diagram: Forward Pass Data Flow**

```mermaid
flowchart TD
    subgraph "Policy (Continuous) — mlp_policy.py"
        Cin["input x\n(batch, state_dim)"] --> CA["affine_layers\nnn.ModuleList"]
        CA --> CMean["action_mean\nnn.Linear"]
        CMean --> CMeanOut["action_mean\n(batch, action_dim)"]
        CA --> CStd["action_log_std\nnn.Parameter"]
        CStd --> CStdOut["action_log_std\n(batch, action_dim) via expand_as"]
        CStdOut --> CStdExp["action_std = exp(action_log_std)"]
    end

    subgraph "DiscretePolicy — mlp_policy_disc.py"
        Din["input x\n(batch, state_dim)"] --> DA["affine_layers\nnn.ModuleList"]
        DA --> DHead["action_head\nnn.Linear"]
        DHead --> DSoftmax["softmax(dim=1)"]
        DSoftmax --> DOut["action_prob\n(batch, action_num)"]
    end
```

Sources: [models/mlp_policy.py:29-37](), [models/mlp_policy_disc.py:27-32]()

---

## `is_disc_action` Flag

The `is_disc_action` boolean is set at construction time and read by external consumers to branch behavior:

- `Policy.is_disc_action = False` [models/mlp_policy.py:9]()
- `DiscretePolicy.is_disc_action = True` [models/mlp_policy_disc.py:9]()

In `core/trpo.py`, `Fvp_fim` uses it to:

1. Decide whether to include `action_log_std` in the `filter_input_ids` set, which excludes it from Jacobian computation [core/trpo.py:78]().
2. Apply the additional `2v` term for std parameters only for continuous policies [core/trpo.py:89-91]().

---

## Output Weight Initialization

Both classes initialize their output head weights near zero:

```
weight.data.mul_(0.1)
bias.data.mul_(0.0)
```

This causes the network to output near-zero actions initially, which prevents large early policy updates from destabilizing training. See [models/mlp_policy.py:24-25]() and [models/mlp_policy_disc.py:24-25]().

---

# Page: Value Network

# Value Network

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/common.py](core/common.py)
- [core/trpo.py](core/trpo.py)
- [models/mlp_critic.py](models/mlp_critic.py)

</details>



This page documents the `Value` class defined in `models/mlp_critic.py`, which serves as the critic baseline in all policy gradient algorithms (TRPO, PPO, A2C) implemented in this repository. It covers the network architecture, initialization scheme, forward interface, and how algorithm step functions consume it.

For the policy networks that the critic works alongside, see [Policy Networks](#5.1). For details on how advantages are computed using the critic's output, see [Advantage Estimation](#4.5).

---

## Role in the Actor-Critic Architecture

Every training script in this repository uses an actor-critic structure. The `Value` network is the **critic**: it estimates the expected return from a given state, V(s). This estimate is used by `estimate_advantages` ([core/common.py:5-24]()) to compute Generalized Advantage Estimates (GAE), which then guide the policy update.

**Data flow diagram: Value network in the training loop**

```mermaid
flowchart LR
    states["states (batch)"]
    value_net["value_net\n(Value)"]
    values["values\nV(s)"]
    estimate_advantages["estimate_advantages()"]
    advantages["advantages"]
    returns["returns"]
    step["trpo_step / ppo_step / a2c_step"]

    states --> value_net
    value_net --> values
    values --> estimate_advantages
    estimate_advantages --> advantages
    estimate_advantages --> returns
    advantages --> step
    returns --> step
    value_net --> step
```

Sources: `models/mlp_critic.py`, `core/common.py`, `core/trpo.py`

---

## Class Definition

The `Value` class ([models/mlp_critic.py:5-30]()) is a straightforward multi-layer perceptron that maps a state vector to a single scalar.

| Constructor Argument | Type | Default | Description |
|---|---|---|---|
| `state_dim` | `int` | — | Dimensionality of the input state |
| `hidden_size` | `tuple[int]` | `(128, 128)` | Width of each hidden layer |
| `activation` | `str` | `'tanh'` | Activation function: `'tanh'`, `'relu'`, or `'sigmoid'` |

### Architecture

The network is composed of:
- **`affine_layers`** — a `nn.ModuleList` of `nn.Linear` layers, one per entry in `hidden_size`
- **`value_head`** — a single `nn.Linear(last_dim, 1)` output layer

**Architecture diagram: `Value` MLP structure**

```mermaid
flowchart LR
    input["x\n(state_dim,)"]
    L1["affine_layers[0]\nLinear(state_dim → 128)\n+ activation"]
    L2["affine_layers[1]\nLinear(128 → 128)\n+ activation"]
    head["value_head\nLinear(128 → 1)"]
    output["value\nscalar"]

    input --> L1 --> L2 --> head --> output
```

Sources: `models/mlp_critic.py:15-30`

---

## Weight Initialization

The output head (`value_head`) uses near-zero initialization to prevent large value estimates at the start of training:

| Layer | Weight init | Bias init |
|---|---|---|
| `affine_layers[i]` | PyTorch default (Kaiming uniform) | PyTorch default |
| `value_head` | multiplied by `0.1` | multiplied by `0.0` |

This is done explicitly at construction time ([models/mlp_critic.py:22-23]()):

```
self.value_head.weight.data.mul_(0.1)
self.value_head.bias.data.mul_(0.0)
```

Starting with small weights makes the critic unbiased at initialization and stabilizes early training.

Sources: `models/mlp_critic.py:22-23`

---

## Forward Pass

```
forward(x) → Tensor of shape (batch, 1)
```

The `forward` method ([models/mlp_critic.py:25-30]()) applies the activation function after each affine layer, then passes the result through `value_head`:

1. For each layer in `affine_layers`: `x = activation(affine(x))`
2. `value = value_head(x)`
3. Returns `value` — shape `(N, 1)` for a batch of `N` states

The output is **not** squeezed; callers receive a `(N, 1)` tensor.

Sources: `models/mlp_critic.py:25-30`

---

## How Algorithm Step Functions Use the Value Network

Each algorithm step function receives `value_net` as a parameter and uses it in two distinct roles:

### 1. Generating value predictions for advantage estimation

Before calling a step function, the training loop calls `value_net(states)` to produce `values`, which are passed into `estimate_advantages` along with `rewards` and `masks`. The GAE computation uses these predictions as the temporal-difference baseline ([core/common.py:14]()):

```
deltas[i] = rewards[i] + gamma * prev_value * masks[i] - values[i]
```

### 2. Critic update inside the step function

Each step function updates `value_net`'s parameters using the `returns` produced by `estimate_advantages` (which equals `values + advantages`) as regression targets.

| Algorithm | Optimizer used | Loss |
|---|---|---|
| TRPO | `scipy.optimize.fmin_l_bfgs_b` | MSE + L2 weight decay |
| PPO | `Adam` (separate `optimizer_value`) | MSE + L2 weight decay |
| A2C | `Adam` (separate `optimizer_value`) | MSE + L2 weight decay |

In TRPO specifically ([core/trpo.py:45-62]()), the critic loss function is evaluated by flattening and restoring `value_net` parameters via `get_flat_params_from` / `set_flat_params_to`, because `fmin_l_bfgs_b` operates on numpy arrays rather than PyTorch tensors.

**Component interaction diagram**

```mermaid
flowchart TD
    Value["Value\n(models/mlp_critic.py)"]
    trpo["trpo_step\n(core/trpo.py)"]
    ppo["ppo_step\n(core/ppo.py)"]
    a2c["a2c_step\n(core/a2c.py)"]
    estimate["estimate_advantages\n(core/common.py)"]
    lbfgs["scipy fmin_l_bfgs_b"]
    adam_ppo["Adam optimizer\n(PPO)"]
    adam_a2c["Adam optimizer\n(A2C)"]

    Value -- "forward(states) → values" --> estimate
    estimate -- "returns" --> trpo
    estimate -- "returns" --> ppo
    estimate -- "returns" --> a2c
    trpo -- "get_value_loss()" --> lbfgs
    lbfgs -- "set_flat_params_to(value_net)" --> Value
    ppo -- "value_loss.backward()" --> adam_ppo
    adam_ppo -- "step()" --> Value
    a2c -- "value_loss.backward()" --> adam_a2c
    adam_a2c -- "step()" --> Value
```

Sources: `core/trpo.py:41-62`, `core/common.py:5-24`, `models/mlp_critic.py`

---

## Summary

| Property | Detail |
|---|---|
| File | `models/mlp_critic.py` |
| Class | `Value` |
| Base class | `nn.Module` |
| Input | State tensor, shape `(N, state_dim)` |
| Output | Value estimate tensor, shape `(N, 1)` |
| Default hidden size | `(128, 128)` |
| Default activation | `tanh` |
| Output head init | weights ×0.1, bias ×0.0 |
| Used by | `trpo_step`, `ppo_step`, `a2c_step`, `estimate_advantages` |

---

# Page: Discriminator Network

# Discriminator Network

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gail/gail_gym.py](gail/gail_gym.py)
- [models/mlp_discriminator.py](models/mlp_discriminator.py)

</details>



This page documents the `Discriminator` class defined in `models/mlp_discriminator.py` and its role within the GAIL training loop. It covers the network architecture, the sigmoid output and its interpretation, the `expert_reward` function that consumes the discriminator's output, and the BCELoss-based training procedure.

For the broader GAIL pipeline (expert trajectory collection, PPO policy updates, command-line arguments), see [GAIL Training](#3.2). For the value network, which shares a similar MLP structure but serves a different purpose, see [Value Network](#5.2).

---

## Purpose in GAIL

In Generative Adversarial Imitation Learning, a discriminator is trained to distinguish between state-action pairs produced by the **agent** and those recorded from the **expert**. Its output — a probability in `(0, 1)` — is repurposed as a reward signal: the agent is rewarded when the discriminator is fooled into classifying its behavior as expert-like.

The discriminator and policy are trained adversarially:
- The **discriminator** is updated to correctly label agent vs. expert transitions.
- The **policy** (via PPO) is updated to maximize the discriminator-derived reward, which pushes agent behavior toward the expert distribution.

---

## Class Definition

**`Discriminator`** — [models/mlp_discriminator.py:5-30]()

| Constructor Argument | Type | Default | Description |
|---|---|---|---|
| `num_inputs` | `int` | — | Dimension of the input vector (state dim + action dim) |
| `hidden_size` | `tuple` | `(128, 128)` | Number of units in each hidden layer |
| `activation` | `str` | `'tanh'` | Activation function: `'tanh'`, `'relu'`, or `'sigmoid'` |

The input to the discriminator is a **concatenated state-action vector**. In `gail_gym.py`, it is instantiated as:

```
discrim_net = Discriminator(state_dim + action_dim)
```

[gail/gail_gym.py:81]()

---

## Architecture

The network is a fully-connected MLP with the following structure:

- **Hidden layers:** a `ModuleList` of `nn.Linear` layers, one per entry in `hidden_size`, each followed by the chosen activation.
- **Output head (`self.logic`):** a single `nn.Linear` mapping the last hidden dimension to a scalar, followed by `torch.sigmoid` to produce a probability in `(0, 1)`.
- **Output head initialization:** weights are scaled by `0.1` and biases are zeroed out, matching the near-zero initialization used in other model heads in this codebase.

[models/mlp_discriminator.py:15-30]()

**Discriminator Architecture**

```mermaid
flowchart TD
    input["Input: concat(state, action)\nshape: (batch, state_dim + action_dim)"]
    l1["affine_layers[0]\nnn.Linear → activation"]
    l2["affine_layers[1]\nnn.Linear → activation"]
    logic["self.logic\nnn.Linear → 1"]
    sigmoid["torch.sigmoid"]
    output["prob\nshape: (batch, 1)\nrange: (0, 1)"]

    input --> l1 --> l2 --> logic --> sigmoid --> output
```

Sources: [models/mlp_discriminator.py:5-30]()

---

## Forward Pass

```
def forward(self, x):
    for affine in self.affine_layers:
        x = self.activation(affine(x))
    prob = torch.sigmoid(self.logic(x))
    return prob
```

[models/mlp_discriminator.py:25-30]()

The returned `prob` is close to **1** when the network classifies the input as **agent-generated**, and close to **0** when it classifies the input as **expert-generated**. This labeling convention is established by the training loss (see below).

---

## Integration into the GAIL Training Loop

**Data flow from discriminator output to reward**

```mermaid
flowchart LR
    agent_traj["Agent trajectory\n(states, actions)"]
    expert_traj["expert_traj\nnp.ndarray"]
    discrim_net["discrim_net\nDiscriminator"]
    g_o["g_o\nagent output prob"]
    e_o["e_o\nexpert output prob"]
    bce["discrim_criterion\nnn.BCELoss"]
    discrim_loss["discrim_loss"]
    optimizer_discrim["optimizer_discrim\nAdam"]

    agent_traj --> discrim_net --> g_o --> bce
    expert_traj --> discrim_net --> e_o --> bce
    bce --> discrim_loss --> optimizer_discrim

    agent_traj2["state, action\n(single transition)"]
    expert_reward_fn["expert_reward(state, action)"]
    discrim_net2["discrim_net\nDiscriminator"]
    neg_log["-log(discrim_net(state_action)[0])"]
    reward["custom_reward\nfor Agent"]

    agent_traj2 --> expert_reward_fn --> discrim_net2 --> neg_log --> reward
```

Sources: [gail/gail_gym.py:98-130]()

### Expert Reward Function

[gail/gail_gym.py:98-101]()

```
def expert_reward(state, action):
    state_action = tensor(np.hstack([state, action]), dtype=dtype)
    with torch.no_grad():
        return -math.log(discrim_net(state_action)[0].item())
```

The reward is `-log(D(s, a))`. When the discriminator is fooled (outputs a low probability, near 0), the negative log is large and the agent receives a high reward. This follows the standard GAIL reward formulation.

This function is passed as `custom_reward` to the `Agent` instance, which calls it at each step during trajectory collection. See [Agent and Sample Collection](#4.1) for how `custom_reward` is applied.

### Discriminator Update

[gail/gail_gym.py:121-130]()

Each call to `update_params` performs one discriminator update step:

| Variable | Description |
|---|---|
| `g_o` | `discrim_net` output for agent state-action pairs — target label is `1` |
| `e_o` | `discrim_net` output for expert state-action pairs — target label is `0` |
| `discrim_criterion` | `nn.BCELoss()` |
| `optimizer_discrim` | `torch.optim.Adam` with `lr=args.learning_rate` |

The total loss is:

```
discrim_loss = BCELoss(g_o, ones) + BCELoss(e_o, zeros)
```

This trains the discriminator to output `1` for agent samples and `0` for expert samples, consistent with the reward convention above.

---

## Device Handling

The discriminator is moved to CPU before trajectory collection (because the `Agent` workers run on CPU) and moved back to the training device afterward:

[gail/gail_gym.py:154-156]()

```
discrim_net.to(torch.device('cpu'))
batch, log = agent.collect_samples(args.min_batch_size, render=args.render)
discrim_net.to(device)
```

This matches the same CPU-transfer pattern used for the policy network. See [Agent and Sample Collection](#4.1) for details on why workers require CPU tensors.

---

## Summary of Key Symbols

| Symbol | File | Role |
|---|---|---|
| `Discriminator` | `models/mlp_discriminator.py` | Network class |
| `discrim_net` | `gail/gail_gym.py` | Instantiated discriminator |
| `discrim_criterion` | `gail/gail_gym.py` | `nn.BCELoss()` loss function |
| `optimizer_discrim` | `gail/gail_gym.py` | Adam optimizer for discriminator |
| `expert_reward` | `gail/gail_gym.py` | Converts D(s,a) to `-log(D(s,a))` reward |
| `g_o` / `e_o` | `gail/gail_gym.py` | Agent / expert discriminator outputs |
| `self.affine_layers` | `models/mlp_discriminator.py` | `ModuleList` of hidden `nn.Linear` layers |
| `self.logic` | `models/mlp_discriminator.py` | Scalar output head |

Sources: [models/mlp_discriminator.py:1-30](), [gail/gail_gym.py:81-130]()

---

# Page: Utilities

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

# Page: PyTorch Parameter Utilities

# PyTorch Parameter Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/trpo.py](core/trpo.py)
- [utils/torch.py](utils/torch.py)

</details>



## Purpose and Scope

This page documents `utils/torch.py`, which provides tensor type aliases, device transfer helpers, and the flat-parameter manipulation functions that are essential to TRPO's natural gradient computation. These utilities are consumed throughout `core/trpo.py` and, to a lesser extent, by the other algorithm step functions.

For TRPO's higher-level algorithmic logic (conjugate gradients, line search), see [TRPO Step](#4.2). For the overview of the `utils/` package and what it re-exports, see [Utilities](#6).

---

## Tensor Type Aliases

`utils/torch.py` re-exports several PyTorch names as module-level aliases so callers can use them without repeatedly importing `torch`.

[utils/torch.py:1-10]()

| Alias | Underlying Symbol | Typical Use |
|---|---|---|
| `tensor` | `torch.tensor` | Wrapping numpy arrays from scipy into tensors |
| `DoubleTensor` | `torch.DoubleTensor` | Double-precision tensors |
| `FloatTensor` | `torch.FloatTensor` | Single-precision tensors |
| `LongTensor` | `torch.LongTensor` | Integer index tensors |
| `ByteTensor` | `torch.ByteTensor` | Boolean/mask tensors |
| `ones` | `torch.ones` | Creating all-ones tensors (used in FIM-based Fvp) |
| `zeros` | `torch.zeros` | Zero-filling gradient slots |

These aliases are imported by all consumers via `from utils import *`, which re-exports everything through `utils/__init__.py`.

Sources: [utils/torch.py:1-10]()

---

## `to_device`

```
to_device(device, *args) -> list[Tensor]
```

[utils/torch.py:13-14]()

Moves each tensor in `args` to `device` by calling `.to(device)` on each one. Returns a list of the relocated tensors.

**Usage pattern** in training scripts:

```
states, actions, returns, advantages = to_device(device, states, actions, returns, advantages)
```

This is called at the top of each training loop iteration to place the sampled batch on the correct device before passing it to the algorithm step function.

Sources: [utils/torch.py:13-14]()

---

## Flat Parameter Manipulation

TRPO's conjugate gradient solver and the L-BFGS-B value network optimizer both require parameters to be expressed as a single 1-D vector. The three functions below implement the conversion in both directions.

**Why flat vectors?**

- `scipy.optimize.fmin_l_bfgs_b` (used for critic updates) expects a flat numpy array and returns one.
- The conjugate gradient algorithm in `core/trpo.py` operates on flat gradient vectors, step directions, and parameter updates.
- The line search in `core/trpo.py` reads the current flat parameter vector, adds a fraction of the full step, and writes the result back.

**Module layout for flat parameter flow:**

```mermaid
flowchart TD
    A["model.parameters()"]
    B["get_flat_params_from(model)"]
    C["flat 1-D Tensor"]
    D["set_flat_params_to(model, flat_params)"]
    E["model.parameters() updated"]

    A --> B --> C --> D --> E
```

Sources: [utils/torch.py:17-33](), [core/trpo.py:59-62](), [core/trpo.py:120-122]()

---

### `get_flat_params_from`

[utils/torch.py:17-23]()

Iterates over `model.parameters()`, flattens each parameter tensor to 1-D with `.view(-1)`, and concatenates all of them into a single `Tensor` via `torch.cat`.

| Step | Operation |
|---|---|
| 1 | Iterate `model.parameters()` |
| 2 | `.view(-1)` each parameter |
| 3 | `torch.cat(params)` into a flat 1-D tensor |

**Called by** `core/trpo.py` at two points:

- To obtain the current critic parameters before passing them to `scipy.optimize.fmin_l_bfgs_b` as an initial point. [core/trpo.py:59-60]()
- To snapshot the current policy parameters before the line search. [core/trpo.py:120]()

Sources: [utils/torch.py:17-23](), [core/trpo.py:59-60](), [core/trpo.py:120]()

---

### `set_flat_params_to`

[utils/torch.py:26-32]()

The inverse of `get_flat_params_from`. Slices `flat_params` in parameter-size chunks and copies each slice into the corresponding parameter's `.data` field.

| Step | Operation |
|---|---|
| 1 | Iterate `model.parameters()` |
| 2 | Compute `flat_size = prod(param.size())` |
| 3 | Slice `flat_params[prev_ind : prev_ind + flat_size]` |
| 4 | `.view(param.size())` and `.copy_()` into `param.data` |
| 5 | Advance `prev_ind` |

**Key detail:** Parameters are written to `.data` directly, bypassing the autograd graph. This is intentional — the caller (L-BFGS-B or line search) is managing optimization externally and only needs the forward pass to reflect the new weights.

**Called by** `core/trpo.py`:

- Inside `get_value_loss` on every L-BFGS-B callback to install the candidate parameters into the value net. [core/trpo.py:46]()
- After L-BFGS-B converges, to commit the final critic parameters. [core/trpo.py:62]()
- Inside `line_search` to test each step fraction. [core/trpo.py:30]()
- After `line_search` completes, to commit the accepted policy parameters. [core/trpo.py:122]()

Sources: [utils/torch.py:26-32](), [core/trpo.py:30](), [core/trpo.py:46](), [core/trpo.py:62](), [core/trpo.py:122]()

---

### `get_flat_grad_from`

[utils/torch.py:35-47]()

Reads accumulated `.grad` fields from an iterable of parameters and concatenates them into a flat 1-D tensor.

```
get_flat_grad_from(inputs, grad_grad=False) -> Tensor
```

| `grad_grad` | Source field | Use case |
|---|---|---|
| `False` (default) | `param.grad` | Standard gradient after `.backward()` |
| `True` | `param.grad.grad` | Second-order gradient (gradient of a gradient) |

When `param.grad` is `None` (the parameter received no gradient), a zero tensor of the matching size is inserted.

**Called by** `core/trpo.py` inside `get_value_loss` to extract the value network's gradient vector for the L-BFGS-B callback: [core/trpo.py:57]()

```
return value_loss.item(), get_flat_grad_from(value_net.parameters()).cpu().numpy()
```

`scipy.optimize.fmin_l_bfgs_b` requires the objective function to return both the scalar loss and the flat numpy gradient.

Sources: [utils/torch.py:35-47](), [core/trpo.py:57]()

---

### `compute_flat_grad`

[utils/torch.py:50-74]()

```
compute_flat_grad(output, inputs, filter_input_ids=set(),
                  retain_graph=False, create_graph=False) -> Tensor
```

A more capable gradient utility that:

1. Accepts a `filter_input_ids` set of integer indices into `inputs`. Parameters at those indices are excluded from the `torch.autograd.grad` call and replaced with zero tensors in the output. This lets the caller zero-out gradients for specific parameters (e.g., the log-std parameter in continuous policy FIM computation).
2. Accepts `create_graph=True` to build a higher-order differentiation graph (needed for the Fisher-vector product computation).
3. When `create_graph=True`, automatically sets `retain_graph=True`.
4. Clears `.grad` on all non-filtered parameters after computation.

**Behavior table:**

| Flag | Effect |
|---|---|
| `filter_input_ids` | Replaces gradient for those parameter indices with `zeros(...)` |
| `create_graph=True` | Keeps the computation graph alive; enables a second `.backward()` through the result |
| `retain_graph=True` | Keeps the graph alive without building a new one |

**Called in** `core/trpo.py` inside `Fvp_fim` for the Fisher Information Matrix based Hessian-vector product:

- First call with `create_graph=True` to get `Jt` (Jacobian of mean w.r.t. parameters, keeping the graph): [core/trpo.py:82]()
- Second call (no `create_graph`) to get `JTMJv` (final FIM-vector product): [core/trpo.py:87]()

Sources: [utils/torch.py:50-74](), [core/trpo.py:82](), [core/trpo.py:87]()

---

## Higher-Order Differentiation Pattern

TRPO's Fisher-vector product (`Fvp`) requires second-order derivatives. The two implementations in `core/trpo.py` each use a different path through these utilities.

**FIM-based path (`Fvp_fim`):**

```mermaid
flowchart TD
    mu["policy mean output (mu)"]
    t["auxiliary ones vector (t)"]
    Jt["compute_flat_grad(mu_t, params, create_graph=True)"]
    Jtv["(Jt * v).sum()"]
    Jv["torch.autograd.grad(Jtv, t)"]
    MJv["M * Jv.detach()"]
    JTMJv["compute_flat_grad(mu_MJv, params)"]
    result["JTMJv / N + v * damping"]

    mu --> t --> Jt --> Jtv --> Jv --> MJv --> JTMJv --> result
```

The `create_graph=True` flag on the first `compute_flat_grad` call is what keeps the computation graph alive so that `torch.autograd.grad(Jtv, t)` can differentiate back through `Jt`.

**Direct KL path (`Fvp_direct`):**

Uses `torch.autograd.grad(..., create_graph=True)` directly on the KL divergence, then calls `torch.autograd.grad` a second time on the dot product of the first-order gradients with `v`. This is a textbook second-order gradient computation. [core/trpo.py:95-106]()

Sources: [core/trpo.py:75-107](), [utils/torch.py:50-74]()

---

## Call Graph: Where Each Utility Is Used

```mermaid
flowchart LR
    TU["utils/torch.py"]

    gfp["get_flat_params_from"]
    sfp["set_flat_params_to"]
    gfg["get_flat_grad_from"]
    cfg["compute_flat_grad"]
    tdev["to_device"]

    TU --> gfp
    TU --> sfp
    TU --> gfg
    TU --> cfg
    TU --> tdev

    trpo["core/trpo.py\ntrpo_step / line_search"]
    examples["examples/\ntrpo_gym.py / ppo_gym.py / a2c_gym.py / gail_gym.py"]

    gfp --> trpo
    sfp --> trpo
    gfg --> trpo
    cfg --> trpo
    tdev --> examples
```

| Function | Primary Caller | Purpose in Caller |
|---|---|---|
| `get_flat_params_from` | `trpo_step`, `line_search` | Extract parameter vector for L-BFGS-B init and line search snapshot |
| `set_flat_params_to` | `trpo_step`, `line_search` | Write back parameters from L-BFGS-B result or line search candidate |
| `get_flat_grad_from` | `get_value_loss` (inside `trpo_step`) | Supply flat gradient to scipy L-BFGS-B callback |
| `compute_flat_grad` | `Fvp_fim` (inside `trpo_step`) | Build Jacobian and FIM-vector product for conjugate gradient |
| `to_device` | All example training scripts | Transfer sampled batch tensors to GPU/CPU before algorithm step |

Sources: [utils/torch.py:1-74](), [core/trpo.py:41-124]()

---

# Page: ZFilter and Replay Memory

# ZFilter and Replay Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/agent.py](core/agent.py)
- [gail/save_expert_traj.py](gail/save_expert_traj.py)
- [utils/replay_memory.py](utils/replay_memory.py)
- [utils/zfilter.py](utils/zfilter.py)

</details>



This page documents two utility modules used throughout the training and evaluation pipelines: `utils/zfilter.py`, which provides online state normalization via `RunningStat` and `ZFilter`, and `utils/replay_memory.py`, which provides the `Transition` namedtuple and `Memory` class used for on-policy trajectory storage.

For how the `Agent` class uses `Memory` and `running_state` (the `ZFilter` instance) during sample collection, see [Agent and Sample Collection](#4.1). For how `ZFilter` is frozen during expert trajectory collection for GAIL, see [Saving Expert Trajectories](#3.1).

---

## RunningStat

**File:** [utils/zfilter.py:7-43]()

`RunningStat` implements Welford's online algorithm for computing a running mean and variance over a stream of vectors without storing the full history. It is used internally by `ZFilter` to maintain stable normalization statistics.

### Internal State

| Attribute | Type | Description |
|-----------|------|-------------|
| `_n` | `int` | Count of observations seen so far |
| `_M` | `np.ndarray` | Running mean vector |
| `_S` | `np.ndarray` | Running sum of squared deviations |

### Properties

| Property | Formula | Notes |
|----------|---------|-------|
| `n` | `_n` | Total number of observations pushed |
| `mean` | `_M` | Current running mean |
| `var` | `_S / (_n - 1)` | Unbiased variance; falls back to `_M²` when `_n == 1` |
| `std` | `sqrt(var)` | Standard deviation, derived from `var` |
| `shape` | `_M.shape` | Shape of the tracked vector |

### The `push(x)` Method

[utils/zfilter.py:13-22]()

Each call to `push(x)` updates the mean and variance using Welford's recurrence:

```
M_new = M_old + (x - M_old) / n
S_new = S_old + (x - M_old) * (x - M_new)
```

This is numerically stable and avoids accumulating floating-point error that would arise from summing values directly.

**Diagram: Welford Update Step**

```mermaid
flowchart LR
    A["push(x)"] --> B["_n += 1"]
    B --> C{"_n == 1?"}
    C -- "Yes" --> D["_M = x"]
    C -- "No" --> E["oldM = _M.copy()"]
    E --> F["_M = oldM + (x - oldM) / _n"]
    F --> G["_S = _S + (x - oldM) * (x - _M)"]
```

Sources: [utils/zfilter.py:1-43]()

---

## ZFilter

**File:** [utils/zfilter.py:45-68]()

`ZFilter` wraps a `RunningStat` instance and applies three optional transformations to an input vector:

1. **Demean**: subtract the running mean
2. **Destd**: divide by the running standard deviation (plus a small epsilon `1e-8`)
3. **Clip**: clamp values to `[-clip, +clip]`

It is instantiated once per training run and passed as `running_state` to the `Agent` and all worker processes. Because it is serialized into a model checkpoint (alongside `policy_net` and `value_net`), it carries the learned normalization statistics with it.

### Constructor Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `shape` | required | Shape of the input observation vector |
| `demean` | `True` | Whether to subtract the running mean |
| `destd` | `True` | Whether to divide by the running std |
| `clip` | `10.0` | Clip magnitude; `0` or `False` disables clipping |

### The `fix` Flag

`ZFilter` has a boolean attribute `fix` (default `False`). When `fix = True`, the `__call__` method skips the `rs.push(x)` update step — the normalization statistics are frozen in place. This is used in two contexts:

- **Expert trajectory collection** ([gail/save_expert_traj.py:34]()): `running_state.fix = True` is set before the expert rollout begins, so the statistics from training are preserved without modification.
- **Evaluation runs**: Setting `fix = True` allows evaluating against a stable, pre-computed normalization baseline without contaminating the running statistics with evaluation data.

### `__call__(x, update=True)` Logic

[utils/zfilter.py:59-68]()

**Diagram: ZFilter Call Flow**

```mermaid
flowchart TD
    input["x (raw observation)"] --> check_update{"update=True\nand fix=False?"}
    check_update -- "Yes" --> push["rs.push(x)\n(update RunningStat)"]
    check_update -- "No" --> demean_check
    push --> demean_check{"demean?"}
    demean_check -- "Yes" --> demean["x = x - rs.mean"]
    demean_check -- "No" --> destd_check
    demean --> destd_check{"destd?"}
    destd_check -- "Yes" --> destd["x = x / (rs.std + 1e-8)"]
    destd_check -- "No" --> clip_check
    destd --> clip_check{"clip?"}
    clip_check -- "Yes" --> clip["x = np.clip(x, -clip, clip)"]
    clip_check -- "No" --> output
    clip --> output["return normalized x"]
```

Sources: [utils/zfilter.py:45-68]()

### Usage in Training Scripts

In every training script, `running_state` is initialized as:

```python
running_state = ZFilter((state_dim,), clip=5)
```

It is then:
- Passed to the `Agent` constructor as `running_state`
- Stored in the checkpoint pickle alongside `policy_net` and `value_net`
- Used in `collect_samples()` to normalize each `state` and `next_state` before storing them in `Memory`

[core/agent.py:31-46]()

---

## Transition and Memory

**File:** [utils/replay_memory.py]()

These two constructs handle on-policy trajectory storage. Despite the name "replay memory" (a term often associated with off-policy methods like DQN), this implementation is used as a simple ordered buffer that stores one batch of on-policy experience per training iteration.

### `Transition` Namedtuple

[utils/replay_memory.py:7-8]()

```
Transition = namedtuple('Transition', ('state', 'action', 'mask', 'next_state', 'reward'))
```

| Field | Type | Description |
|-------|------|-------------|
| `state` | `np.ndarray` | Normalized observation at time `t` |
| `action` | `np.ndarray` or `int` | Action taken at time `t` |
| `mask` | `int` | `1` if episode continues, `0` if terminal (`done`) |
| `next_state` | `np.ndarray` | Normalized observation at time `t+1` |
| `reward` | `float` | Scalar reward (environment or custom) |

The `mask` field encodes episode continuation. It equals `0` at terminal states and `1` otherwise. The advantage estimation code in `core/common.py` uses `mask` to zero out value bootstrapping at episode boundaries.

### `Memory` Class

[utils/replay_memory.py:11-30]()

`Memory` is a list-backed store of `Transition` objects with three methods:

| Method | Signature | Description |
|--------|-----------|-------------|
| `push` | `push(*args)` | Appends a new `Transition(*args)` to `self.memory` |
| `sample` | `sample(batch_size=None)` | Returns a `Transition` of tuples (full buffer or random subset) |
| `append` | `append(new_memory)` | Concatenates another `Memory`'s list into `self.memory` |

**The `sample()` return value** — when called without arguments — transposes the list of `Transition` records into a single `Transition` where each field is a tuple of all values for that field across the batch. This is used in `core/agent.py` to produce a `batch` object where `batch.state`, `batch.action`, etc. are sequences that can be stacked into tensors.

[core/agent.py:142]()

### Memory Lifecycle in the Agent

**Diagram: Memory Flow Through Agent.collect_samples**

```mermaid
sequenceDiagram
    participant main as "Agent.collect_samples()"
    participant worker as "collect_samples(pid>0)"
    participant mem0 as "Memory (pid=0)"
    participant memN as "Memory (pid=N)"
    participant queue as "multiprocessing.Queue"

    main ->> mem0: "push(state, action, mask, next_state, reward)"
    worker ->> memN: "push(state, action, mask, next_state, reward)"
    worker ->> queue: "queue.put([pid, memN, log])"
    main ->> queue: "pid, worker_memory, worker_log = queue.get()"
    main ->> mem0: "append(worker_memory)"
    main ->> mem0: "batch = memory.sample()"
    note over mem0: "batch is a Transition of tuples\n(one tuple per field)"
```

Sources: [core/agent.py:19-56](), [core/agent.py:134-142](), [utils/replay_memory.py:1-30]()

---

## How ZFilter and Memory Interact

Both components are used together inside `collect_samples()`. The flow per environment step is:

1. Raw `state` from `env.reset()` or `env.step()` is passed through `running_state(state)` (a `ZFilter` call), which updates the running statistics and returns a normalized state.
2. The normalized `state`, `action`, `mask`, `next_state`, and `reward` are pushed into a `Memory` instance via `memory.push(...)`.
3. At the end of collection, `memory.sample()` returns the full batch as a `Transition` of tuples.
4. The batch is consumed by the advantage estimator and algorithm step functions (`trpo_step`, `ppo_step`, `a2c_step`).

**Diagram: Per-Step Data Pipeline**

```mermaid
flowchart LR
    env["env.step(action)"] --> raw_state["raw next_state"]
    raw_state --> zfilter["running_state(next_state)\nZFilter.__call__"]
    zfilter --> rstat["RunningStat.push(x)\n(if not fix)"]
    zfilter --> norm_state["normalized next_state"]
    norm_state --> push["Memory.push(\n  state, action, mask,\n  next_state, reward\n)"]
    push --> memory_list["Memory.memory\n[Transition, ...]"]
    memory_list --> sample["Memory.sample()"]
    sample --> batch["batch: Transition of tuples"]
    batch --> algo["estimate_advantages()\n+ ppo_step / trpo_step / a2c_step"]
```

Sources: [core/agent.py:29-63](), [utils/zfilter.py:59-68](), [utils/replay_memory.py:15-24]()

---

## Summary Table

| Class / Type | File | Role |
|---|---|---|
| `RunningStat` | `utils/zfilter.py` | Welford online mean/variance tracker |
| `ZFilter` | `utils/zfilter.py` | Stateful normalizer; `fix=True` freezes stats |
| `Transition` | `utils/replay_memory.py` | Namedtuple holding one environment step |
| `Memory` | `utils/replay_memory.py` | Ordered buffer of `Transition` objects |