<!-- source: DeepWiki mcp.deepwiki.com · repo google/brax · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [brax/__init__.py](brax/__init__.py)
- [brax/io/html.py](brax/io/html.py)
- [docs/release-notes/v0.12.1.md](docs/release-notes/v0.12.1.md)
- [docs/release-notes/v0.12.4.md](docs/release-notes/v0.12.4.md)
- [docs/release-notes/v0.12.5.md](docs/release-notes/v0.12.5.md)
- [docs/release-notes/v0.13.0.md](docs/release-notes/v0.13.0.md)
- [docs/release-notes/v0.14.0.md](docs/release-notes/v0.14.0.md)
- [docs/release-notes/v0.14.1.md](docs/release-notes/v0.14.1.md)
- [pyproject.toml](pyproject.toml)

</details>



This page introduces the Brax repository, its purpose, and its major subsystems. It is intended as the entry point for understanding how the codebase is organized. For detailed treatment of any subsystem, follow the links to the relevant child pages.

> **Maintenance notice (as of v0.12.4):** Only `brax/training` is actively maintained. For physics simulation, users are directed to [MuJoCo MJX](https://github.com/google-deepmind/mujoco) or [MuJoCo Warp](https://github.com/google-deepmind/mujoco_warp). For environments, users are directed to [MuJoCo Playground](https://github.com/google-deepmind/mujoco_playground). See [README.md:3-4]().

---

## What Brax Is

Brax is a differentiable physics engine and reinforcement learning toolkit written in [JAX](https://github.com/google/jax). Its primary design goals are:

- **Speed** — millions of physics steps per second on TPU/GPU via XLA compilation.
- **Scalability** — single-device and massively parallel multi-device simulation without distributed infrastructure.
- **Differentiability** — the physics simulation is end-to-end differentiable, enabling gradient-based policy optimization directly through the simulator.
- **Interoperability** — compatible with standard RL frameworks (Gym, DM-Env, PyTorch).

The package is available as `brax` on PyPI and requires Python ≥ 3.10 and JAX ≥ 0.4.6. See [pyproject.toml:6-54]().

The four top-level symbols exported from `brax.__init__` are `System`, `State`, `Transform`, and `Motion` — the core data model types. See [brax/__init__.py:19-23]().

Sources: [README.md:1-18](), [pyproject.toml:6-54](), [brax/__init__.py]()

---

## Repository Structure

**Top-level package layout:**

| Package / Module | Role |
|---|---|
| `brax/base.py` | Core data model: `System`, `State`, `Transform`, `Motion` |
| `brax/mjx/` | MuJoCo XLA physics backend (highest fidelity) |
| `brax/generalized/` | Generalized-coordinates physics backend |
| `brax/positional/` | Position-Based Dynamics backend |
| `brax/spring/` | Impulse-based fast backend |
| `brax/envs/` | Environment definitions, registry, and wrappers |
| `brax/training/` | RL agents and shared training infrastructure |
| `brax/io/` | MJCF loading, JSON serialization, HTML/image rendering, PyTorch bridge |
| `brax/math.py` | Math utilities (quaternion ops, rotations) |
| `brax/kinematics.py` | Forward/inverse kinematic transforms |
| `brax/geometry/` | Collision geometry utilities |

**Subsystem relationship diagram:**

```mermaid
graph TD
    subgraph "Core Data Model"
        System["System"]
        State["State"]
        Transform["Transform"]
        Motion["Motion"]
    end

    subgraph "Physics Backends"
        MJX["brax/mjx"]
        GEN["brax/generalized"]
        POS["brax/positional"]
        SPR["brax/spring"]
    end

    subgraph "Environments (brax/envs)"
        BaseEnv["Env (abstract)"]
        PipelineEnv["PipelineEnv"]
        ConcreteEnvs["Ant, Humanoid, Hopper, ..."]
        Wrappers["VmapWrapper, EpisodeWrapper,\nAutoResetWrapper, EvalWrapper"]
        ExtWrappers["GymWrapper, VectorGymWrapper,\nDmEnvWrapper"]
    end

    subgraph "Training (brax/training)"
        Agents["PPO, SAC, ES, ARS, APG, BC"]
        Infra["acting, running_statistics,\nreplay_buffers, gradients"]
        Networks["MLP, FeedForwardNetwork,\nPPONetworks, SACNetworks"]
    end

    subgraph "I/O (brax/io)"
        MJCF["mjcf.py"]
        JSON["json.py"]
        HTML["html.py"]
        ImageIO["image.py"]
        Torch["torch.py"]
    end

    System --> MJX
    System --> GEN
    System --> POS
    System --> SPR
    MJX --> PipelineEnv
    GEN --> PipelineEnv
    POS --> PipelineEnv
    SPR --> PipelineEnv
    PipelineEnv --> ConcreteEnvs
    ConcreteEnvs --> Wrappers
    Wrappers --> ExtWrappers
    Wrappers --> Agents
    Agents --> Infra
    Agents --> Networks
    MJCF --> System
    State --> JSON
    JSON --> HTML
    State --> ImageIO
```

Sources: [README.md:27-45](), [brax/__init__.py]()

---

## Physics Pipelines

Brax provides four interchangeable physics backends. All share the same `pipeline_init` / `pipeline_step` API, allowing environments to switch backends at construction time. See pages [2](#2) and [2.2](#2.2) for full detail.

| Backend | Module | Method | Notes |
|---|---|---|---|
| MuJoCo XLA | `brax/mjx` | Full MuJoCo reimplementation in JAX | Highest fidelity |
| Generalized | `brax/generalized` | Generalized coordinates, Featherstone-style | High fidelity, differentiable |
| Positional | `brax/positional` | Position-Based Dynamics | Fast and stable |
| Spring | `brax/spring` | Impulse-based | Fastest, lowest fidelity |

Sources: [README.md:27-45]()

---

## Environments

The environment system is built around the abstract `Env` class in `brax/envs/base.py`, with `PipelineEnv` as the concrete base for physics-backed environments. Bundled environments include `Ant`, `Humanoid`, `HalfCheetah`, `Walker2d`, `Hopper`, `Swimmer`, `Reacher`, `Pusher`, `InvertedPendulum`, `InvertedDoublePendulum`, `HumanoidStandup`, `Acrobot`, and `Fast`.

Environments are created via the `create()` factory or `get_environment()` registry lookup. A standard wrapper composition chain is applied: `EpisodeWrapper` → `VmapWrapper` → `AutoResetWrapper`.

External API wrappers (`GymWrapper`, `VectorGymWrapper`, `DmEnvWrapper`) adapt Brax environments for use with standard RL libraries.

See pages [3](#3) through [3.4](#3.4) for full documentation.

---

## Training Algorithms

The `brax/training` package provides six RL algorithms, all sharing common infrastructure for acting, normalization, checkpointing, and device parallelism.

**Supported algorithms:**

| Algorithm | Module | Type | Key Characteristic |
|---|---|---|---|
| PPO | `brax/training/agents/ppo` | On-policy, actor-critic | `jax.pmap` multi-device, GAE |
| SAC | `brax/training/agents/sac` | Off-policy, actor-critic | Replay buffer, multi-host pmap |
| ES | `brax/training/agents/es` | Evolution strategy | Population perturbation |
| ARS | `brax/training/agents/ars` | Augmented random search | Top-k direction selection |
| APG | `brax/training/agents/apg` | Analytic policy gradients | Differentiable simulation |
| BC | `brax/training/agents/bc` | Behavior cloning / DAgger | Imitation from teacher policy |

All `train()` functions return `(make_policy, params, metrics)`. The `training/learner.py` CLI dispatches to each agent via the `--learner` flag.

**Agent dependency diagram (code entity view):**

```mermaid
graph TD
    learner["training/learner.py\nmain()"]

    learner --> PPOtrain["ppo/train.py\ntrain()"]
    learner --> SACtrain["sac/train.py\ntrain()"]
    learner --> EStrain["es/train.py\ntrain()"]
    learner --> ARStrain["ars/train.py\ntrain()"]
    learner --> APGtrain["apg/train.py\ntrain()"]

    PPOtrain --> PPOnets["ppo/networks.py\nPPONetworks"]
    PPOtrain --> PPOloss["ppo/losses.py\ncompute_ppo_loss()"]
    SACtrain --> SACnets["sac/networks.py\nSACNetworks"]
    SACtrain --> SACbuf["training/replay_buffers.py\nUniformSamplingQueue"]

    subgraph "Shared Infrastructure"
        acting["training/acting.py\nactor_step()\ngenerate_unroll()\nEvaluator"]
        stats["training/acme/running_statistics.py\ninit_state() / update() / normalize()"]
        grads["training/gradients.py\nloss_and_pgrad()"]
        basenet["training/networks.py\nMLP\nmake_policy_network()\nmake_value_network()"]
        dist["training/distribution.py\nNormalTanhDistribution"]
        ckpt["training/checkpoint.py\nsave() / load()"]
    end

    PPOtrain --> acting
    SACtrain --> acting
    EStrain --> acting
    ARStrain --> acting
    APGtrain --> acting

    PPOtrain --> stats
    SACtrain --> stats
    EStrain --> stats

    PPOnets --> basenet
    SACnets --> basenet
    PPOnets --> dist
    SACnets --> dist
    PPOtrain --> grads
    SACtrain --> grads

    PPOtrain --> ckpt
    SACtrain --> ckpt
```

See pages [4](#4) through [4.7](#4.7) for full documentation.

Sources: [README.md:20-26]()

---

## I/O and Visualization

The `brax/io` package handles:

- **MJCF loading** — `mjcf.py` parses MuJoCo XML files into `System` objects via `mjcf.load()` and `mjcf.loads()`. (Deprecated; users are directed to MJX directly.)
- **JSON serialization** — `json.py` serializes `System` and `State` lists for use by the visualizer.
- **HTML rendering** — `html.py` embeds zlib/base64-compressed JSON into an HTML page backed by a CDN-versioned `viewer.js`.
- **Image rendering** — `image.py` renders frames to PNG or GIF using the MuJoCo renderer and PIL.
- **PyTorch bridge** — `torch.py` provides zero-copy JAX ↔ PyTorch tensor conversion via DLPack.

See pages [5](#5) and [6](#6) for full documentation.

Sources: [brax/io/html.py:29-76]()

---

## Hardware Scalability

Brax achieves hardware scalability through two JAX mechanisms:

- **`jax.vmap`** — vectorizes environment steps across a batch of independent simulations on a single device. Applied by `VmapWrapper`.
- **`jax.pmap`** — distributes training across multiple devices (GPUs/TPUs). Used by PPO, SAC, APG, and the `pmap` training utilities in `brax/training/pmap.py`.

Training agents such as PPO use nested `jax.lax.scan` / `jax.pmap` loops to amortize JIT compilation overhead across many rollout steps. This design enables training runs that complete in seconds to minutes on modern accelerators.

Sources: [README.md:10-18]()

---

## Dependencies

Core runtime dependencies (from [pyproject.toml:32-54]()):

| Dependency | Role |
|---|---|
| `jax`, `jaxlib` | Array computation, XLA compilation |
| `flax` | Neural network parameter containers |
| `optax` | Gradient-based optimizers |
| `orbax-checkpoint` | Checkpoint save/load (≥ 0.11.22) |
| `mujoco`, `mujoco-mjx` | MuJoCo physics and MJX backend |
| `numpy`, `scipy` | Numerical utilities |
| `Pillow` | Image rendering output |
| `trimesh` | Mesh geometry processing |
| `etils` | Path abstraction (`epath`) |
| `flask`, `flask_cors` | Optional local HTTP visualizer server |
| `tensorboardX` | Training metrics logging |

---

## Citing Brax

```
@software{brax2021github,
  author = {C. Daniel Freeman and Erik Frey and Anton Raichuk and Sertan Girgin
            and Igor Mordatch and Olivier Bachem},
  title  = {Brax - A Differentiable Physics Engine for Large Scale Rigid Body Simulation},
  url    = {http://github.com/google/brax},
  version = {0.14.1},
  year   = {2021},
}
```

Sources: [README.md:98-109]()

---

