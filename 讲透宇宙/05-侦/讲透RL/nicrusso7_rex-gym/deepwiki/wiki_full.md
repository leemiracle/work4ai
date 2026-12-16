# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/intro.gif](images/intro.gif)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page introduces the `rex-gym` project: its goals, the robot platform, the learning approach, and a map of the repository's major subsystems. It is the entry point for the wiki.

- For installation and first-run instructions, see [Getting Started](#1.1).
- For a detailed breakdown of how the four layers connect, see [System Architecture](#1.2).

---

## What is Rex?

Rex is an open-source 3D-printed quadruped robot. The `rex-gym` repository contains everything needed to train locomotion and task-completion policies in simulation and deploy them to physical hardware — without additional manual tuning.

The core idea is **sim-to-real transfer**: policies learned entirely inside a PyBullet physics simulation are saved as TensorFlow checkpoints and then executed on the real robot via the companion [rexctl](https://github.com/nicrusso7/rexctl) application.

Sources: [README.md:1-18]()

---

## Project Goals

| Goal | Status |
|---|---|
| Static poses (IK) | ✅ |
| Gallop forward (IK + OL) | ✅ |
| Walk forward / backward (IK + OL) | ✅ |
| Turn on the spot (IK + OL) | ✅ |
| Stand up from floor (OL) | ✅ |
| Navigate uneven terrain | ✅ (hills, mounts, random heightfield) |
| Maze navigation | 🔲 |
| Grab / manipulate objects | 🔲 |
| Fall recovery | 🔲 |

Sources: [README.md:124-159]()

---

## Robot Platform

**Mark 1** is based on the [SpotMicro](https://www.thingiverse.com/thing:3445283) design by Deok-yeon Kim. It is a **12-joint robot** with three motors per leg:

| Motor | Joint role |
|---|---|
| Shoulder | Lateral hip abduction |
| Leg | Hip flexion/extension |
| Foot | Knee flexion/extension |

The simulation model is loaded into PyBullet from [rex_gym/util/pybullet_data/assets/urdf/rex.urdf](). Servo motor physics are implemented in `model/motor.py` (`MotorModel`). A robotic arm variant (`arm` mark) is also available, selectable via the `--mark` flag.

Sources: [README.md:71-101]()

---

## Learning Approach

Rex uses **Proximal Policy Optimization (PPO)** with a hybrid policy formula:

```
a(t, o) = a(t) + π(o)
```

- `a(t)` — the open-loop (user-specified or time-varying) signal component.
- `π(o)` — the learned feedback component, bounded by per-task limits.

This parameterization allows a spectrum of control styles:

| Mode | `a(t)` | `π(o)` bounds | Description |
|---|---|---|---|
| **Bezier / IK** | Gait-planner trajectory | tight (e.g. ±0.05–0.4) | Fully user-specified base + small learned correction |
| **Open Loop (OL)** | `0` or `sin(t)` | wider (e.g. ±0.3) | Learned from scratch or lightly guided |

The two modes are implemented as separate environment variants (e.g. `gallop_ik` vs `gallop_ol`) and are compared to evaluate policy quality.

Sources: [README.md:103-123]()

---

## Repository Structure

**Top-level directory map:**

| Directory / File | Role |
|---|---|
| `rex_gym/cli/` | CLI entry point (`entry_point.py`) |
| `rex_gym/playground/` | `Trainer`, `PolicyPlayer`, environment registry |
| `rex_gym/envs/` | `RexGymEnv` base class and six task environments |
| `rex_gym/model/` | `Rex`, `MotorModel`, `Kinematics`, `GaitPlanner`, `Terrain` |
| `rex_gym/agents/` | PPO algorithm, wrappers, configs, training loop |
| `rex_gym/policies/` | Pre-trained TensorFlow checkpoints |
| `rex_gym/util/pybullet_data/` | URDF files and simulation assets |

Sources: [setup.py:1-44](), [README.md:1-20]()

---

## Four-Layer Architecture

**Subsystem map (classes and files):**

```mermaid
graph TD
    subgraph "CLI Layer"
        cli["cli/entry_point.py\n─────────\ncli()"]
    end

    subgraph "Training / Execution Layer"
        trainer["playground/trainer.py\n─────────\nTrainer"]
        player["playground/policy_player.py\n─────────\nPolicyPlayer"]
        configs["agents/scripts/configs.py\n─────────\ndefault() / gallop_ik() / walk_ol() ..."]
        ppo["agents/ppo/\n─────────\nPPOAlgorithm / SimplePPOPolicy"]
        wrappers["agents/tools/wrappers.py\n─────────\nLimitDuration / RangeNormalize / ClipAction ..."]
    end

    subgraph "Gym Environment Layer"
        reg["playground/__init__.py\n─────────\ngym.register()"]
        base["envs/rex_gym_env.py\n─────────\nRexGymEnv"]
        envs["envs/gym/\n─────────\nRexReactiveEnv\nRexWalkEnv\nRexTurnEnv\nRexStandupEnv\nRexPosesEnv\nRexGoEnv"]
    end

    subgraph "Robot Model Layer"
        rex["model/rex.py\n─────────\nRex"]
        motor["model/motor.py\n─────────\nMotorModel"]
        kin["model/kinematics.py\n─────────\nKinematics"]
        gait["model/gait_planner.py\n─────────\nGaitPlanner"]
        terrain["model/terrain.py\n─────────\nTerrain"]
        urdf["util/pybullet_data/assets/urdf/rex.urdf"]
    end

    cli -->|"train"| trainer
    cli -->|"policy"| player
    trainer --> configs
    trainer --> ppo
    trainer --> wrappers
    player --> ppo

    trainer -->|"gym.make()"| reg
    player -->|"gym.make()"| reg
    reg --> envs
    envs -->|"extends"| base
    base --> rex
    rex --> motor
    rex --> urdf
    envs -->|"uses"| kin
    envs -->|"uses"| gait
    base --> terrain
```

Sources: [README.md:1-20](), [setup.py:30-33]()

---

## Environment Overview

Six task environments are provided, each extending `RexGymEnv`:

```mermaid
graph TD
    gymEnv["gym.Env"]
    base["RexGymEnv\nenvs/rex_gym_env.py"]
    gallop["RexReactiveEnv\ngallop_env.py\nTask: gallop to target_position"]
    walk["RexWalkEnv\nwalk_env.py\nTask: walk forward / backward"]
    turn["RexTurnEnv\nturn_env.py\nTask: turn to target_orient"]
    standup["RexStandupEnv\nstandup_env.py\nTask: stand up from rest_position"]
    poses["RexPosesEnv\nposes_env.py\nTask: assume static poses"]
    go["RexGoEnv\ngo_env.py\nTask: navigate to goal"]

    gymEnv --> base
    base --> gallop
    base --> walk
    base --> turn
    base --> standup
    base --> poses
    base --> go
```

| Environment class | `--env` ID | Modes | Goal signal |
|---|---|---|---|
| `RexReactiveEnv` | `gallop_ik` / `gallop_ol` | IK, OL | `target_position` |
| `RexWalkEnv` | `walk_ik` / `walk_ol` | IK, OL | `target_position` |
| `RexTurnEnv` | `turn_ik` / `turn_ol` | IK, OL | `target_orient` |
| `RexStandupEnv` | `standup_ol` | OL only | height = 0.21 m |
| `RexPosesEnv` | `poses_ik` | IK only | static pose queue |
| `RexGoEnv` | `go_ol` | OL | map goal position |

Sources: [README.md:185-270]()

---

## Training and Inference Flow

```mermaid
flowchart LR
    user(["User"])

    user -->|"rex-gym train\n--env gallop_ik\n--log-dir ./logs"| trainer["Trainer\nplayground/trainer.py"]
    user -->|"rex-gym policy\n--env gallop_ik"| player["PolicyPlayer\nplayground/policy_player.py"]

    trainer -->|"gym.make()"| batchEnv["N parallel RexGymEnv\n(default 20 agents)"]
    trainer -->|"writes"| ckpt["TF checkpoint\n--log-dir"]

    player -->|"loads"| savedCkpt["policies/walk/ol/\npolicies/gallop/ol/"]
    player -->|"gym.make()\nrender=True"| singleEnv["Single RexGymEnv"]

    batchEnv --> pybullet["PyBullet physics"]
    singleEnv --> pybullet

    ckpt -.->|"sim-to-real"| realRobot["Real Rex Robot\n(rexctl)"]
```

Sources: [README.md:53-69](), [README.md:291-307]()

---

## Key Dependencies

| Package | Version | Role |
|---|---|---|
| `tensorflow` | 1.15.5 | PPO training and inference |
| `tensorflow-probability` | 0.8 | Stochastic policy distributions |
| `gym` | 0.17.1 | Environment base class and registry |
| `pybullet` | 2.8.3 | Physics simulation |
| `numpy` | 1.17.3 | Numerical operations |
| `click` | latest | CLI framework |
| `ruamel.yaml` | latest | Config serialization |

The package is distributed as `rex_gym` on PyPI (version `0.2.7`) and installs the `rex-gym` console script pointing to `rex_gym.cli.entry_point:cli`.

Sources: [requirements.txt:1-7](), [setup.py:18-44]()

---

## Related Wiki Pages

| Topic | Page |
|---|---|
| Installation and first commands | [Getting Started](#1.1) |
| Four-layer architecture detail | [System Architecture](#1.2) |
| CLI flags and subcommands | [CLI Reference](#2) |
| All six gym environments | [Gym Environments](#3) |
| Rex, MotorModel, Kinematics, GaitPlanner | [Robot Model](#4) |
| PPO training pipeline | [Training System](#5) |

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page covers installation, dependency requirements, and the minimal CLI commands needed to run a pre-trained policy or launch a first training session. It does not cover the details of individual environments, the PPO training configuration, or the robot model internals — for those, see the [CLI Reference](#2), [Gym Environments](#3), [Training System](#5), and [Robot Model](#4) pages.

---

## Prerequisites

Rex-gym requires **Python 3.7**. The dependency set is tightly pinned. Using a virtual environment is strongly recommended.

```bash
conda create -n rex python=3.7 anaconda
conda activate rex
```

### Pinned Dependencies

All runtime dependencies are listed in [requirements.txt:1-7]().

| Package | Pinned Version | Role |
|---|---|---|
| `numpy` | 1.17.3 | Numerical operations |
| `pybullet` | 2.8.3 | Physics simulation |
| `gym` | 0.17.1 | OpenAI Gym base API |
| `tensorflow` | 1.15.5 | PPO training and inference |
| `tensorflow-probability` | 0.8 | Probability distributions for PPO |
| `ruamel.yaml` | latest | Config serialization |
| `click` | latest | CLI framework |

> **Note:** TensorFlow 1.15.5 is a hard requirement. The PPO agent (`agents/ppo/`) is built against the TF 1.x graph execution API and is not compatible with TF 2.x.

Sources: [requirements.txt:1-7]()

---

## Installation

### From PyPI

```bash
pip install rex_gym
```

### From Source

```bash
git clone https://github.com/nicrusso7/rex-gym
cd rex-gym
pip install .
```

The `setup.py` entry point registers the `rex-gym` console script pointing to `rex_gym.cli.entry_point:cli` [setup.py:30-33](). After installation, the `rex-gym` command is available in the active environment.

Sources: [setup.py:1-44](), [README.md:21-38]()

---

## Verifying the Installation

Run the following to confirm the CLI is available and display top-level help:

```bash
rex-gym --help
rex-gym train --help
rex-gym policy --help
```

---

## Running a Pre-trained Policy

The `policy` subcommand loads a saved TensorFlow checkpoint from `policies/` and runs inference against a single rendered simulation.

```bash
rex-gym policy --env ENV_NAME
```

**Pre-trained environment names:**

| `--env` value | Task |
|---|---|
| `gallop_ol` | Gallop forward (open-loop) |
| `gallop_ik` | Gallop forward (Bezier / IK) |
| `walk_ol` | Walk forward (open-loop) |
| `walk_ik` | Walk forward (Bezier / IK) |
| `turn_ol` | Turn on spot (open-loop) |
| `turn_ik` | Turn on spot (Bezier / IK) |
| `standup_ol` | Stand up from rest |
| `poses_ik` | Static poses |

The `--env` value selects both the Gym environment class and the checkpoint directory. Checkpoint resolution is handled by a lookup table in `cli/entry_point.py` (the `flag_mapper`). For the full mapping, see [CLI Reference](#2); for checkpoint format and network structure, see [Pre-trained Policies](#5.3).

**Control mode flags** can be appended to any command:

```bash
rex-gym policy --env gallop_ik   # uses Bezier/IK mode
rex-gym policy --env gallop_ol   # uses open-loop sinusoidal mode
```

Sources: [README.md:53-57]()

---

## Launching a Training Session

### Single-agent rendered session (playground mode)

Runs one agent with the PyBullet GUI visible. Useful for visually inspecting behavior during training.

```bash
rex-gym train --playground True --env ENV_NAME --log-dir /path/to/logs
```

### Batch training (parallel agents)

Runs the default number of parallel agents (25) without rendering. This is the standard training mode.

```bash
rex-gym train --env ENV_NAME --log-dir /path/to/logs
```

`--log-dir` is required for both modes. TensorFlow checkpoints and config files are written there by the `Trainer` class (`playground/trainer.py`).

### Controlling parallelism

```bash
rex-gym train --env walk_ol --log-dir ./logs --agents-number 10
```

The default agent count is set in `agents/scripts/configs.py` under the `default()` function (`num_agents = 20`). The `--agents-number` flag overrides it at runtime. For full PPO configuration details, see [PPO Configuration](#5.2).

Sources: [README.md:59-69](), [README.md:291-307]()

---

## Control Flow: From CLI to Simulation

**Policy playback data flow:**

```mermaid
flowchart TD
    user["User"]
    cli["rex-gym policy --env walk_ol\ncli/entry_point.py"]
    player["PolicyPlayer\nplayground/policy_player.py"]
    ckpt["TF checkpoint\npolicies/walk/ol/"]
    ppo["SimplePPOPolicy\nagents/ppo/simple_ppo_agent.py"]
    env["RexWalkEnv\nenvs/gym/walk_env.py"]
    rex["Rex\nmodel/rex.py"]
    bullet["PyBullet physics"]

    user --> cli --> player
    player --> ckpt
    ckpt --> ppo
    ppo -->|"get_action(obs)"| env
    env -->|"observation, reward, done"| ppo
    env --> rex --> bullet
    bullet -->|"joint states"| rex
```

**Training data flow:**

```mermaid
flowchart TD
    user["User"]
    cli["rex-gym train --env walk_ol --log-dir ./logs\ncli/entry_point.py"]
    trainer["Trainer\nplayground/trainer.py"]
    configs["load config\nagents/scripts/configs.py"]
    wrappers["LimitDuration + RangeNormalize + ClipAction\nagents/tools/wrappers.py"]
    batch["N x ExternalProcess envs\nagents/tools/wrappers.py"]
    ppo["PPO\nagents/ppo/"]
    loop["training loop\nagents/tools/loop.py"]
    logdir["checkpoint\n--log-dir"]

    user --> cli --> trainer
    trainer --> configs
    trainer --> batch
    batch --> wrappers
    wrappers --> ppo
    ppo --> loop
    loop -->|"episodes"| batch
    loop --> logdir
```

Sources: [README.md:40-69](), [setup.py:30-33]()

---

## Optional: Terrain Selection

Any `train` or `policy` command accepts `--terrain` to override the default flat plane:

| `--terrain` value | Description |
|---|---|
| `plane` | Flat surface (default) |
| `random` | Randomized heightfield, regenerated each reset |
| `hills` | Continuous uneven terrain |
| `mounts` | Larger-scale elevation changes |
| `maze` | Walled maze structure |

```bash
rex-gym train --env walk_ol --log-dir ./logs --terrain hills
```

Terrain generation is handled by the `Terrain` class in `model/terrain.py`. For implementation details, see [Terrain Generation](#4.5).

Sources: [README.md:161-183]()

---

## Optional: Robot Model Variant

Rex supports two model variants controlled by `--mark`:

| `--mark` value | Description |
|---|---|
| `1` (default) | Base quadruped model (`rex.urdf`) |
| `2` | Quadruped with Poppy Ergo Jr robotic arm |

```bash
rex-gym policy --env gallop_ol --mark 1
```

For URDF details, see [URDF and Simulation Assets](#4.6).

Sources: [README.md:95-101]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rex_gym/cli/entry_point.py](rex_gym/cli/entry_point.py)
- [rex_gym/playground/__init__.py](rex_gym/playground/__init__.py)
- [rex_gym/playground/policy_player.py](rex_gym/playground/policy_player.py)
- [rex_gym/playground/trainer.py](rex_gym/playground/trainer.py)

</details>



This page describes the four-layer architecture of rex-gym, how each layer connects to the others, and the path from a trained checkpoint to physical hardware. It covers the static structure of the codebase — what the major components are and how they are composed. For details about individual subsystems, see the dedicated pages: [CLI Reference](#2), [Gym Environments](#3), [Robot Model](#4), and [Training System](#5).

---

## Layers at a Glance

The codebase is organized into four layers that form a strict top-down dependency chain.

| Layer | Purpose | Key Files |
|---|---|---|
| **CLI** | User entry point; parses commands and flags | `rex_gym/cli/entry_point.py` |
| **Training & Execution** | Runs PPO training or plays a saved policy | `rex_gym/playground/trainer.py`, `rex_gym/playground/policy_player.py` |
| **Gym Environments** | Six OpenAI Gym environments defining tasks, observations, and rewards | `rex_gym/envs/rex_gym_env.py`, `rex_gym/envs/gym/` |
| **Robot Model** | Simulated robot and physics: kinematics, gait, motors, terrain | `rex_gym/model/rex.py`, `rex_gym/model/motor.py`, `rex_gym/model/kinematics.py`, `rex_gym/model/gait_planner.py`, `rex_gym/model/terrain.py` |

---

## Layer Dependency Diagram

The following diagram maps the major components to their source files and shows how data flows downward through the layers.

**Diagram: Four-Layer Dependency Chain**

```mermaid
graph TD
    subgraph L1 ["Layer 1: CLI"]
        cli["cli\nentry_point.py"]
    end

    subgraph L2 ["Layer 2: Training & Execution"]
        trainer["Trainer\ntrainer.py"]
        player["PolicyPlayer\npolicy_player.py"]
        configs["configs.py"]
        ppo["PPO\nagents/ppo/"]
        wrappers["wrappers.py"]
        ckpt["Saved Checkpoints\npolicies/"]
    end

    subgraph L3 ["Layer 3: Gym Environments"]
        reg["playground/__init__.py\n(registry)"]
        base["RexGymEnv\nrex_gym_env.py"]
        envs["RexReactiveEnv / RexWalkEnv\nRexTurnEnv / RexStandupEnv\nRexPosesEnv / RexGoEnv"]
    end

    subgraph L4 ["Layer 4: Robot Model"]
        rex["Rex\nrex.py"]
        motor["MotorModel\nmotor.py"]
        kin["Kinematics\nkinematics.py"]
        gait["GaitPlanner\ngait_planner.py"]
        terrain["Terrain\nterrain.py"]
        urdf["rex.urdf\nutil/pybullet_data/"]
        pybullet["PyBullet\n(physics engine)"]
    end

    cli -->|"train"| trainer
    cli -->|"policy"| player
    trainer --> configs
    trainer --> wrappers
    trainer --> ppo
    player --> ckpt
    player --> ppo

    trainer -->|"gym.make()"| reg
    player -->|"gym.make()"| reg
    reg --> envs
    envs -->|"extends"| base

    base --> rex
    base --> terrain
    rex --> motor
    rex --> urdf
    urdf -->|"loaded into"| pybullet
    envs -->|"uses"| kin
    envs -->|"uses"| gait
    gait --> kin
```

Sources: [rex_gym/cli/entry_point.py:1-91](), [rex_gym/playground/trainer.py:1-139](), [rex_gym/playground/policy_player.py:1-52](), [rex_gym/playground/__init__.py:1-57]()

---

## Layer 1: CLI

The CLI is defined in [rex_gym/cli/entry_point.py]() using the `click` library. It exposes two subcommands:

- **`policy`** — runs a pre-trained agent via `PolicyPlayer`
- **`train`** — starts a training session via `Trainer`

Both commands share a common argument parser, `_parse_input`, which resolves terrain type, robot mark variant, and signal type (`ik` or `ol`) before handing control to the appropriate layer-2 component. The CLI does not import `PolicyPlayer` or `Trainer` at module load time; both are imported locally inside the command handlers to avoid triggering PyBullet initialization on every invocation [rex_gym/cli/entry_point.py:26-27]().

The `--env` flag accepts a string ID looked up in `flag_mapper.ENV_ID_TO_ENV_NAMES`. The `--signal-type` flags `--open-loop` (`-ol`) and `--inverse-kinematics` (`-ik`) are mutually exclusive; if neither is specified the default for that environment is used from `flag_mapper.DEFAULT_SIGNAL` [rex_gym/cli/entry_point.py:85-90]().

Sources: [rex_gym/cli/entry_point.py:1-91]()

---

## Layer 2: Training & Execution

This layer has two distinct paths with different data flows:

### Training Path (`Trainer`)

`Trainer.start_training()` in [rex_gym/playground/trainer.py:128-138]() orchestrates the full PPO training loop:

1. Loads a task config from `agents/scripts/configs.py` by constructing the config name from the env ID and signal type (e.g. `gallop_ik`).
2. Builds N parallel environment instances (default 20–25), each wrapped with `LimitDuration`, `RangeNormalize`, `ClipAction`, and `ConvertTo32Bit` from `wrappers.py`.
3. Constructs a TensorFlow graph on `cpu:0`.
4. Runs a `Loop` object with alternating `train` and `eval` phases, writing checkpoints to `--log-dir`.

When `--playground True` is set, `num_agents` is forced to 1 and `render=True` is passed to the environment [rex_gym/playground/trainer.py:110-112]().

### Inference Path (`PolicyPlayer`)

`PolicyPlayer.play()` in [rex_gym/playground/policy_player.py:21-51]() loads a saved checkpoint:

1. Resolves the checkpoint path via `flag_mapper.ENV_ID_TO_POLICY`.
2. Loads the serialized config from that directory with `utility.load_config`.
3. Instantiates a single environment with `render=True`.
4. Runs a `SimplePPOPolicy` agent in a loop: calls `get_action([observation])`, steps the environment, and repeats until `done`.

**Diagram: Training vs. Inference Data Flow**

```mermaid
flowchart LR
    subgraph training ["Training Path"]
        T1["Trainer.start_training()"]
        T2["configs.py\nload config"]
        T3["N x gym.make()\nwrapped envs"]
        T4["PPO TF graph\ncpu:0"]
        T5["Loop\ntrain_phase / eval_phase"]
        T6["Checkpoint\n--log-dir"]
        T1 --> T2 --> T3 --> T4 --> T5 --> T6
        T5 -->|"rollouts"| T3
    end

    subgraph inference ["Inference Path"]
        P1["PolicyPlayer.play()"]
        P2["flag_mapper\nENV_ID_TO_POLICY"]
        P3["utility.load_config()"]
        P4["SimplePPOPolicy\nsimple_ppo_agent.py"]
        P5["single gym.make()\nrender=True"]
        P1 --> P2 --> P3 --> P4
        P4 -->|"get_action(obs)"| P5
        P5 -->|"obs, reward, done"| P4
    end
```

Sources: [rex_gym/playground/trainer.py:89-138](), [rex_gym/playground/policy_player.py:21-51]()

---

## Layer 3: Gym Environments

### Registry

All six environments are registered with the OpenAI Gym registry in [rex_gym/playground/__init__.py]() using a guard against duplicate registration [rex_gym/playground/__init__.py:5-9](). The registry entries are:

| Gym ID | Entry Point Class | `max_episode_steps` |
|---|---|---|
| `RexGalloping-v0` | `RexReactiveEnv` (`gallop_env.py`) | 1000 |
| `RexWalk-v0` | `RexWalkEnv` (`walk_env.py`) | 2500 |
| `RexTurn-v0` | `RexTurnEnv` (`turn_env.py`) | 1000 |
| `RexStandup-v0` | `RexStandupEnv` (`standup_env.py`) | 400 |
| `RexGo-v0` | `RexGoEnv` (`go_env.py`) | 1000 |
| `RexPoses-v0` | `RexPosesEnv` (`poses_env.py`) | 400 |

Sources: [rex_gym/playground/__init__.py:17-57]()

### Class Hierarchy

All environments inherit from `RexGymEnv` (`rex_gym_env.py`), which itself inherits from `gym.Env`. The base class implements the physics loop, observation space, action space, motor control dispatch, terrain loading, and environment randomization. Each task-specific subclass implements `_reward`, `_termination`, and `_transform_action_to_motor_command`.

**Diagram: Environment Class Hierarchy and Control Mode Support**

```mermaid
graph TD
    gymEnv["gym.Env\n(OpenAI Gym)"]
    base["RexGymEnv\nenvs/rex_gym_env.py"]

    gallop["RexReactiveEnv\ngallop_env.py\nIK + OL"]
    walk["RexWalkEnv\nwalk_env.py\nIK + OL"]
    turn["RexTurnEnv\nturn_env.py\nIK + OL"]
    standup["RexStandupEnv\nstandup_env.py\nOL only"]
    poses["RexPosesEnv\nposes_env.py\nIK only"]
    go["RexGoEnv\ngo_env.py\nOL only"]

    gymEnv --> base
    base --> gallop
    base --> walk
    base --> turn
    base --> standup
    base --> poses
    base --> go
```

Sources: [rex_gym/playground/__init__.py:17-57]()

For detailed documentation on each environment, see [Gym Environments](#3). For control mode details, see [Control Modes: IK and Open Loop](#3.3).

---

## Layer 4: Robot Model

The model layer is owned entirely by the running environment. `RexGymEnv` constructs a `Rex` instance and a `Terrain` instance and holds a `BulletClient` handle for all PyBullet calls. The locomotion environments additionally instantiate `GaitPlanner` and `Kinematics`.

**Diagram: Model Layer Component Ownership**

```mermaid
graph LR
    env["RexGymEnv\nrex_gym_env.py"]

    subgraph owned ["Owned by RexGymEnv"]
        bc["BulletClient\n(pybullet wrapper)"]
        terrain["Terrain\nterrain.py"]
        rex["Rex\nrex.py"]
    end

    subgraph rexInternals ["Inside Rex"]
        motor["MotorModel\nmotor.py"]
        urdf["rex.urdf\nutil/pybullet_data/"]
    end

    subgraph locomotionEnvs ["Per-locomotion-env"]
        gait["GaitPlanner\ngait_planner.py"]
        kin["Kinematics\nkinematics.py"]
    end

    env --> bc
    env --> terrain
    env --> rex
    rex --> motor
    rex --> urdf
    bc --> pybullet["PyBullet"]
    urdf -->|"loaded into"| pybullet

    gait -->|"4x3 foot frames"| kin
    kin -->|"12 joint angles"| rex
```

Sources: [README.md:84-91]()

The five model components and their responsibilities:

| Component | File | Role |
|---|---|---|
| `Rex` | `model/rex.py` | Owns the simulated robot; calls `Step`, `ApplyAction`, `ReceiveObservation`, `Reset` |
| `MotorModel` | `model/motor.py` | DC motor physics; converts desired angles to torques via PD control |
| `Kinematics` | `model/kinematics.py` | Closed-form 3-DOF IK solver; `solve()` produces 12 joint angles from 4 foot positions |
| `GaitPlanner` | `model/gait_planner.py` | Bezier swing + linear stance; `loop()` produces 4×3 foot-position frames per timestep |
| `Terrain` | `model/terrain.py` | Loads and regenerates the simulation floor (plane, hills, mounts, maze, random heightfield) |

For detailed documentation on each model component, see [Robot Model](#4).

---

## Sim-to-Real Transfer

Trained policies are stored as TensorFlow checkpoints in the `policies/` directory (e.g., `policies/walk/ol/`, `policies/gallop/ol/`). The checkpoint format includes the policy network weights, value head, observation/reward normalization state, and RNN memory variables.

The transfer path is:

```
Training loop  →  TF checkpoint in --log-dir
                        ↓
               PolicyPlayer verifies on simulation
                        ↓
               Checkpoint deployed to real hardware
                        ↓
               rexctl (https://github.com/nicrusso7/rexctl)
               reads checkpoint and drives real servos
```

`PolicyPlayer` provides the simulation-side verification step: it loads a checkpoint from `policies/` or a user-supplied `--log-dir`, runs the policy in a rendered PyBullet session, and confirms that the agent behavior matches expectations before physical deployment [rex_gym/playground/policy_player.py:21-51]().

The `rexctl` repository is a separate CLI application that bootstraps and controls the physical Rex hardware using the same checkpoint format produced by rex-gym training. No additional manual tuning of the policy is expected between simulation and hardware — the sim-to-real gap is addressed during training through environment randomization and terrain variation.

Sources: [README.md:1-18](), [rex_gym/playground/policy_player.py:21-51]()

---

## End-to-End Request Flow

The following diagram traces a complete path from a CLI invocation through to a PyBullet physics step, covering both training and policy-play flows.

**Diagram: End-to-End Data Flow — CLI to PyBullet**

```mermaid
sequenceDiagram
    participant U as "User"
    participant CLI as "entry_point.py"
    participant T as "Trainer / PolicyPlayer"
    participant Reg as "playground/__init__.py"
    participant Env as "RexGymEnv subclass"
    participant Rex as "Rex (rex.py)"
    participant PB as "PyBullet"

    U->>CLI: "rex-gym train/policy --env gallop"
    CLI->>CLI: "_parse_input() → args, signal_type"
    CLI->>T: "Trainer(env_id, args, ...).start_training()\nor PolicyPlayer(env_id, args).play()"
    T->>Reg: "gym.make('RexGalloping-v0', **args)"
    Reg->>Env: "RexReactiveEnv.__init__()"
    Env->>Rex: "Rex(pybullet_client, ...)"
    Rex->>PB: "loadURDF('rex.urdf')"
    loop "Each timestep"
        T->>Env: "env.step(action)"
        Env->>Rex: "Rex.Step(action)"
        Rex->>PB: "setJointMotorControl2()"
        PB->>Rex: "getJointStates()"
        Rex->>Env: "observation, reward, done"
        Env->>T: "observation, reward, done"
    end
```

Sources: [rex_gym/cli/entry_point.py:25-54](), [rex_gym/playground/trainer.py:31-53](), [rex_gym/playground/policy_player.py:21-51](), [rex_gym/playground/__init__.py:17-57]()

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rex_gym/cli/entry_point.py](rex_gym/cli/entry_point.py)
- [rex_gym/playground/policy_player.py](rex_gym/playground/policy_player.py)
- [rex_gym/playground/trainer.py](rex_gym/playground/trainer.py)

</details>



This page documents all `rex-gym` CLI commands, their flags, and how those flags map to internal configuration. It covers the two subcommands (`train` and `policy`), every accepted flag, and the `flag_mapper` lookup tables that link environment IDs to config names, policy checkpoint paths, and default signal types.

For an explanation of the IK vs. open-loop control modes, see [Control Modes: IK and Open Loop](#3.3). For details on how the `Trainer` and `PolicyPlayer` consume the parsed flags, see [Trainer](#5.1) and [Pre-trained Policies](#5.3).

---

## Entry Point

The CLI is implemented with [Click](https://click.palletsprojects.com/) in [rex_gym/cli/entry_point.py]() and registered as the `rex-gym` console script via the package's `setup.py`. The top-level group is the `cli()` function at [rex_gym/cli/entry_point.py:7-9]().

```
rex-gym --help
rex-gym COMMAND --help
```

**Command group structure:**

```mermaid
graph TD
    cligroup["rex-gym (cli group)\ncli/entry_point.py:cli()"]
    policy["policy subcommand\nentry_point.py:policy()"]
    train["train subcommand\nentry_point.py:train()"]
    cligroup --> policy
    cligroup --> train
```

Sources: [rex_gym/cli/entry_point.py:7-9]()

---

## `policy` — Run a Pre-trained Agent

Loads a saved TensorFlow checkpoint and runs a single episode in the PyBullet visualizer.

```
rex-gym policy --env ENV_NAME [OPTIONS]
```

### Flags

| Flag | Short | Type | Required | Default | Description |
|---|---|---|---|---|---|
| `--env` | `-e` | choice | **yes** | — | Environment ID (see [Environment IDs](#environment-ids)) |
| `--arg` | `-a` | `(str, float)` | no | — | Numeric env parameter (repeatable) |
| `--flag` | `-f` | `(str, bool)` | no | — | Boolean env parameter (repeatable) |
| `--open-loop` | `-ol` | flag | no | `False` | Force open-loop signal type |
| `--inverse-kinematics` | `-ik` | flag | no | `False` | Force IK signal type |
| `--terrain` | `-t` | choice | no | `plane` | Terrain type (see [Terrain Types](#terrain-types)) |
| `--mark` | `-m` | choice | no | `base` | Rex robot model variant |

### Behavior

[rex_gym/cli/entry_point.py:25-31]() parses the input flags via `_parse_input()`, then constructs a `PolicyPlayer(env, args, signal_type)` and calls `.play()`. `PolicyPlayer` is imported locally inside the function body to avoid loading PyBullet at import time.

The `signal_type` determines which checkpoint is loaded. If neither `-ol` nor `-ik` is passed, `PolicyPlayer` falls back to `flag_mapper.DEFAULT_SIGNAL[env_id]` [rex_gym/playground/policy_player.py:24-25]().

Sources: [rex_gym/cli/entry_point.py:12-31](), [rex_gym/playground/policy_player.py:21-51]()

---

## `train` — Start a Training Session

Starts a PPO training session — either a single rendered "playground" session or a full batch session with multiple parallel environments.

```
rex-gym train --env ENV_NAME --log-dir LOG_DIR [OPTIONS]
```

### Flags

| Flag | Short | Type | Required | Default | Description |
|---|---|---|---|---|---|
| `--env` | `-e` | choice | **yes** | — | Environment ID (see [Environment IDs](#environment-ids)) |
| `--log-dir` | `-log`, `-l` | path | **yes** | — | Directory where checkpoints and summaries are written |
| `--arg` | `-a` | `(str, float)` | no | — | Numeric env parameter (repeatable) |
| `--flag` | `-f` | `(str, bool)` | no | — | Boolean env parameter (repeatable) |
| `--playground` | `-p` | bool | no | `False` | Run 1 agent with rendering enabled |
| `--agents-number` | `-n` | int | no | `None` | Override the number of parallel agents (default from config is 20) |
| `--open-loop` | `-ol` | flag | no | `False` | Force open-loop signal type |
| `--inverse-kinematics` | `-ik` | flag | no | `False` | Force IK signal type |
| `--terrain` | `-t` | choice | no | `plane` | Terrain type (see [Terrain Types](#terrain-types)) |
| `--mark` | `-m` | choice | no | `base` | Rex robot model variant |

### Behavior

[rex_gym/cli/entry_point.py:48-54]() calls `_parse_input()` then constructs `Trainer(env, args, playground, log_dir, agents_number, signal_type)` and calls `.start_training()`. The `Trainer` is imported locally to avoid PyBullet loading at CLI startup.

`--playground True` sets `agents=1` and `render=True` inside the `Trainer`. Without it, the number of agents comes from `--agents-number` or, if that is `None`, from the per-task PPO config (default 20).

Log directories are created as `LOG_DIR/TIMESTAMP-ENV_SIGNAL/`, e.g. `./logs/20240101T120000-walk_ol/`. See [rex_gym/playground/trainer.py:131-132]().

### Batch vs. Playground Mode

| Mode | `--playground` | Agents | Render |
|---|---|---|---|
| Batch training | `False` (default) | `--agents-number` or config default | No |
| Playground (single) | `True` | 1 | Yes |

Sources: [rex_gym/cli/entry_point.py:34-54](), [rex_gym/playground/trainer.py:128-138]()

---

## Argument Parsing Pipeline

All shared parsing lives in helper functions at [rex_gym/cli/entry_point.py:57-90]().

**Diagram: `_parse_input` decomposition**

```mermaid
flowchart TD
    raw["CLI raw input\n(arg, flag, terrain, mark, open_loop, inverse_kinematics)"]
    parse_input["_parse_input()\nentry_point.py:57-63"]
    parse_args["_parse_args(arg + flag)\n→ dict of k/v pairs"]
    parse_terrain["_parse_terrain(terrain)\n→ terrain_type, terrain_id"]
    parse_mark["_parse_mark(mark)\n→ mark key/value"]
    parse_signal["_parse_signal_type(open_loop, ik)\n→ 'ol' | 'ik' | None"]
    merged["args dict\n(passed to gym.make / Trainer / PolicyPlayer)"]
    signal["signal_type str\n(or None → resolved via DEFAULT_SIGNAL)"]

    raw --> parse_input
    parse_input --> parse_args --> merged
    parse_input --> parse_terrain --> merged
    parse_input --> parse_mark --> merged
    parse_input --> parse_signal --> signal
```

- `_parse_args` [rex_gym/cli/entry_point.py:78-82]() converts the repeatable `--arg` and `--flag` tuples into a flat dict.
- `_parse_terrain` [rex_gym/cli/entry_point.py:70-76]() looks up `flag_mapper.TERRAIN_TYPE[terrain_id]` and returns both the numeric type and the string ID.
- `_parse_mark` [rex_gym/cli/entry_point.py:66-67]() passes the mark string directly into the args dict.
- `_parse_signal_type` [rex_gym/cli/entry_point.py:85-90]() returns `'ol'` if `--open-loop` is set, `'ik'` if `--inverse-kinematics` is set, and `None` otherwise. When `None`, both `Trainer` and `PolicyPlayer` fall back to `flag_mapper.DEFAULT_SIGNAL[env_id]`.

Sources: [rex_gym/cli/entry_point.py:57-90](), [rex_gym/playground/trainer.py:25-29](), [rex_gym/playground/policy_player.py:22-26]()

---

## Environment IDs

The `--env` choice list is generated dynamically from `flag_mapper.ENV_ID_TO_ENV_NAMES.keys()` [rex_gym/cli/entry_point.py:14]().

The full environment key used internally (for config lookup and checkpoint path resolution) is `{env_id}_{signal_type}`, e.g. `gallop_ol` or `walk_ik`.

| `--env` value | Available signal types | Notes |
|---|---|---|
| `gallop` | `ik`, `ol` | Gallop forward to target position |
| `walk` | `ik`, `ol` | Walk forward/backward to target position |
| `turn` | `ik`, `ol` | Turn on spot to target orientation |
| `standup` | `ol` | Stand up from rest position |
| `poses` | `ik` | Assume static poses |
| `go` | `ol` | Navigate to goal |

Sources: [rex_gym/cli/entry_point.py:13-14](), [rex_gym/playground/trainer.py:25-29](), [rex_gym/playground/policy_player.py:22-27]()

---

## `flag_mapper` Lookup Tables

`rex_gym/util/flag_mapper.py` is the central registry that the CLI and playground layer query. Three tables are relevant to CLI behavior:

**Diagram: flag_mapper usage by CLI components**

```mermaid
graph LR
    ep["entry_point.py\n(CLI)"]
    trainer["trainer.py\nTrainer"]
    player["policy_player.py\nPolicyPlayer"]
    fm["flag_mapper.py"]

    ENV_ID_TO_ENV_NAMES["ENV_ID_TO_ENV_NAMES\n→ valid --env choices"]
    TERRAIN_TYPE["TERRAIN_TYPE\n→ terrain_id → terrain numeric type"]
    DEFAULT_SIGNAL["DEFAULT_SIGNAL\n→ env_id → 'ol' | 'ik'"]
    ENV_ID_TO_POLICY["ENV_ID_TO_POLICY\n→ policy_id → (path, checkpoint)"]

    ep -->|"keys()"| ENV_ID_TO_ENV_NAMES
    ep -->|"keys()"| TERRAIN_TYPE
    ep --> fm

    trainer -->|"DEFAULT_SIGNAL[env_id]"| fm
    player -->|"DEFAULT_SIGNAL[env_id]"| fm
    player -->|"ENV_ID_TO_POLICY[policy_id]"| fm

    fm --> ENV_ID_TO_ENV_NAMES
    fm --> TERRAIN_TYPE
    fm --> DEFAULT_SIGNAL
    fm --> ENV_ID_TO_POLICY
```

| Table | Key | Value | Used by |
|---|---|---|---|
| `ENV_ID_TO_ENV_NAMES` | `env_id` (e.g. `gallop`) | human-readable name | CLI `--env` choices |
| `TERRAIN_TYPE` | terrain string (e.g. `hills`) | numeric terrain type constant | `_parse_terrain()` |
| `DEFAULT_SIGNAL` | `env_id` (e.g. `walk`) | `'ol'` or `'ik'` | `Trainer.__init__`, `PolicyPlayer.play` |
| `ENV_ID_TO_POLICY` | `policy_id` (e.g. `gallop_ol`) | `[relative_path, checkpoint_name]` | `PolicyPlayer.play` |

When `--open-loop` or `--inverse-kinematics` is not specified, `DEFAULT_SIGNAL` provides the fallback so the system always resolves to a concrete config function name (e.g. `configs.walk_ol`).

Sources: [rex_gym/playground/trainer.py:28-29](), [rex_gym/playground/policy_player.py:24-34](), [rex_gym/cli/entry_point.py:13-14, 20]()

---

## Terrain Types

The `--terrain` flag choices are drawn from `flag_mapper.TERRAIN_TYPE.keys()` [rex_gym/cli/entry_point.py:20]().

| `--terrain` value | Description |
|---|---|
| `plane` | Flat ground (default) |
| `random` | Random heightfield, regenerated at every reset |
| `hills` | Continuous uneven terrain |
| `mounts` | Steeper uneven terrain |
| `maze` | Walled maze layout |

Terrain selection is passed into the environment as `terrain_type` and `terrain_id` keys in the `args` dict. See [Terrain Generation](#4.5) for how the `Terrain` class consumes these values.

Sources: [rex_gym/cli/entry_point.py:19-21, 70-76]()

---

## `--mark` Flag

The `--mark` flag selects the Rex robot model variant. Valid values come from `mark_constants.MARK_LIST` [rex_gym/cli/entry_point.py:22-24]().

| Value | Description |
|---|---|
| `base` | Standard Rex quadruped (default) |
| `arm` | Rex with Poppy Ergo Jr robotic arm mounted on top |

The mark value is forwarded into `gym.make()` as the `mark` key inside the `args` dict.

Sources: [rex_gym/cli/entry_point.py:21-24, 66-67]()

---

## End-to-End Flag Flow

The following diagram traces a complete `train` invocation from CLI flags to the `Trainer` constructor.

**Diagram: `rex-gym train` flag flow to Trainer**

```mermaid
sequenceDiagram
    participant "User" as user
    participant "train() entry_point.py:48" as cmd
    participant "_parse_input() :57" as pi
    participant "flag_mapper" as fm
    participant "Trainer.__init__ trainer.py:19" as tr

    user->>cmd: "rex-gym train --env walk -ol --terrain hills --log-dir ./logs -n 10"
    cmd->>pi: "arg=(), flag=(), terrain='hills', mark='base', open_loop=True, ik=False"
    pi->>fm: "TERRAIN_TYPE['hills']"
    fm-->>pi: "terrain_type constant"
    pi-->>cmd: "args={terrain_type, terrain_id, mark}, signal_type='ol'"
    cmd->>tr: "Trainer('walk', args, False, './logs', 10, 'ol')"
    tr->>fm: "DEFAULT_SIGNAL['walk'] (not used, signal_type already set)"
    tr-->>tr: "self.env_id = 'walk_ol'"
```

Sources: [rex_gym/cli/entry_point.py:48-54](), [rex_gym/playground/trainer.py:19-29]()

---

# Page: Gym Environments

# Gym Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rex_gym/envs/rex_gym_env.py](rex_gym/envs/rex_gym_env.py)
- [rex_gym/playground/__init__.py](rex_gym/playground/__init__.py)

</details>



This page provides an orientation to the six OpenAI Gym environments included in rex-gym, their shared design patterns, and how the base class relates to each task-specific subclass. It covers the structure common to all environments — registration, observation/action spaces, the episode lifecycle, and control mode selection.

For detailed documentation of each individual environment, see pages [3.4](#3.4) through [3.8](#3.8). For the training system that consumes these environments, see [Training System](#5). For the robot model components that the environments drive, see [Robot Model](#4).

---

## Environment Overview

Rex-gym provides six environments, each targeting a distinct locomotion or manipulation task. All are registered as standard OpenAI Gym environments and share a common base class, `RexGymEnv`, defined in [rex_gym/envs/rex_gym_env.py]().

| Gym ID | Class | File | Task | Max Steps | Reward Threshold |
|---|---|---|---|---|---|
| `RexGalloping-v0` | `RexReactiveEnv` | `envs/gym/gallop_env.py` | Gallop to target position | 1000 | 5.0 |
| `RexWalk-v0` | `RexWalkEnv` | `envs/gym/walk_env.py` | Walk to target position | 2500 | 5.0 |
| `RexTurn-v0` | `RexTurnEnv` | `envs/gym/turn_env.py` | Turn to target orientation | 1000 | 5.0 |
| `RexStandup-v0` | `RexStandupEnv` | `envs/gym/standup_env.py` | Stand up from rest position | 400 | 5.0 |
| `RexGo-v0` | `RexGoEnv` | `envs/gym/go_env.py` | Navigate to a goal | 1000 | 5.0 |
| `RexPoses-v0` | `RexPosesEnv` | `envs/gym/poses_env.py` | Assume static poses | 400 | 5.0 |

Sources: [rex_gym/playground/__init__.py:17-57]()

---

## Class Hierarchy

All task environments extend `RexGymEnv`, which itself extends `gym.Env`. The base class handles the physics loop, motor control, terrain, and reward bookkeeping. Subclasses override `_transform_action_to_motor_command`, `_reward`, and `_termination` to implement task-specific behavior.

**Environment Class Hierarchy**

```mermaid
graph TD
    gymenv["gym.Env"]
    base["RexGymEnv\nrex_gym/envs/rex_gym_env.py"]
    gallop["RexReactiveEnv\nenvs/gym/gallop_env.py"]
    walk["RexWalkEnv\nenvs/gym/walk_env.py"]
    turn["RexTurnEnv\nenvs/gym/turn_env.py"]
    standup["RexStandupEnv\nenvs/gym/standup_env.py"]
    go["RexGoEnv\nenvs/gym/go_env.py"]
    poses["RexPosesEnv\nenvs/gym/poses_env.py"]

    gymenv --> base
    base --> gallop
    base --> walk
    base --> turn
    base --> standup
    base --> go
    base --> poses
```

Sources: [rex_gym/envs/rex_gym_env.py:40-50](), [rex_gym/playground/__init__.py:17-57]()

---

## Environment Registration

All six environments are registered in [rex_gym/playground/__init__.py:1-57]() using a guard that prevents duplicate registration:

```python
def register(id, *args, **kvargs):
    if id in registry.env_specs:
        return
    else:
        return gym.envs.registration.register(id, *args, **kvargs)
```

Each call specifies an `entry_point` string (module path and class name), `max_episode_steps`, and `reward_threshold`. The gym's lazy loading system resolves the entry point only when `gym.make()` is called.

For full details on registration mechanics, see [Environment Registration](#3.1).

Sources: [rex_gym/playground/__init__.py:5-57]()

---

## Base Environment: `RexGymEnv`

`RexGymEnv` is the shared foundation for all six environments. It owns the PyBullet simulation client, the `Rex` model instance, terrain, and env randomizers.

**Key responsibilities of `RexGymEnv`:**

| Responsibility | Code Location |
|---|---|
| PyBullet client setup | [rex_gym/envs/rex_gym_env.py:228-234]() |
| Hard / soft reset | [rex_gym/envs/rex_gym_env.py:296-357]() |
| Observation assembly | [rex_gym/envs/rex_gym_env.py:557-575]() |
| Reward calculation | [rex_gym/envs/rex_gym_env.py:501-542]() |
| Termination check | [rex_gym/envs/rex_gym_env.py:490-495]() |
| Action → motor command dispatch | [rex_gym/envs/rex_gym_env.py:363-367]() |
| Terrain loading | [rex_gym/envs/rex_gym_env.py:274-276]() |
| Env randomizer application | [rex_gym/envs/rex_gym_env.py:344-348]() |

For a full description of all base class parameters and the episode lifecycle, see [Base Environment](#3.2).

Sources: [rex_gym/envs/rex_gym_env.py:40-660]()

---

## Observation Space

The observation vector is assembled by `_get_observation` and is the same structure across all environments. It concatenates:

1. **Motor angles** — 12 values (one per joint for the base mark)
2. **Motor velocities** — 12 values
3. **Motor torques** — 12 values
4. **Base orientation** — 4 values (quaternion)

Total: **40 values** for the `base` mark. The arm mark (`mark='arm'`) adds additional joints.

Bounds are defined in `_get_observation_upper_bound` and `_get_observation_lower_bound`:

| Component | Bound |
|---|---|
| Motor angles | `±π` |
| Motor velocities | `±MOTOR_SPEED_LIMIT` |
| Motor torques | `±OBSERVED_TORQUE_LIMIT` |
| Orientation quaternion | `±1.0` |

A small epsilon (`OBSERVATION_EPS = 0.01`) is added/subtracted when defining the `observation_space` Box.

Sources: [rex_gym/envs/rex_gym_env.py:557-621]()

---

## Action Space

The action space is a continuous `Box` of shape `(num_motors,)` with bounds `[-1, 1]`. The `_action_bound` field is set to `1` in the base class.

Each task environment's `_transform_action_to_motor_command` method converts the raw policy output into 12 motor angle commands before passing them to `rex.Step()`. This conversion is the primary extension point for task-specific control logic (IK vs. open-loop).

If the action vector is shorter than the total motor count (e.g., when the arm mark is active), the base class pads it with the arm's rest pose from `rex_constants.ARM_POSES["rest"]`.

Sources: [rex_gym/envs/rex_gym_env.py:279-282](), [rex_gym/envs/rex_gym_env.py:363-367]()

---

## Episode Lifecycle

**Step / Reset Data Flow**

```mermaid
flowchart TD
    reset["reset()"]
    hard["Hard Reset\nresetSimulation()\nload URDF\nrebuild Rex"]
    soft["Soft Reset\nRex.Reset() only"]
    randomize["Apply env_randomizers\nrandomize_env()"]
    terrain["Update terrain\nupdate_terrain()"]
    obs0["Return initial observation\n_get_observation()"]

    reset -->|"_hard_reset=True"| hard
    reset -->|"_hard_reset=False"| soft
    hard --> randomize
    soft --> randomize
    randomize --> terrain
    terrain --> obs0

    step["step(action)"]
    transform["_transform_action_to_motor_command(action)"]
    rexstep["rex.Step(action)"]
    reward["_reward()"]
    done["_termination()"]
    obs["_get_observation()"]
    ret["Return obs, reward, done, info"]

    step --> transform --> rexstep
    rexstep --> reward
    rexstep --> done
    rexstep --> obs
    reward --> ret
    done --> ret
    obs --> ret
```

**Hard vs. soft reset:** On hard reset, the entire PyBullet simulation is wiped and rebuilt — the ground plane, gravity, and the `Rex` instance are all re-created. On soft reset, only `Rex.Reset()` is called, repositioning the robot without rebuilding the simulation. Hard reset is the default; soft reset is used during batch training to reduce overhead. The `_hard_reset` attribute is forced to `True` during `__init__` and only set to the caller's value after the first `reset()` completes.

Sources: [rex_gym/envs/rex_gym_env.py:296-357](), [rex_gym/envs/rex_gym_env.py:369-414]()

---

## Shared Design Patterns

### Reward Threshold

All six environments share `reward_threshold=5.0` in their registration. This is used by the PPO trainer to define when a task is considered "solved."

### Episode Budgets

| Task | `max_episode_steps` |
|---|---|
| Gallop | 1000 |
| Walk | 2500 |
| Turn | 1000 |
| Standup | 400 |
| Go | 1000 |
| Poses | 400 |

The longer budget for Walk (2500) reflects that reaching a random target position in both directions takes more steps.

### Reset Randomization

Target positions and orientations are randomized at each `reset()` call in the locomotion environments. This applies to:

- `RexReactiveEnv` and `RexWalkEnv`: `target_position` along the x-axis is randomly sampled
- `RexTurnEnv`: both `init_orient` and `target_orient` are randomly sampled

If these values are passed explicitly via constructor arguments, they override the random selection.

### Fall Detection

The base class `is_fallen()` method checks whether the dot product of the robot's local up vector and the world up vector is below `0.85`. This corresponds to approximately a 32° tilt. The base height threshold (below `0.13 m`) is also checked. A fall triggers `_termination()` → `done=True`.

Sources: [rex_gym/envs/rex_gym_env.py:475-495](), [rex_gym/playground/__init__.py:17-57]()

---

## Control Modes

Each environment supports one or both of two signal types, selected at construction via `signal_type`:

| Signal Type | `signal_type` value | Mechanism |
|---|---|---|
| Inverse Kinematics (Bezier controller) | `"ik"` | `GaitPlanner` → `Kinematics.solve()` → 12 joint angles |
| Open Loop | `"ol"` | Sinusoidal reference or zero, plus learned `π(o)` offset |

The hybrid policy formula used across all environments is:

```
a(t, o) = a(t) + π(o)
```

where `a(t)` is the open-loop signal and `π(o)` is the learned feedback component. In IK mode, `a(t)` is the output of the Bezier gait planner and the feedback bounds are tight. In open-loop mode, `a(t)` may be a simple sinusoid or zero, and bounds are wider.

**Control Mode Support by Environment**

```mermaid
graph LR
    subgraph ik["IK Mode (signal_type='ik')"]
        gallop_ik["RexReactiveEnv\ngallop_env.py"]
        walk_ik["RexWalkEnv\nwalk_env.py"]
        turn_ik["RexTurnEnv\nturn_env.py"]
        poses_ik["RexPosesEnv\nposes_env.py"]
    end

    subgraph ol["Open-Loop Mode (signal_type='ol')"]
        gallop_ol["RexReactiveEnv\ngallop_env.py"]
        walk_ol["RexWalkEnv\nwalk_env.py"]
        turn_ol["RexTurnEnv\nturn_env.py"]
        standup_ol["RexStandupEnv\nstandup_env.py"]
        go_ol["RexGoEnv\ngo_env.py"]
    end

    gait["GaitPlanner\nmodel/gait_planner.py"]
    kin["Kinematics\nmodel/kinematics.py"]
    sin["Sinusoidal / zero\na(t) reference"]

    gait --> kin
    kin --> gallop_ik
    kin --> walk_ik
    kin --> turn_ik
    kin --> poses_ik

    sin --> gallop_ol
    sin --> walk_ol
    sin --> turn_ol
    sin --> standup_ol
    sin --> go_ol
```

For a detailed explanation of the IK and open-loop pipelines and their action dimensions, see [Control Modes: IK and Open Loop](#3.3).

Sources: [rex_gym/envs/rex_gym_env.py:98-99](), [rex_gym/envs/rex_gym_env.py:235](), README.md:103-123

---

## Terrain Support

The base class accepts a `terrain_type` parameter and constructs a `Terrain` instance from `model/terrain.py`. Terrain is generated after the first reset and updated on each subsequent reset. The default is `"plane"`.

| Terrain Type | Description |
|---|---|
| `plane` | Flat ground (default) |
| `random` | Random heightfield, regenerated each episode |
| `hills` | Uneven rolling terrain |
| `mounts` | Mountain-shaped obstacles |
| `maze` | Walled maze structure |

For terrain generation details, see [Terrain Generation](#4.5).

Sources: [rex_gym/envs/rex_gym_env.py:270-276](), [rex_gym/envs/rex_gym_env.py:347-348]()

---

## Environment Wrappers

During training, environments are not used bare. The `Trainer` wraps each environment with composable wrappers from `agents/tools/wrappers.py`: `LimitDuration`, `RangeNormalize`, `ClipAction`, and `ActionRepeat` are applied in a standard stack. `ExternalProcess` isolates each environment in its own subprocess for parallel batch training.

For full documentation of all wrappers and how they are composed, see [Environment Wrappers](#3.9).

Sources: [rex_gym/playground/__init__.py:1-57]()

---

# Page: Environment Registration

# Environment Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rex_gym/agents/__init__.py](rex_gym/agents/__init__.py)
- [rex_gym/envs/gym/__init__.py](rex_gym/envs/gym/__init__.py)
- [rex_gym/playground/__init__.py](rex_gym/playground/__init__.py)

</details>



This page covers how the six rex-gym task environments are registered with the OpenAI Gym registry, the guard against duplicate registration, the environment ID strings, `max_episode_steps` values, and how `gym.make()` resolves environments at runtime.

For details on the environments themselves (reward functions, observation spaces, control modes), see [Gym Environments](#3). For the base class shared by all environments, see [Base Environment](#3.2).

---

## Registration Module

All environment registrations are performed in a single file: [rex_gym/playground/__init__.py:1-57]()

This module is imported automatically when the `rex_gym.playground` package is loaded, which happens before any call to `gym.make()` in both `trainer.py` and `policy_player.py`.

**Diagram: Module Import Chain**

```mermaid
flowchart LR
    trainer["trainer.py"]
    player["policy_player.py"]
    init["rex_gym/playground/__init__.py\n(registration side-effects run here)"]
    gymreg["gym.envs.registration.registry\n(global Gym registry)"]
    envs["Environment entry_points\n(resolved lazily on gym.make)"]

    trainer -->|"import rex_gym.playground"| init
    player -->|"import rex_gym.playground"| init
    init -->|"register() × 6"| gymreg
    gymreg -->|"gym.make(id)"| envs
```

Sources: [rex_gym/playground/__init__.py:1-57]()

---

## Duplicate-Registration Guard

The module defines a local `register()` wrapper around `gym.envs.registration.register()`. Before delegating to Gym's own registrar, it checks whether the ID already exists in `registry.env_specs`:

[rex_gym/playground/__init__.py:5-9]()

```
def register(id, *args, **kvargs):
    if id in registry.env_specs:
        return
    else:
        return gym.envs.registration.register(id, *args, **kvargs)
```

This is a safety measure: if the module is somehow imported twice (e.g., via multiple import paths or reloaded in an interactive session), Gym would normally raise a `gym.error.Error` for duplicate IDs. The guard silently skips re-registration instead.

Sources: [rex_gym/playground/__init__.py:1-9]()

---

## Registered Environments

All six environments are registered at module import time. The table below summarises every registration:

| Environment ID | `entry_point` class | `max_episode_steps` | `reward_threshold` |
|---|---|---|---|
| `RexGalloping-v0` | `rex_gym.envs.gym.gallop_env:RexReactiveEnv` | 1000 | 5.0 |
| `RexWalk-v0` | `rex_gym.envs.gym.walk_env:RexWalkEnv` | 2500 | 5.0 |
| `RexTurn-v0` | `rex_gym.envs.gym.turn_env:RexTurnEnv` | 1000 | 5.0 |
| `RexStandup-v0` | `rex_gym.envs.gym.standup_env:RexStandupEnv` | 400 | 5.0 |
| `RexGo-v0` | `rex_gym.envs.gym.go_env:RexGoEnv` | 1000 | 5.0 |
| `RexPoses-v0` | `rex_gym.envs.gym.poses_env:RexPosesEnv` | 400 | 5.0 |

Sources: [rex_gym/playground/__init__.py:17-57]()

### Notes on `max_episode_steps`

- `RexWalk-v0` has the highest budget (2500 steps) — the walk task requires more time to reach a distant target position.
- `RexStandup-v0` and `RexPoses-v0` share the lowest budget (400 steps) — both are short, tightly-scoped tasks (stand up from rest; hold a static pose).
- `RexGalloping-v0`, `RexTurn-v0`, and `RexGo-v0` each use 1000 steps.

When `max_episode_steps` is set on a registration, Gym automatically wraps the environment in a `TimeLimit` wrapper that calls `done = True` after that many steps.

---

## ID-to-Class Mapping

**Diagram: Gym ID → Entry Point Class**

```mermaid
graph LR
    subgraph "gym.envs.registration.registry"
        id1["\"RexGalloping-v0\""]
        id2["\"RexWalk-v0\""]
        id3["\"RexTurn-v0\""]
        id4["\"RexStandup-v0\""]
        id5["\"RexGo-v0\""]
        id6["\"RexPoses-v0\""]
    end

    subgraph "rex_gym/envs/gym/"
        c1["RexReactiveEnv\ngallop_env.py"]
        c2["RexWalkEnv\nwalk_env.py"]
        c3["RexTurnEnv\nturn_env.py"]
        c4["RexStandupEnv\nstandup_env.py"]
        c5["RexGoEnv\ngo_env.py"]
        c6["RexPosesEnv\nposes_env.py"]
    end

    id1 -->|"entry_point"| c1
    id2 -->|"entry_point"| c2
    id3 -->|"entry_point"| c3
    id4 -->|"entry_point"| c4
    id5 -->|"entry_point"| c5
    id6 -->|"entry_point"| c6
```

Sources: [rex_gym/playground/__init__.py:17-57]()

---

## How `gym.make()` Resolves Entry Points

When `trainer.py` or `policy_player.py` calls `gym.make('RexWalk-v0')` (for example), Gym performs the following steps at runtime:

1. Looks up `'RexWalk-v0'` in `registry.env_specs`.
2. Reads the `entry_point` string: `'rex_gym.envs.gym.walk_env:RexWalkEnv'`.
3. Splits on `:` — imports module `rex_gym.envs.gym.walk_env`, then retrieves the attribute `RexWalkEnv`.
4. Instantiates `RexWalkEnv(**kwargs)` passing any keyword arguments forwarded from `gym.make()`.
5. Wraps the instance in `gym.wrappers.TimeLimit` using the registered `max_episode_steps`.

This means none of the environment modules are imported until `gym.make()` is first called for that ID. The registration itself only stores the string `entry_point`.

**Diagram: `gym.make()` Resolution Flow**

```mermaid
sequenceDiagram
    participant caller as "trainer.py / policy_player.py"
    participant gymapi as "gym.make()"
    participant registry as "registry.env_specs"
    participant loader as "importlib (lazy)"
    participant envclass as "e.g. RexWalkEnv"
    participant timelimit as "gym.wrappers.TimeLimit"

    caller->>gymapi: "gym.make('RexWalk-v0')"
    gymapi->>registry: "lookup 'RexWalk-v0'"
    registry-->>gymapi: "EnvSpec(entry_point, max_episode_steps=2500)"
    gymapi->>loader: "import rex_gym.envs.gym.walk_env"
    loader-->>gymapi: "module"
    gymapi->>envclass: "RexWalkEnv(**kwargs)"
    envclass-->>gymapi: "env instance"
    gymapi->>timelimit: "TimeLimit(env, max_episode_steps=2500)"
    timelimit-->>caller: "wrapped env"
```

Sources: [rex_gym/playground/__init__.py:1-57]()

---

## `getList()` Utility

The module also provides a `getList()` helper [rex_gym/playground/__init__.py:12-14]() that returns a list of all registered environments whose IDs contain the string `'Bullet'`. In the current codebase, none of the rex-gym IDs include `'Bullet'`, so this function returns an empty list. It appears to be a utility carried over for compatibility with PyBullet-based Gym catalogues.

Sources: [rex_gym/playground/__init__.py:12-14]()

---

# Page: Base Environment

# Base Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rex_gym/envs/rex_gym_env.py](rex_gym/envs/rex_gym_env.py)
- [rex_gym/model/motor.py](rex_gym/model/motor.py)
- [rex_gym/model/rex.py](rex_gym/model/rex.py)

</details>



This page documents `RexGymEnv`, the abstract base class for all rex-gym simulation environments. It covers the episode lifecycle, observation and action space definitions, the default reward and termination logic, env randomizer support, terrain loading, and the `_transform_action_to_motor_command` extension point that subclasses must override to define task-specific motor commands.

For information on how environments are registered with OpenAI Gym, see [3.1](#3.1). For task-specific subclass behaviour (gallop, walk, turn, etc.), see [3.4](#3.4)–[3.8](#3.8). For the `Rex` model that `RexGymEnv` owns, see [4.1](#4.1).

---

## Class Overview

`RexGymEnv` is defined in [rex_gym/envs/rex_gym_env.py]() and subclasses `gym.Env`. All six task environments extend it directly. It owns a `Rex` simulation object, a `BulletClient` (PyBullet wrapper), and a `Terrain` instance.

**Class hierarchy:**

```mermaid
graph TD
    gymEnv["gym.Env"]
    RexGymEnv["RexGymEnv\nrex_gym_env.py"]
    RexReactiveEnv["RexReactiveEnv\ngallop_env.py"]
    RexWalkEnv["RexWalkEnv\nwalk_env.py"]
    RexTurnEnv["RexTurnEnv\nturn_env.py"]
    RexStandupEnv["RexStandupEnv\nstandup_env.py"]
    RexPosesEnv["RexPosesEnv\nposes_env.py"]
    RexGoEnv["RexGoEnv\ngo_env.py"]

    gymEnv --> RexGymEnv
    RexGymEnv --> RexReactiveEnv
    RexGymEnv --> RexWalkEnv
    RexGymEnv --> RexTurnEnv
    RexGymEnv --> RexStandupEnv
    RexGymEnv --> RexPosesEnv
    RexGymEnv --> RexGoEnv
```

Sources: [rex_gym/envs/rex_gym_env.py:40-50]()

---

## Constructor Parameters

`RexGymEnv.__init__` [rex_gym/envs/rex_gym_env.py:52-285]() accepts a large number of parameters. They fall into several logical groups:

| Group | Key Parameters | Effect |
|---|---|---|
| **Physics** | `accurate_motor_model_enabled`, `motor_kp`, `motor_kd`, `pd_control_enabled`, `torque_control_enabled` | Controls whether the `MotorModel` DC physics is used or simple position control |
| **Timing** | `control_time_step`, `action_repeat` | Sets `_time_step`, `_action_repeat`, and the number of PyBullet solver iterations |
| **Noise / Latency** | `observation_noise_stdev`, `control_latency`, `pd_latency` | Passed through to `Rex` for sensor simulation |
| **Reset mode** | `hard_reset` | Whether `reset()` rebuilds the entire simulation or just repositions Rex |
| **Reward** | `distance_weight`, `energy_weight`, `drift_weight`, `shake_weight`, `forward_reward_cap` | Weights for the four reward components |
| **Task** | `target_position`, `target_orient`, `init_orient`, `backwards`, `signal_type` | Task-specific targets and control mode |
| **Terrain** | `terrain_type`, `terrain_id` | Selects the terrain variant loaded by `Terrain` |
| **Mark** | `mark` | Robot variant (URDF file selection and motor count) via `mark_constants.MARK_DETAILS` |
| **Rendering** | `render`, `on_rack` | Whether to open the PyBullet GUI window; whether to suspend Rex midair |
| **Randomizers** | `env_randomizer` | One or a list of `EnvRandomizer` objects |

When `control_time_step` is not provided, the defaults depend on the motor control mode [rex_gym/envs/rex_gym_env.py:170-182]():

| Mode | `_time_step` | `_action_repeat` |
|---|---|---|
| Accurate motor / PD | 0.002 s | 5 |
| Default (position control) | 0.01 s | 1 |

Sources: [rex_gym/envs/rex_gym_env.py:52-285]()

---

## Episode Lifecycle

**Sequence diagram for a single episode:**

```mermaid
sequenceDiagram
    participant Agent
    participant RexGymEnv
    participant Rex
    participant PyBullet

    Agent->>RexGymEnv: "reset()"
    RexGymEnv->>PyBullet: "resetSimulation() [hard] or resetBasePosition [soft]"
    RexGymEnv->>Rex: "Rex.__init__() [hard] or Rex.Reset(reload_urdf=False) [soft]"
    Rex->>PyBullet: "loadURDF / resetJointState"
    RexGymEnv->>RexGymEnv: "env_randomizer.randomize_env()"
    RexGymEnv->>RexGymEnv: "terrain.update_terrain()"
    RexGymEnv-->>Agent: "observation = _get_observation()"

    loop "Each step"
        Agent->>RexGymEnv: "step(action)"
        RexGymEnv->>RexGymEnv: "env_randomizer.randomize_step()"
        RexGymEnv->>RexGymEnv: "_transform_action_to_motor_command(action)"
        RexGymEnv->>Rex: "Rex.Step(motor_commands)"
        Rex->>PyBullet: "ApplyAction() × action_repeat"
        RexGymEnv->>RexGymEnv: "_reward()"
        RexGymEnv->>RexGymEnv: "_termination()"
        RexGymEnv-->>Agent: "(observation, reward, done, info)"
    end
```

Sources: [rex_gym/envs/rex_gym_env.py:296-414]()

---

## Hard Reset vs. Soft Reset

The `hard_reset` flag controls how `reset()` behaves [rex_gym/envs/rex_gym_env.py:304-342]():

| Mode | Trigger | What happens |
|---|---|---|
| **Hard reset** | `hard_reset=True` (default, always on first call) | `pybullet_client.resetSimulation()` wipes everything; a new `Rex` instance is created and URDF is reloaded. |
| **Soft reset** | `hard_reset=False` | `Rex.Reset(reload_urdf=False)` repositions the robot and resets joint states without re-parsing the URDF. Faster, but the simulation state is not fully cleared. |

> **Note:** The hard reset flag is forced to `True` during `__init__` [rex_gym/envs/rex_gym_env.py:218](), so the first `reset()` always performs a hard reset. The caller-supplied value takes effect only after `__init__` completes [rex_gym/envs/rex_gym_env.py:284]().

After either reset type, the following always runs:

1. Each `env_randomizer.randomize_env(self)` is called.
2. If terrain is not `"plane"`, `terrain.update_terrain()` is called.
3. `_env_step_counter` is zeroed; `_last_base_position` and `_objectives` are cleared.
4. The observation is returned from `_get_observation()`.

Sources: [rex_gym/envs/rex_gym_env.py:296-357]()

---

## Observation Space

The observation vector is assembled in `_get_observation()` [rex_gym/envs/rex_gym_env.py:557-575]():

| Segment | Source method | Size |
|---|---|---|
| Motor angles | `rex.GetMotorAngles()` | `num_motors` |
| Motor velocities | `rex.GetMotorVelocities()` | `num_motors` |
| Motor torques | `rex.GetMotorTorques()` | `num_motors` |
| Base orientation (quaternion) | `rex.GetBaseOrientation()` | 4 |

Total vector length: `3 × num_motors + 4`. For the base 12-motor configuration this is **40** elements.

Bounds are set in `_get_observation_upper_bound()` [rex_gym/envs/rex_gym_env.py:596-609]():

| Segment | Upper bound |
|---|---|
| Motor angles | `π` rad |
| Motor velocities | `motor.MOTOR_SPEED_LIMIT` |
| Motor torques | `motor.OBSERVED_TORQUE_LIMIT` |
| Quaternion components | `1.0` |

`OBSERVATION_EPS = 0.01` is added to the upper bound and subtracted from the lower bound when constructing the `spaces.Box` [rex_gym/envs/rex_gym_env.py:277-278]().

All sensor readings from `Rex` can include Gaussian noise (controlled by `observation_noise_stdev`) and artificial latency (controlled by `control_latency`) — see [4.1](#4.1) for details.

Sources: [rex_gym/envs/rex_gym_env.py:557-621](), [rex_gym/model/motor.py:8-13]()

---

## Action Space

The action space is a continuous `gym.spaces.Box` [rex_gym/envs/rex_gym_env.py:279-281]():

```
action_space = Box(low=-1.0, high=1.0, shape=(num_motors,))
```

The raw RL action is in `[-1, 1]` per motor. Before it reaches PyBullet, it is transformed by `_transform_action_to_motor_command()`, which subclasses override to convert the bounded action into actual joint angle targets (potentially using `GaitPlanner` + `Kinematics` for IK mode, or sinusoidal offsets for open-loop mode). See [3.3](#3.3) for a full explanation of the two control modes.

Sources: [rex_gym/envs/rex_gym_env.py:279-281](), [rex_gym/envs/rex_gym_env.py:363-367]()

---

## Reward Function

The `_reward()` method [rex_gym/envs/rex_gym_env.py:501-542]() computes a weighted sum of four objectives:

```
reward = distance_weight × forward_reward
       + energy_weight   × energy_reward
       + drift_weight    × drift_reward
       + shake_weight    × shake_reward
```

Default weights from the constructor:

| Objective | Default weight |
|---|---|
| `distance_weight` | 1.0 |
| `energy_weight` | 0.0005 |
| `drift_weight` | 2.0 |
| `shake_weight` | 0.005 |

**Component definitions:**

| Component | Computation | Sign |
|---|---|---|
| `forward_reward` | Progress along the X-axis (`-base_position[0]`, negated for backwards mode). If `target_position` is set: normalized to `[0,1]` with a ±0.15 m tolerance band; capped by `forward_reward_cap`. | Positive |
| `energy_reward` | `−|dot(motor_torques, motor_velocities)| × time_step` | Negative |
| `drift_reward` | `−|base_position[1]|` (absolute Y offset) | Negative |
| `shake_reward` | `−|dot([1,1,0], local_up_vec)|` (body roll/pitch) | Negative |

Subclasses routinely override `_reward()` entirely to implement task-specific objectives (e.g., height for standup, orientation for turn).

Sources: [rex_gym/envs/rex_gym_env.py:501-542]()

---

## Termination Conditions

`_termination()` [rex_gym/envs/rex_gym_env.py:490-495]() returns `True` if any of the following holds:

| Condition | Method | Detail |
|---|---|---|
| Rex has fallen | `is_fallen()` | The dot product of the world Z-axis with the robot's local up vector is < 0.85, or base height < 0.13 m |
| Goal reached | `env_goal_reached` | Boolean flag set by subclasses |
| Out of trajectory | `_out_of_trajectory()` | Returns `False` in base class; overridden by subclasses |

`is_fallen()` [rex_gym/envs/rex_gym_env.py:475-488]() uses a rotation matrix derived from the base orientation quaternion, making it independent of Euler angle gimbal issues.

When `done=True`, `step()` calls `rex.Terminate()` [rex_gym/envs/rex_gym_env.py:412-413]().

Sources: [rex_gym/envs/rex_gym_env.py:475-495]()

---

## `_transform_action_to_motor_command` Extension Point

This method is the primary extension point for task subclasses:

```
_transform_action_to_motor_command(self, action) -> motor_commands
```

The base implementation [rex_gym/envs/rex_gym_env.py:363-367]() simply passes the action through, extending it with arm rest-pose angles if the action dimension is smaller than `num_motors` (e.g. for robot marks with an arm that is not part of the RL action).

Subclasses override this to:
- Run the action through `GaitPlanner` and `Kinematics` (IK mode).
- Add a sinusoidal base signal to the action (open-loop mode).
- Apply stage coefficients to ramp the gait in or out.

**Data flow diagram:**

```mermaid
flowchart LR
    A["RL agent\naction\n(shape: num_motors)"]
    B["_transform_action_to_motor_command()\nrex_gym_env.py or subclass override"]
    C["Rex.Step(motor_commands)\nrex.py"]
    D["Rex.ApplyAction()\nrex.py"]
    E["PyBullet\nsetJointMotorControl2()"]

    A --> B
    B -->|"motor_commands\n(joint angles or torques)"| C
    C --> D
    D --> E
```

Sources: [rex_gym/envs/rex_gym_env.py:363-367](), [rex_gym/envs/rex_gym_env.py:400-404]()

---

## Environment Randomizers

`RexGymEnv` supports pluggable randomizers through the `env_randomizer` constructor parameter. A single instance or a list can be provided; internally they are always stored in `_env_randomizers` [rex_gym/envs/rex_gym_env.py:225]().

Randomizers are called at two points:

| Hook | Called in | Method |
|---|---|---|
| On reset | `reset()` | `env_randomizer.randomize_env(self)` |
| On each step | `step()` | `env_randomizer.randomize_step(self)` |

The full `self` reference is passed, giving randomizers access to the `Rex` object to modify masses, inertias, or motor strength ratios. New randomizers can be added at runtime via `add_env_randomizer()` [rex_gym/envs/rex_gym_env.py:293-294]().

Sources: [rex_gym/envs/rex_gym_env.py:225](), [rex_gym/envs/rex_gym_env.py:344-348](), [rex_gym/envs/rex_gym_env.py:400-401]()

---

## Terrain Loading

Terrain is managed by a `Terrain` instance (from `rex_gym/model/terrain.py`, documented in [4.5](#4.5)) created in `__init__` [rex_gym/envs/rex_gym_env.py:270-276]().

The initialization order is intentional:

1. `reset()` is called with `_terrain_type = "plane"` (force-set to `"plane"` before the first reset [rex_gym/envs/rex_gym_env.py:270]()) to establish the base physics world.
2. `Terrain` is created with the user-supplied `terrain_type` and `terrain_id`.
3. If `terrain_type` is not `"plane"`, `terrain.generate_terrain(self)` is called immediately after.

On subsequent `reset()` calls, `terrain.update_terrain()` is invoked if the terrain is not flat [rex_gym/envs/rex_gym_env.py:347-348]().

Sources: [rex_gym/envs/rex_gym_env.py:270-276](), [rex_gym/envs/rex_gym_env.py:347-348]()

---

## Rendering

When `render=True`, the environment opens a PyBullet GUI window. During `step()`, the camera tracks the robot's base position using the user's current camera orientation (yaw, pitch, distance are read from the viewer before updating) [rex_gym/envs/rex_gym_env.py:387-398]().

The `render(mode="rgb_array")` method [rex_gym/envs/rex_gym_env.py:416-439]() uses a fixed overhead perspective (`_cam_dist=1.0`, `_cam_pitch=-30`) and returns a `(360, 480, 3)` NumPy array.

Sources: [rex_gym/envs/rex_gym_env.py:416-439]()

---

## Key Constants and Module-Level Values

Defined at the top of [rex_gym/envs/rex_gym_env.py:19-29]():

| Name | Value | Purpose |
|---|---|---|
| `MOTOR_ANGLE_OBSERVATION_INDEX` | `0` | Observation slice start for motor angles |
| `OBSERVATION_EPS` | `0.01` | Buffer added to observation space bounds |
| `RENDER_HEIGHT` | `360` | RGB render output height (pixels) |
| `RENDER_WIDTH` | `480` | RGB render output width (pixels) |
| `NUM_SIMULATION_ITERATION_STEPS` | `300` | Used to compute `_num_bullet_solver_iterations` |
| `DEFAULT_URDF_VERSION` | `"default"` | Key into `REX_URDF_VERSION_MAP` |
| `REX_URDF_VERSION_MAP` | `{"default": rex.Rex}` | Maps version string to `Rex` class constructor |

Sources: [rex_gym/envs/rex_gym_env.py:19-29]()

---

# Page: Control Modes: IK and Open Loop

# Control Modes: IK and Open Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/gallop_ik.gif](images/gallop_ik.gif)
- [images/turn_ik.gif](images/turn_ik.gif)
- [rex_gym/agents/tools/wrappers.py](rex_gym/agents/tools/wrappers.py)
- [rex_gym/envs/gym/gallop_env.py](rex_gym/envs/gym/gallop_env.py)
- [rex_gym/envs/gym/walk_env.py](rex_gym/envs/gym/walk_env.py)

</details>



## Purpose and Scope

This page explains the two control modes available in rex-gym — **Inverse Kinematics (IK)** and **Open Loop (OL)** — and describes the hybrid policy formula that combines a pre-specified base signal with a learned feedback component. It covers how each mode works mechanically, what the agent actually controls in each case, and which action space dimensions and bounds apply per environment.

For details on individual environments that implement these modes, see [Gallop Environment](#3.4), [Walk and Go Environments](#3.5), [Turn Environment](#3.6), [Standup Environment](#3.7), and [Poses Environment](#3.8). For the underlying `GaitPlanner` and `Kinematics` components used by IK mode, see [Gait Planner](#4.4) and [Kinematics](#4.3).

---

## The Hybrid Policy Formula

All locomotion environments in rex-gym use a **hybrid policy**:

```
a(t, o) = a(t) + π(o)
```

| Symbol | Meaning |
|--------|---------|
| `a(t)` | Open-loop base signal — a deterministic function of time |
| `π(o)` | Learned feedback component — the PPO agent's output |
| `a(t, o)` | Effective motor command sent to the robot |

This formulation lets the designer place the policy anywhere on a spectrum:

- **Fully specified**: Set `a(t)` to a complete gait trajectory and clamp `π(o)` bounds to zero. The agent learns nothing; the controller drives entirely.
- **Fully learned**: Set `a(t) = 0` and give `π(o)` a wide output range. The agent learns the gait from scratch.
- **Hybrid**: Provide a simple `a(t)` reference and allow `π(o)` to make small corrections.

The choice of mode — IK or OL — determines the form of `a(t)` and the dimensionality and bounds of `π(o)`.

Sources: [README.md:103-122]()

---

## IK Mode (Bezier Controller)

In IK mode, `a(t)` is generated by a full kinematic gait pipeline. The agent does **not** directly control joint angles; instead it tunes **ramp coefficient parameters** that shape the startup and braking phases of the gait.

**IK Mode Pipeline:**

```mermaid
flowchart TD
    agent["PPO Agent\noutput: π(o)\n2-dimensional action"]
    ramp["Ramp/Sigmoid Coefficients\n_evaluate_gait_stage_coeff()\n_evaluate_brakes_stage_coeff()"]
    gait["GaitPlanner.loop()\nstep_length, step_angle,\nstep_rotation, step_period"]
    kin["Kinematics.solve()\norientation, position, frames"]
    motors["12 Motor Angles\n[FL, FR, RL, RR] × [shoulder, leg, foot]"]
    base["_transform_action_to_motor_command()"]

    agent -->|"action[0], action[1]\nmodify ramp params"| ramp
    ramp -->|"gait_stage_coeff\nscales step_length"| gait
    gait -->|"4×3 foot position frames"| kin
    kin --> motors
    motors --> base
```

Sources: [rex_gym/envs/gym/gallop_env.py:257-285](), [rex_gym/envs/gym/walk_env.py:252-290]()

### What the Agent Controls in IK Mode

The 2-dimensional action output from the agent is consumed by two ramp functions:

| Action Dimension | Used by | Effect |
|-----------------|---------|--------|
| `action[0]` | `_evaluate_brakes_stage_coeff()` | Shifts the braking ramp parameter `p` |
| `action[1]` | `_evaluate_gait_stage_coeff()` | Shifts the gait-startup ramp parameter `p` |

These ramp coefficients scale `step_length` at two key moments: startup (to ramp up smoothly from rest) and after `goal_reached` becomes `True` (to decelerate and stop). The agent learns **when** to accelerate and brake, not **how** to walk.

The `GaitPlanner.loop()` call receives the scaled `step_length` and returns a 4×3 array of target foot positions in the body frame. `Kinematics.solve()` then converts these foot positions into the 12 joint angles passed to the motors.

Sources: [rex_gym/envs/gym/gallop_env.py:222-285](), [rex_gym/envs/gym/walk_env.py:218-290]()

### IK Signal Dispatch

Each environment implements `_signal(t, action)`, which dispatches to `_IK_signal(t, action)` when `self._signal_type == 'ik'`:

```mermaid
flowchart LR
    transform["_transform_action_to_motor_command(action)"]
    signal["_signal(t, action)"]
    ik["_IK_signal(t, action)\nsignal_type == 'ik'"]
    ol["_open_loop_signal(t, action)\nsignal_type == 'ol'"]

    transform --> signal
    signal -->|"'ik'"| ik
    signal -->|"'ol'"| ol
```

Sources: [rex_gym/envs/gym/gallop_env.py:251-255](), [rex_gym/envs/gym/walk_env.py:246-250]()

---

## Open Loop Mode

In OL mode, `a(t)` is either zero (gallop) or a sinusoidal reference trajectory (walk). The agent's output `π(o)` is applied **directly as additive joint angle offsets** to the base signal.

### Gallop Open Loop

In `RexReactiveEnv`, the OL base signal `a(t) = 0`. The agent's 4-dimensional action is used directly as leg and foot angle offsets applied symmetrically to paired front and rear legs:

[rex_gym/envs/gym/gallop_env.py:287-304]()

| Motor Group | Agent dimension | Joint |
|-------------|----------------|-------|
| Front legs (i=0,1) | `action[0]` | leg angle offset |
| Front legs (i=0,1) | `action[1]` | foot angle offset |
| Rear legs (i=2,3) | `action[2]` | leg angle offset |
| Rear legs (i=2,3) | `action[3]` | foot angle offset |

The shoulder joint for all legs is fixed at `init_pose[3*i]` (not modified by the agent). The agent learns the gait entirely from the reward signal.

### Walk Open Loop

In `RexWalkEnv`, the OL base signal is a sinusoidal trajectory:

```
leg(t)  = 0.1 · cos(2π / T · t)      T = 1/8 s
foot(t) = 0.2 · cos(2π / T · t)
```

The agent's 8-dimensional `π(o)` is added to this baseline at each timestep. The bounds on `π(o)` are very tight (`±0.01`), so the agent makes small corrections to timing and amplitude rather than learning the whole gait.

[rex_gym/envs/gym/walk_env.py:292-315]()

The full 12-motor pose vector is assembled as:
```
pose = initial_pose + [0, l_ext+π[0], f_ext+π[1],   # FL
                       0, l_swi+π[2], swi+π[3],       # FR
                       0, l_swi+π[4], swi+π[5],       # RL
                       0, l_ext+π[6], f_ext+π[7]]     # RR
```

where `l_swi = -l_ext` and `swi = -f_ext` (opposite phase for the alternate leg pair).

**Open Loop Mode Pipeline (Walk):**

```mermaid
flowchart TD
    time["Simulation time t\nrex.GetTimeSinceReset()"]
    sin["Sinusoidal base signal a(t)\nl_a=0.1·cos(2π/T·t)\nf_a=0.2·cos(2π/T·t)\nperiod T=1/8"]
    ramp["Ramp coefficients\n_evaluate_gait_stage_coeff()\n_evaluate_brakes_stage_coeff()\nscale l_a, f_a"]
    agent["PPO Agent π(o)\n8-dim action, bounds ±0.01"]
    add["Element-wise sum\na(t) + π(o)"]
    init["initial_pose\n(stand_ol INIT_POSE)"]
    final["12-dim motor command\npassed to Rex"]

    time --> sin
    sin --> ramp
    ramp --> add
    agent --> add
    init --> add
    add --> final
```

Sources: [rex_gym/envs/gym/walk_env.py:292-315](), [README.md:232-241]()

---

## Per-Environment Mode Summary

The `signal_type` parameter (`'ik'` or `'ol'`) is passed through the environment constructor chain all the way to the base class as `self._signal_type`. Each environment configures its action space accordingly at construction time.

| Environment | Class | IK | OL | IK dims | IK bounds | OL dims | OL bounds |
|-------------|-------|----|----|---------|-----------|---------|-----------|
| `gallop_env.py` | `RexReactiveEnv` | ✓ | ✓ | 2 | ±0.4 | 4 | ±0.3 |
| `walk_env.py` | `RexWalkEnv` | ✓ | ✓ | 2 | ±0.4 | 8 | ±0.01 |
| `turn_env.py` | `RexTurnEnv` | ✓ | ✓ | 2 | ±0.05 | 2 | ±0.05 |
| `standup_env.py` | `RexStandupEnv` | ✗ | ✓ | — | — | 1 | ±0.1 |
| `poses_env.py` | `RexPosesEnv` | ✓ | ✗ | 1 | ±0.1 | — | — |
| `go_env.py` | `RexGoEnv` | ✗ | ✓ | — | — | varies | varies |

The action space is defined in each environment's `__init__` using an `action_max` dict and an `action_dim_map` dict keyed on `signal_type`:

**Example from `RexWalkEnv`:**

[rex_gym/envs/gym/walk_env.py:104-114]()

```python
action_max = {
    'ik': 0.4,
    'ol': 0.01
}
action_dim_map = {
    'ik': 2,
    'ol': 8
}
action_dim = action_dim_map[self._signal_type]
action_high = np.array([action_max[self._signal_type]] * action_dim)
self.action_space = spaces.Box(-action_high, action_high)
```

Sources: [rex_gym/envs/gym/walk_env.py:104-114](), [rex_gym/envs/gym/gallop_env.py:119-130](), [README.md:186-269]()

---

## Mode Selection and the `signal_type` Parameter

The control mode is selected at environment construction time via the `signal_type` string parameter. It defaults to `'ik'` in both `RexWalkEnv` and `RexReactiveEnv`.

**Where `signal_type` flows:**

```mermaid
flowchart TD
    cli["CLI flag\n--inverse-kinematics / --open-loop"]
    flagmapper["flag_mapper\ncli/entry_point.py"]
    gymenv["gym.make(env_id)\nsignal_type arg passed to constructor"]
    base["RexGymEnv.__init__()\nself._signal_type = signal_type"]
    reset["env.reset()\nselects init_pose based on signal_type\ne.g. INIT_POSES['stand_ol'] for OL"]
    signal["_signal(t, action)\ndispatches to _IK_signal or _open_loop_signal"]
    transform["_transform_action_to_motor_command(action)\nentrypoint each step"]

    cli --> flagmapper
    flagmapper -->|"'ik' or 'ol'"| gymenv
    gymenv --> base
    base --> reset
    base --> transform
    transform --> signal
```

Sources: [rex_gym/envs/gym/walk_env.py:47-48](), [rex_gym/envs/gym/gallop_env.py:61](), [rex_gym/envs/gym/walk_env.py:125-129](), [rex_gym/envs/gym/gallop_env.py:142-145]()

The `reset()` method in each environment also uses `signal_type` to select the appropriate initial pose from `rex_constants.INIT_POSES`. OL environments use `'stand_ol'` instead of `'stand'`, which places Rex in a different starting configuration suited for sinusoidal gait learning.

---

## IK vs. OL: Design Trade-offs

**IK Mode (tight π bounds, low action dimensionality):**
- The GaitPlanner + Kinematics pipeline produces a kinematically correct gait automatically.
- The agent only learns the *meta-parameters* of the gait (when to speed up, when to brake).
- Less exploration required; converges faster but is constrained by the gait model.

**OL Mode (sinusoidal or zero base, variable action dimensionality):**
- Gallop: `a(t) = 0` → agent learns the gait from scratch (wide bounds ±0.3).
- Walk: `a(t) = sinusoidal` → agent makes small refinements (tight bounds ±0.01).
- More expressive policy space; can learn behaviors not pre-encoded in GaitPlanner.
- Typically requires more training steps to converge.

The README notes the purpose of the two-mode design is to compare learned policies and final scores between the guided (IK) and unguided (OL) approaches.

Sources: [README.md:103-123]()

---

# Page: Gallop Environment

# Gallop Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rex_gym/envs/gym/gallop_env.py](rex_gym/envs/gym/gallop_env.py)
- [rex_gym/playground/__init__.py](rex_gym/playground/__init__.py)

</details>



This page documents `RexReactiveEnv`, the galloping task environment defined in [rex_gym/envs/gym/gallop_env.py](). It covers the task definition, both control-mode signal pipelines (IK and open-loop), the stage coefficient ramp functions, braking and stop logic, fall detection, and the observation space.

For the base class that handles physics stepping, reward computation, terrain loading, and the episode lifecycle, see the **Base Environment** page ([3.2](#3.2)). For an explanation of the IK vs. open-loop control mode distinction shared across environments, see **Control Modes** ([3.3](#3.3)).

---

## Task Overview

`RexReactiveEnv` trains Rex to gallop forward to a target x-position. At the start of each episode, a target is either provided explicitly or sampled uniformly from the range `[1, 3]` meters. The environment terminates or transitions to a braking phase once Rex reaches that x-coordinate.

**Registration** (from [rex_gym/playground/__init__.py:17-22]()):

| Field | Value |
|---|---|
| Gym ID | `RexGalloping-v0` |
| Entry point | `rex_gym.envs.gym.gallop_env:RexReactiveEnv` |
| `max_episode_steps` | 1000 |
| `reward_threshold` | 5.0 |

---

## Class Structure

**Diagram: RexReactiveEnv class relationships**

```mermaid
graph TD
    gymEnv["gym.Env"]
    base["RexGymEnv\nrex_gym_env.py"]
    gallop["RexReactiveEnv\ngallop_env.py"]

    gymEnv --> base --> gallop

    gallop -- "owns" --> gait["GaitPlanner\nmodel/gait_planner.py\nGaitPlanner('gallop')"]
    gallop -- "owns" --> kin["Kinematics\nmodel/kinematics.py"]
    gallop -- "inherits rex from base" --> rex["Rex\nmodel/rex.py"]
```

Sources: [rex_gym/envs/gym/gallop_env.py:29-140]()

The class sets `accurate_motor_model_enabled=True`, `motor_overheat_protection=True`, and `hard_reset=False` at construction, delegating most physics bookkeeping to the base class.

---

## Action Space

The action space varies by `signal_type`. The agent action `π(o)` is an additive offset on top of the base gait signal.

[rex_gym/envs/gym/gallop_env.py:119-130]()

| `signal_type` | Dimensions | Bound (±) | Meaning |
|---|---|---|---|
| `ik` | 2 | 0.4 | `action[0]` modulates brake ramp; `action[1]` modulates gait ramp |
| `ol` | 4 | 0.3 | Front leg and foot offsets (`[0]`, `[1]`), rear leg and foot offsets (`[2]`, `[3]`) |

---

## Episode Reset

[rex_gym/envs/gym/gallop_env.py:142-158]()

On reset:

1. Init pose is set to `rex_constants.INIT_POSES["stand"]` (IK) or `rex_constants.INIT_POSES["stand_ol"]` (OL).
2. Base `reset()` is called with `reset_duration=0.5`.
3. State flags are cleared: `goal_reached = False`, `_stay_still = False`, `is_terminating = False`.
4. If `_target_position` is `None` or `_random_pos_target` is `True`, a new target is sampled: `random.uniform(1, 3)`.
5. In IK + render mode, PyBullet UI debug sliders are created once via `setup_ui()`.

---

## Signal Pipelines

The `_transform_action_to_motor_command` method ([rex_gym/envs/gym/gallop_env.py:306-313]()) is the extension point called every step. It:

1. Short-circuits to `rex.initial_pose` if `_stay_still` is set.
2. Gets elapsed time `t = rex.GetTimeSinceReset()`.
3. Calls `_check_target_position(t)` to update goal state.
4. Calls `_signal(t, action)` which dispatches to IK or OL path.
5. Passes the result through the base class `_transform_action_to_motor_command`.

**Diagram: _transform_action_to_motor_command control flow**

```mermaid
flowchart TD
    entry["_transform_action_to_motor_command(action)"]
    still{"_stay_still?"}
    retInit["return rex.initial_pose"]
    getT["t = rex.GetTimeSinceReset()"]
    checkPos["_check_target_position(t)"]
    dispatch{"_signal_type"}
    ik["_IK_signal(t, action)"]
    ol["_open_loop_signal(t, action)"]
    superCall["super._transform_action_to_motor_command(action)"]

    entry --> still
    still -- "True" --> retInit
    still -- "False" --> getT --> checkPos --> dispatch
    dispatch -- "ik" --> ik --> superCall
    dispatch -- "ol" --> ol --> superCall
```

Sources: [rex_gym/envs/gym/gallop_env.py:306-313]()

---

### IK Signal Path

[rex_gym/envs/gym/gallop_env.py:257-285]()

In IK mode, the gait is driven by `GaitPlanner` and `Kinematics`:

1. `base_pos_coeff = _evaluate_stage_coefficient(t, width=1.5)` — smoothly ramps body position parameters from 0 to 1 at episode start.
2. `gait_stage_coeff = _evaluate_gait_stage_coeff(t, action)` — ramps step length from 0 to full over `1.0 + action[1]` seconds.
3. If rendering, sliders from `setup_ui()` are read via `_read_inputs()`.
4. If `goal_reached`, `_evaluate_brakes_stage_coeff(t, action, end_time)` is applied to scale `step_length` toward zero.
5. `GaitPlanner.loop(step_length, step_angle, step_rotation, step_period, 1.0)` generates 4×3 foot position frames.
6. `Kinematics.solve(orientation, position, frames)` converts frames to 12 motor angles.

Default non-render parameters used at training time:

| Parameter | Default value |
|---|---|
| `base_x` | 0.01 |
| `base_y` | `_base_y × base_pos_coeff` |
| `base_z` | −0.007 |
| `step_length` | 1.3 × `gait_stage_coeff` |
| `step_rotation` | 0.0 |
| `step_angle` | 0.0 |
| `step_period` | 0.3 |

---

### Open-Loop Signal Path

[rex_gym/envs/gym/gallop_env.py:287-304]()

In OL mode, the agent action is a direct offset on the initial pose:

1. If `goal_reached`, `_evaluate_brakes_stage_coeff` scales `leg_pose` to zero. When the coefficient reaches `0.0`, `_stay_still` is set to `True`.
2. A 12-element `motor_pose` array is built from `init_pose` plus offsets:
   - Legs 0 and 1 (front): `init_leg + leg_pose[0]`, `init_foot + leg_pose[1]`
   - Legs 2 and 3 (rear): `init_leg + leg_pose[2]`, `init_foot + leg_pose[3]`
3. Shoulder angles are always taken directly from `init_pose` (no agent offset).

**Diagram: Open-loop motor pose construction**

```mermaid
graph LR
    action["leg_pose\n(4D agent action)"]
    init["init_pose\n(12D, from rex_constants)"]

    front["Legs 0 and 1 (front)"]
    rear["Legs 2 and 3 (rear)"]

    action -- "leg_pose[0]" --> front
    action -- "leg_pose[1]" --> front
    action -- "leg_pose[2]" --> rear
    action -- "leg_pose[3]" --> rear
    init -- "shoulder angles (no offset)" --> front
    init -- "shoulder angles (no offset)" --> rear
    front --> pose["motor_pose\n(12D)"]
    rear --> pose
```

Sources: [rex_gym/envs/gym/gallop_env.py:287-304]()

---

## Stage Coefficient Functions

Three static ramp/sigmoid functions shape the gait over time. All three take `current_t` (elapsed episode time in seconds) as input.

**Diagram: stage coefficient functions and their roles**

```mermaid
graph TD
    coeff1["_evaluate_stage_coefficient\ncurrent_t, end_t, width\n→ sigmoid ramp [0,1]"]
    coeff2["_evaluate_gait_stage_coeff\ncurrent_t, action, end_t\np = 1 + action[1]\n→ linear ramp then 1.0"]
    coeff3["_evaluate_brakes_stage_coeff\ncurrent_t, action, end_t, end_value\np = 1 + action[0]\n→ 1 - (t - end_t), then end_value"]

    coeff1 -- "scales base_pos (body orientation)" --> IK["_IK_signal"]
    coeff2 -- "scales step_length (ramp up)" --> IK
    coeff3 -- "scales step_length (ramp down after goal)" --> IK
    coeff3 -- "scales leg_pose (ramp to 0 after goal)" --> OL["_open_loop_signal"]
```

Sources: [rex_gym/envs/gym/gallop_env.py:222-249]()

### `_evaluate_stage_coefficient`

[rex_gym/envs/gym/gallop_env.py:222-231]()

A piecewise quadratic approximation to a sigmoid. With `width=1.5`, it ramps the body orientation coefficient from 0 to 1 over the first ~1.5 seconds of the episode. This prevents the robot from starting with full body tilt immediately.

### `_evaluate_gait_stage_coeff`

[rex_gym/envs/gym/gallop_env.py:243-249]()

A linear ramp: returns `current_t` (clamped to 1.0 after the ramp period ends). The ramp duration is `p = 1.0 + action[1]`. This gradually increases step length from zero, smoothing the gallop start.

### `_evaluate_brakes_stage_coeff`

[rex_gym/envs/gym/gallop_env.py:233-240]()

A linear decay: returns `1 - (current_t - end_t)` while inside the braking window, then `end_value` (0.0) thereafter. Braking starts at `end_t = self.end_time` (the moment the target was reached) and runs for `p = 1.0 + action[0]` seconds.

---

## Goal and Braking Logic

[rex_gym/envs/gym/gallop_env.py:212-220]()

`_check_target_position(t)` is called every step:

- Reads `rex.GetBasePosition()[0]` (x-axis position).
- If `|x| >= |target_position|`:
  - Sets `goal_reached = True`.
  - Records `self.end_time = t` (once only).
  - Sets `is_terminating = True`.

After goal is reached, the braking coefficient progressively reduces step length (IK) or leg offsets (OL) to zero. In OL mode, once the coefficient hits 0, `_stay_still` is set and the robot holds its initial pose for the remainder of the episode.

---

## Fall Detection

[rex_gym/envs/gym/gallop_env.py:319-329]()

`is_fallen()` returns `True` if:

- `|roll| > 0.3` radians, **or**
- `|pitch| > 0.5` radians

An additional `_out_of_trajectory()` check ([rex_gym/envs/gym/gallop_env.py:315-317]()) flags excessive lateral drift: `y > 0.3` meters.

---

## Observation Space

[rex_gym/envs/gym/gallop_env.py:331-380]()

The observation vector is constructed by `_get_observation()` and `_get_true_observation()`:

| Index | Quantity | Source |
|---|---|---|
| 0 | base roll | `rex.GetBaseRollPitchYaw()` |
| 1 | base pitch | `rex.GetBaseRollPitchYaw()` |
| 2 | roll rate | `rex.GetBaseRollPitchYawRate()` |
| 3 | pitch rate | `rex.GetBaseRollPitchYawRate()` |
| 4–15 | 12 motor angles | `rex.GetMotorAngles()` (if `use_angle_in_observation=True`) |

With default settings (`use_angle_in_observation=True`), the observation is a 16-element vector. Upper bounds are `2π` for angles and `2π / time_step` for rates.

---

## Key Constructor Parameters

[rex_gym/envs/gym/gallop_env.py:43-117]()

| Parameter | Default | Description |
|---|---|---|
| `signal_type` | `"ik"` | `"ik"` or `"ol"` control mode |
| `target_position` | `None` | Fixed x-target; if `None`, randomized per episode in `[1, 3]` |
| `energy_weight` | `0.005` | Weight of energy term in base reward |
| `control_time_step` | `0.006` | Time between control signals |
| `action_repeat` | `6` | Physics substeps per control step |
| `motor_kp` | `1.0` | Motor P gain |
| `motor_kd` | `0.02` | Motor D gain |
| `terrain_type` | `"plane"` | Terrain variant passed to base |
| `mark` | `"base"` | URDF variant identifier |

---

# Page: Walk and Go Environments

# Walk and Go Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/mounts.gif](images/mounts.gif)
- [images/walk_back_ik.gif](images/walk_back_ik.gif)
- [images/walk_ik.gif](images/walk_ik.gif)
- [rex_gym/agents/tools/wrappers.py](rex_gym/agents/tools/wrappers.py)
- [rex_gym/envs/gym/walk_env.py](rex_gym/envs/gym/walk_env.py)

</details>



This page documents `RexWalkEnv` ([rex_gym/envs/gym/walk_env.py]()) and `RexGoEnv` ([rex_gym/envs/gym/go_env.py]()), covering their task definitions, reset behavior, action spaces, signal pipelines, and reward mechanics.

For the base class that both environments inherit from, see [Base Environment](#3.2). For the IK and open-loop control mode concepts, see [Control Modes: IK and Open Loop](#3.3). For the GaitPlanner and Kinematics used in the IK signal path, see [Gait Planner](#4.4) and [Kinematics](#4.3).

---

## Overview

`RexWalkEnv` trains Rex to walk forward or backward to a target x-position. Direction and target distance are randomized at each episode reset. Both IK and open-loop (`ol`) signal modes are supported.

`RexGoEnv` extends the walk pattern toward goal-directed navigation, operating in open-loop mode only and using a visual goal marker placed in the environment.

| Environment | Class | File | Signal Modes | Task |
|---|---|---|---|---|
| `rex-walk` | `RexWalkEnv` | `walk_env.py` | `ik`, `ol` | Walk to target x-position |
| `rex-go` | `RexGoEnv` | `go_env.py` | `ol` | Navigate to goal |

---

## RexWalkEnv

### Class Structure

**Environment class diagram:**

```mermaid
classDiagram
    class "gym.Env" {
    }
    class "RexGymEnv" {
        +_transform_action_to_motor_command()
        +_reward()
        +_termination()
        +reset()
        +step()
    }
    class "RexWalkEnv" {
        +_signal_type: str
        +_gait_planner: GaitPlanner
        +_kinematics: Kinematics
        +goal_reached: bool
        +_stay_still: bool
        +backwards: bool
        +_target_position: float
        +reset()
        +_signal()
        +_IK_signal()
        +_open_loop_signal()
        +_transform_action_to_motor_command()
        +_check_target_position()
        +is_fallen()
    }
    "gym.Env" <|-- "RexGymEnv"
    "RexGymEnv" <|-- "RexWalkEnv"
```

Sources: [rex_gym/envs/gym/walk_env.py:17-379]()

---

### Action and Observation Spaces

The action space varies by signal type. The observation is the same in both modes.

| Property | IK Mode | Open-Loop Mode |
|---|---|---|
| Action dimensions | 2 | 8 |
| Action bounds | ±0.4 | ±0.01 |
| Observation dimensions | 4 | 4 |
| Observation content | roll, pitch, roll_rate, pitch_rate | roll, pitch, roll_rate, pitch_rate |

Action spaces are set in `__init__` using the `action_dim_map` and `action_max` dicts:

[rex_gym/envs/gym/walk_env.py:104-114]()

The 2-element IK action vector provides a learned offset to the gait ramp parameters (`action[0]` modulates the gait ramp, `action[1]` modulates the braking ramp). The 8-element OL action vector provides per-leg joint offsets added to the sinusoidal base signal.

---

### Episode Reset

`reset()` randomizes the walking direction and target position each episode:

[rex_gym/envs/gym/walk_env.py:125-154]()

**Reset logic summary:**

| Parameter | Forward | Backward |
|---|---|---|
| `step` (step length) | 0.6 | −0.3 |
| `period` | 0.65 | 0.5 |
| `base_x` | `self._base_x` | 0.0 |
| Target position bound | `uniform(1.5, 3.0)` | `uniform(−3.0, −1.5)` |

Direction is chosen with `random.choice([True, False])` when `_backwards` is `None`. If a fixed direction was passed at construction, it is used verbatim. If no `target_position` was given, `_random_pos_target` is set to `True` and a new position is sampled each reset.

---

### Action-to-Motor-Command Pipeline

`_transform_action_to_motor_command()` is the extension point called by the base class `step()` loop:

[rex_gym/envs/gym/walk_env.py:317-324]()

**Control flow diagram:**

```mermaid
flowchart TD
    step["step(action)"] --> TAM["_transform_action_to_motor_command(action)"]
    TAM --> SS{"_stay_still?"}
    SS -->|"yes"| IP["return init_pose"]
    SS -->|"no"| CTP["_check_target_position(t)"]
    CTP --> SIG["_signal(t, action)"]
    SIG --> IK{"signal_type?"}
    IK -->|"ik"| IKSIG["_IK_signal(t, action)"]
    IK -->|"ol"| OLSIG["_open_loop_signal(t, action)"]
    IKSIG --> SUPER["super()._transform_action_to_motor_command(action)"]
    OLSIG --> SUPER
    SUPER --> OUT["12 motor angles → ApplyAction()"]
```

Sources: [rex_gym/envs/gym/walk_env.py:246-324]()

---

### IK Signal Path

`_IK_signal(t, action)` computes motor commands using the GaitPlanner and Kinematics solver:

[rex_gym/envs/gym/walk_env.py:252-290]()

**IK pipeline diagram:**

```mermaid
flowchart LR
    T["t (simulation time)"] --> BSC["_evaluate_base_stage_coeff()\nwidth=1.5\n→ base_pos_coeff"]
    T --> GSC["_evaluate_gait_stage_coeff()\n→ gait_stage_coeff"]
    BSC --> POS["position = [base_x, base_y*coeff, base_z*coeff]"]
    BSC --> ORI["orientation = [roll*coeff, pitch*coeff, yaw*coeff]"]
    GSC --> SL["step_length * gait_stage_coeff"]
    SL --> BRAKE{"goal_reached?"}
    BRAKE -->|"yes"| BC["_evaluate_brakes_stage_coeff()\n→ brakes_coeff\nstep_length *= brakes_coeff"]
    BC --> STILL{"brakes_coeff == 0?"}
    STILL -->|"yes"| STAYP["_stay_still = True"]
    BRAKE -->|"no"| LOOP
    BC --> LOOP
    SL --> LOOP["GaitPlanner.loop(\nstep_length, step_angle,\nstep_rotation, step_period,\ndirection)"]
    POS --> KIN["Kinematics.solve(\norientation, position, frames)"]
    ORI --> KIN
    LOOP --> KIN
    KIN --> SIG["signal[12]: fl, fr, rl, rr joint angles"]
```

Sources: [rex_gym/envs/gym/walk_env.py:252-290]()

The GaitPlanner is initialized for the `"walk"` gait pattern at construction:

[rex_gym/envs/gym/walk_env.py:119-120]()

---

### Open-Loop Signal Path

`_open_loop_signal(t, action)` generates a sinusoidal base pattern and adds the learned offsets:

[rex_gym/envs/gym/walk_env.py:292-315]()

**Signal construction:**

| Variable | Value | Role |
|---|---|---|
| `period` | `1.0 / 8` | Oscillation period |
| `l_a` | `0.1` | Leg amplitude (shoulder/hip) |
| `f_a` | `0.2` | Foot amplitude (knee/ankle) |
| `l_extension` | `l_a * cos(2π/period * t)` | In-phase swing |
| `l_swing` | `-l_extension` | Anti-phase swing |
| `swing` | `-f_a * cos(2π/period * t)` | Foot anti-phase |

The 8-element action vector provides additive offsets to each leg component. The final signal is `init_pose + pose` where `pose` is a 12-element array assembled from the cosine terms and action offsets.

If `goal_reached`, both amplitudes are scaled toward zero via `_evaluate_brakes_stage_coeff()`. A start-up ramp via `_evaluate_gait_stage_coeff(t, [0.0])` scales amplitudes from 0 at episode start.

---

### Stage Coefficient Functions

Three static methods implement the ramp and sigmoid functions used to smooth state transitions:

[rex_gym/envs/gym/walk_env.py:218-244]()

| Method | Shape | Role |
|---|---|---|
| `_evaluate_base_stage_coeff(t, end_t, width)` | Sigmoid | Ramps body position/orientation from 0 → 1 during startup |
| `_evaluate_gait_stage_coeff(t, action, end_t)` | Ramp | Scales step length from 0 → 1 during startup; plateau = `0.8 + action[0]` |
| `_evaluate_brakes_stage_coeff(t, action, end_t, end_value)` | Inverted ramp | Reduces step length from 1 → `end_value` after goal reached; slope = `0.8 + action[1]` |

---

### Goal and Termination Logic

`_check_target_position(t)` is called each step. It compares the robot's absolute x-position to `_target_position`:

[rex_gym/envs/gym/walk_env.py:207-215]()

A 0.15 m stop margin is applied (`current_x >= abs(target) - 0.15`). When reached, `goal_reached` is set and the `end_time` is recorded. The braking ramp then takes over until `_stay_still` is set, after which `_transform_action_to_motor_command` returns `init_pose` directly.

**Fall detection** uses the dot product of the world up-vector and the robot's local up-vector:

[rex_gym/envs/gym/walk_env.py:326-338]()

If the dot product drops below 0.85, the episode terminates.

---

### Debug UI

When `render=True` and `signal_type='ik'`, `setup_ui()` creates PyBullet debug sliders for interactive parameter control:

[rex_gym/envs/gym/walk_env.py:156-205]()

| Slider | Parameter |
|---|---|
| `base_x` | Body x-offset |
| `base_y`, `base_z` | Body lateral/vertical offset |
| `roll`, `pitch`, `yaw` | Body orientation |
| `step_length` | −0.7 to 0.7 |
| `step_rotation` | −1.5 to 1.5 |
| `step_angle` | −180 to 180° |
| `step_period` | 0.2 to 0.9 |

These are only loaded once per environment instance (`load_ui` flag). In debug mode, `_read_inputs()` replaces the computed defaults each step.

---

## RexGoEnv

`RexGoEnv` ([rex_gym/envs/gym/go_env.py]()) extends the walking locomotion toward goal-directed navigation. Based on the system architecture:

- Operates exclusively in **open-loop mode**
- Navigates Rex toward a goal position in the environment
- Uses a `cube_small.urdf` visual goal marker loaded into the scene (shared with `RexTurnEnv`; see [URDF and Simulation Assets](#4.6))
- Inherits from `RexGymEnv` and follows the same episode lifecycle

**Architecture comparison:**

```mermaid
flowchart TD
    subgraph "RexWalkEnv (walk_env.py)"
        WA["action: ik→2D or ol→8D"] --> WS["_signal(t, action)"]
        WS --> WIK["_IK_signal: GaitPlanner + Kinematics"]
        WS --> WOL["_open_loop_signal: sinusoidal + offsets"]
        WIK --> W12["12 motor angles"]
        WOL --> W12
    end

    subgraph "RexGoEnv (go_env.py)"
        GA["action: ol→8D"] --> GS["_signal(t, action)"]
        GS --> GOL["_open_loop_signal: walk-pattern base"]
        GOL --> G12["12 motor angles"]
        G12 --> GGoal["goal marker (cube_small.urdf)"]
    end
```

Sources: [rex_gym/envs/gym/go_env.py](), system architecture diagrams

---

## Shared Design Patterns

Both environments follow the patterns established by `RexGymEnv` (see [Base Environment](#3.2)):

| Pattern | Walk | Go |
|---|---|---|
| Soft reset (`hard_reset=False`) | ✓ | ✓ |
| Accurate motor model | ✓ | ✓ |
| Motor overheat protection | ✓ | ✓ |
| Target position randomization | ✓ | ✓ |
| `_stay_still` braking state | ✓ | ✓ |
| Episode budget (`num_steps_to_log`) | 2000 steps | 2000 steps |

---

## Signal Type Summary

```mermaid
flowchart LR
    subgraph "IK Mode (walk only)"
        IK_A["action[0,1] ∈ ±0.4"] --> IK_R["ramp coefficients"]
        IK_R --> GP["GaitPlanner.loop()"]
        GP --> KIN["Kinematics.solve()"]
        KIN --> IK_M["12 motor angles"]
    end

    subgraph "Open-Loop Mode (walk + go)"
        OL_A["action[0..7] ∈ ±0.01"] --> OL_S["sinusoidal base\nl_a=0.1, f_a=0.2\nperiod=1/8"]
        OL_S --> OL_P["pose = base + action_offsets"]
        OL_P --> OL_M["init_pose + pose → 12 motor angles"]
    end
```

Sources: [rex_gym/envs/gym/walk_env.py:246-315]()

---

# Page: Turn Environment

# Turn Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/gallop_ik.gif](images/gallop_ik.gif)
- [images/turn_ik.gif](images/turn_ik.gif)
- [images/turn_ol.gif](images/turn_ol.gif)
- [rex_gym/envs/gym/turn_env.py](rex_gym/envs/gym/turn_env.py)

</details>



This page documents `RexTurnEnv`, the gym environment for the turning-on-the-spot task. It covers the task definition, reset and orientation initialization logic, the IK and open-loop signal pipelines, goal detection, the delayed termination mechanism, and the reward function. For an overview of how all six environments relate to each other, see [Gym Environments](#3). For the base class that `RexTurnEnv` extends, see [Base Environment](#3.2). For the IK/OL control mode distinction, see [Control Modes: IK and Open Loop](#3.3).

---

## Task Overview

`RexTurnEnv` trains Rex to rotate in place until it faces a target orientation. The robot starts at a randomized yaw angle and must turn either clockwise or counterclockwise to reach a randomly drawn target yaw. A small cube is placed in the simulation at the angular position corresponding to the target orientation, acting as a visual goal marker.

The episode ends when Rex reaches the target orientation (within a 0.01 radian tolerance) and holds it for a 1-second delay period.

| Property | Value |
|---|---|
| File | `rex_gym/envs/gym/turn_env.py` |
| Class | `RexTurnEnv` |
| Base class | `RexGymEnv` |
| Signal types supported | `ik`, `ol` |
| Action space dimension | 2 (both `ik` and `ol`) |
| Action bound | ±0.01 |
| Goal | Reach `target_orient` yaw angle |
| Fall threshold | dot product with up-vector < 0.85 |

Sources: [rex_gym/envs/gym/turn_env.py:1-50]()

---

## Class Structure and Key Attributes

**Class structure diagram showing `RexTurnEnv` attributes and methods:**

```mermaid
classDiagram
    class RexGymEnv {
        +step()
        +reset()
        +_transform_action_to_motor_command()
        +_reward()
        +is_fallen()
    }

    class RexTurnEnv {
        +_signal_type: str
        +_gait_planner: GaitPlanner
        +_kinematics: Kinematics
        +_target_orient: float
        +_init_orient: float
        +_random_orient_target: bool
        +_random_orient_start: bool
        +clockwise: bool
        +goal_reached: bool
        +_stay_still: bool
        +is_terminating: bool
        +end_time: float
        +_cube: int

        +reset()
        +_solve_direction()
        +_check_target_position()
        +_terminate_with_delay()
        +_transform_action_to_motor_command()
        +_signal()
        +_IK_signal()
        +_open_loop_signal()
        +_evaluate_base_stage_coeff()
        +_evaluate_gait_stage_coeff()
        +_load_cube()
        +is_fallen()
        +_reward()
        +_get_observation()
        +setup_ui()
    }

    RexGymEnv <|-- RexTurnEnv
    RexTurnEnv --> GaitPlanner
    RexTurnEnv --> Kinematics
```

Sources: [rex_gym/envs/gym/turn_env.py:20-128]()

---

## Constructor Parameters

`RexTurnEnv.__init__` accepts two turn-specific parameters in addition to the standard `RexGymEnv` parameters:

| Parameter | Default | Description |
|---|---|---|
| `target_orient` | `None` | Target yaw in radians. If `None`, randomized each reset. |
| `init_orient` | `None` | Starting yaw in radians. If `None`, randomized each reset. |
| `signal_type` | `"ik"` | `"ik"` for GaitPlanner+Kinematics, `"ol"` for open-loop sinusoidal. |
| `mark` | `"base"` | URDF variant to load. |

The action space is always 2-dimensional regardless of signal type, with bounds ±0.01.

The constructor initializes a `GaitPlanner("walk")` and `Kinematics()` instance, which are used by the IK path. The `_random_orient_target` and `_random_orient_start` flags track whether orientation values have been randomly assigned, ensuring they are re-randomized on each episode reset.

Sources: [rex_gym/envs/gym/turn_env.py:30-128]()

---

## Reset Logic and Orientation Initialization

**Sequence of operations in `reset()`:**

```mermaid
sequenceDiagram
    participant caller as "Trainer / PolicyPlayer"
    participant env as "RexTurnEnv.reset()"
    participant base as "RexGymEnv.reset()"
    participant pybullet as "PyBullet"

    caller->>env: "reset()"
    env->>env: "clear goal_reached, is_terminating, _stay_still"
    env->>env: "select init_pose (stand or stand_ol)"
    env->>base: "super().reset(initial_motor_angles, reset_duration=0.5)"
    base-->>env: "done"
    env->>env: "randomize _target_orient if not set"
    env->>env: "randomize _init_orient if not set"
    env->>env: "_solve_direction() → clockwise"
    env->>env: "_load_cube(_target_orient)"
    env->>pybullet: "resetBasePositionAndOrientation(quadruped, position, q)"
    env-->>caller: "_get_observation()"
```

`target_orient` and `init_orient` are each drawn uniformly from `[0.2, 6.0]` radians when not externally set. Once randomized, `_random_orient_target` and `_random_orient_start` are set to `True`, ensuring they continue to be re-randomized on subsequent resets even if the caller originally passed explicit values.

Sources: [rex_gym/envs/gym/turn_env.py:129-160]()

---

## Direction Resolution: `_solve_direction`

The method `_solve_direction` determines whether Rex should turn clockwise or counterclockwise given the current `_init_orient` and `_target_orient`. It chooses the shorter arc around the unit circle:

```mermaid
flowchart TD
    A["_solve_direction()"]
    B["diff = abs(_init_orient - _target_orient)"]
    C{"_init_orient < _target_orient?"}
    D{"diff > 3.14?"}
    E{"diff < 3.14?"}
    F["clockwise = True"]
    G["clockwise = False"]

    A --> B --> C
    C -- "Yes" --> D
    C -- "No" --> E
    D -- "Yes" --> F
    D -- "No" --> G
    E -- "Yes" --> F
    E -- "No" --> G
```

The threshold of 3.14 (≈ π) represents the halfway point around the circle. If the naive angular difference is more than π, the shorter path goes the other way.

This method is called both during `reset()` (to set `self.clockwise`) and again inside `_open_loop_signal` on every step to re-evaluate the current direction (since the OL path does not cache it).

Sources: [rex_gym/envs/gym/turn_env.py:313-322]()

---

## Action-to-Motor-Command Pipeline

`_transform_action_to_motor_command` is the central dispatch method called on every environment step. Its logic:

1. If `_stay_still` is active, call `_terminate_with_delay` and return `init_pose` (no movement).
2. Otherwise, get the current simulation time `t`.
3. Call `_check_target_position(t)` to test whether the goal has been reached.
4. Call `_signal(t, action)` to compute the 12-joint motor command.
5. Pass the result through `super()._transform_action_to_motor_command(action)` for base-class processing.

**Call graph for `_transform_action_to_motor_command`:**

```mermaid
flowchart TD
    step["RexGymEnv.step()"]
    transform["RexTurnEnv._transform_action_to_motor_command(action)"]
    stay["return init_pose\n(self._stay_still == True)"]
    delay["_terminate_with_delay(t)"]
    check["_check_target_position(t)"]
    signal["_signal(t, action)"]
    ik["_IK_signal(t, action)"]
    ol["_open_loop_signal(t, action)"]
    super["super()._transform_action_to_motor_command(action)"]

    step --> transform
    transform -- "_stay_still" --> delay
    delay --> stay
    transform -- "not _stay_still" --> check
    check --> signal
    signal -- "signal_type==ik" --> ik
    signal -- "signal_type==ol" --> ol
    ik --> super
    ol --> super
    super --> step
```

Sources: [rex_gym/envs/gym/turn_env.py:338-346]()

---

## IK Signal Path (`_IK_signal`)

When `signal_type='ik'`, the agent's 2-element action vector is added to the gait planner's `step_rotation` and `step_period` parameters. The base body position and orientation are additionally modulated by sigmoid and ramp stage coefficients.

**Stage coefficient functions:**

| Function | Shape | Purpose |
|---|---|---|
| `_evaluate_base_stage_coeff(t, width=1.5)` | Sigmoid | Smoothly ramps the body position/orientation offsets to their full values |
| `_evaluate_gait_stage_coeff(t)` | Ramp to 1.0 at t=0.8 | Scales the rotation speed during gait ramp-up |

The IK path computes motor angles as follows:

1. Evaluate `base_pos_coeff` and `gait_stage_coeff` from the current time.
2. Compute `step_dir_value = -0.5 * gait_stage_coeff`, negated if turning clockwise.
3. Assemble `position`, `orientation`, `step_length`, `step_rotation`, `step_angle`, `step_period` arrays.
4. Call `self._gait_planner.loop(step_length, step_angle, step_rotation, step_period, 1.0)` → 4×3 foot frames.
5. Call `self._kinematics.solve(orientation, position, frames)` → per-leg joint angles.
6. Flatten into a 12-element motor signal.

The RL agent modulates `step_rotation` via `action[0]` and `step_period` via `action[1]`.

Sources: [rex_gym/envs/gym/turn_env.py:239-269]()

---

## Open-Loop Signal Path (`_open_loop_signal`)

When `signal_type='ol'`, the motor command is constructed by adding a hand-crafted pose offset to the `stand_ol` init pose. The offset encodes a two-phase stepping pattern that produces rotation.

The pose dictionary defines four named pose arrays (`left_0`, `left_1`, `right_0`, `right_1`), each 12 elements (one per motor). Phase alternates based on `int(t / period) % 2`, where `period = STEP_PERIOD = 0.1` seconds.

| Phase index | Clockwise | Counterclockwise |
|---|---|---|
| 0 | `right_0` | `left_0` |
| 1 | `right_1` | `left_1` |

The RL agent influences the pose via:
- `action[0]` → added to the `swing` parameter (foot lift)
- `action[1]` → added to the `swipe` parameter (lateral foot displacement)

Both actions shift the default values of `swing=0.03` and `swipe=0.05`.

Sources: [rex_gym/envs/gym/turn_env.py:271-311]()

---

## Goal Detection and Termination

### `_check_target_position`

Called each step. Reads the current base yaw from PyBullet via `GetBaseOrientation()` and converts it to Euler angles. Negative yaw values are shifted by 2π to keep the range consistent with `[0, 2π]`.

Goal condition: `abs(_target_orient - current_z) <= 0.01` radians.

When triggered:
- Sets `goal_reached = True`
- Records `self.end_time = t`
- Sets `is_terminating = True`

### `_terminate_with_delay`

Once the goal is reached, `_stay_still` causes `_transform_action_to_motor_command` to return `init_pose` each step. The `_terminate_with_delay` method checks whether `current_t - end_time >= 1.0` seconds. When this condition is met, it sets `env_goal_reached = True`, which signals the episode to end cleanly.

This 1-second delay allows the physics simulation to confirm the robot has genuinely stopped at the target orientation rather than passing through it.

```mermaid
stateDiagram-v2
    [*] --> "Turning": "reset()"
    "Turning" --> "Goal reached": "_check_target_position: abs(target - current) <= 0.01"
    "Goal reached" --> "Standing still": "_stay_still = True\nreturn init_pose"
    "Standing still" --> "Episode done": "_terminate_with_delay: t - end_time >= 1.0s\nenv_goal_reached = True"
    "Episode done" --> [*]
    "Turning" --> "Fallen": "is_fallen() → dot < 0.85"
    "Fallen" --> [*]
```

Sources: [rex_gym/envs/gym/turn_env.py:324-346]()

---

## Fall Detection

`is_fallen` checks the robot's up-vector against the world vertical:

```
orientation = rex.GetBaseOrientation()
rot_mat = pybullet_client.getMatrixFromQuaternion(orientation)
local_up = rot_mat[6:]   # third row of rotation matrix
fallen = dot([0,0,1], local_up) < 0.85
```

The threshold of 0.85 corresponds to approximately a 32° tilt from upright.

Sources: [rex_gym/envs/gym/turn_env.py:348-360]()

---

## Reward Function

The reward function penalizes lateral and forward displacement from the starting position. Since the task is to rotate in place, the robot should not translate:

```
position_penalty = 0.035 - abs(base_x) - abs(base_y)
reward = position_penalty
```

The constant `0.035` acts as a small positive baseline reward when the robot stays near its original position. Lateral or forward drift reduces the reward proportionally. There is no direct reward signal for the heading angle—the incentive to reach the target comes from episode continuation and the `env_goal_reached` termination bonus handled at the training level.

Sources: [rex_gym/envs/gym/turn_env.py:362-367]()

---

## Goal Cube Marker

The `_load_cube` method places a `cube_small.urdf` object at the angular position corresponding to `target_orient`. The cube is positioned on a unit circle around the origin, elevated at `z=1`:

```
x = cos(angle + π)
y = sin(angle + π)
position = [x, y, 1]
```

The `+ π` offset ensures the cube appears in the direction Rex should face, accounting for coordinate conventions. On each `reset()`, if a cube already exists in `_companion_obj`, it is removed before placing a new one.

The `cube_small.urdf` asset is documented in [URDF and Simulation Assets](#4.6).

Sources: [rex_gym/envs/gym/turn_env.py:369-378]()

---

## Observation Space

`_get_observation` returns a 4-element vector:

| Index | Value | Bound |
|---|---|---|
| 0 | Base roll | ±2π |
| 1 | Base pitch | ±2π |
| 2 | Roll rate | ±2π / time_step |
| 3 | Pitch rate | ±2π / time_step |

Notably, the yaw angle (heading) is **not** included in the observation. The agent must learn the turning behavior indirectly from roll/pitch stability signals and the reward penalty on displacement. This is consistent with the approach used in the IK path, where turning direction is computed deterministically by `_solve_direction` from the known start and target orientations.

Sources: [rex_gym/envs/gym/turn_env.py:396-418]()

---

## Debug UI (IK mode)

When `render=True` and `debug=True`, `setup_ui` adds PyBullet slider controls to the simulation window. These sliders expose the full IK parameter set at runtime:

| Slider | Range | Default |
|---|---|---|
| `base_x` | range bounds | 0.009 |
| `base_y` | range bounds | range default |
| `base_z` | range bounds | range default |
| `roll` | range bounds | range default |
| `pitch` | range bounds | range default |
| `yaw` | range bounds | range default |
| `step_length` | -0.7 to 0.7 | 0.02 |
| `step_rotation` | -1.5 to 1.5 | 0.5 |
| `step_angle` | -180 to 180 | 0.0 |
| `step_period` | 0.2 to 0.9 | 0.75 |

The `_read_inputs` method reads these sliders and substitutes their values in place of the programmatic defaults within `_IK_signal`. This path is only active when both `_is_render` and `_is_debug` are `True`.

Sources: [rex_gym/envs/gym/turn_env.py:162-211]()

---

## Summary: IK vs OL Signal Paths

```mermaid
flowchart LR
    action["action[0], action[1]"]

    subgraph "IK path (_IK_signal)"
        direction TB
        ik_rot["step_rotation = base_value + action[0]"]
        ik_per["step_period = base_value + action[1]"]
        gait["GaitPlanner.loop()"]
        kin["Kinematics.solve()"]
        ik_out["12 joint angles"]
        ik_rot --> gait
        ik_per --> gait
        gait --> kin --> ik_out
    end

    subgraph "OL path (_open_loop_signal)"
        direction TB
        ol_swing["swing = 0.03 + action[0]"]
        ol_swipe["swipe = 0.05 + action[1]"]
        phase["phase = int(t/0.1) % 2"]
        dir["_solve_direction() → clockwise"]
        pose_sel["select pose array (right/left × phase)"]
        ol_out["stand_ol + pose_offset = 12 signals"]
        ol_swing --> pose_sel
        ol_swipe --> pose_sel
        phase --> pose_sel
        dir --> pose_sel
        pose_sel --> ol_out
    end

    action --> ik_rot
    action --> ik_per
    action --> ol_swing
    action --> ol_swipe
```

Sources: [rex_gym/envs/gym/turn_env.py:213-311]()

---

# Page: Standup Environment

# Standup Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rex_gym/envs/gym/standup_env.py](rex_gym/envs/gym/standup_env.py)

</details>



This page documents `RexStandupEnv`, the gym environment that trains Rex to stand up from a lying-down rest position. It covers the task definition, episode lifecycle, the brake-signal ramp mechanism, the height-based reward function, fall detection thresholds, and the observation and action spaces.

For the shared episode mechanics (physics loop, motor control, hard/soft reset) that all environments inherit, see the [Base Environment](#3.2). For the IK and open-loop control mode concepts referenced here, see [Control Modes: IK and Open Loop](#3.3). For a list of all registered environments, see [Environment Registration](#3.1).

---

## Task Overview

`RexStandupEnv` teaches Rex to transition from a prone rest pose to a stable upright stance. The episode begins with Rex lying flat, and the agent must command the robot to rise to a target base height of **z = 0.21 m** at XY position (0.0, 0.0).

Unlike other environments (gallop, walk, turn), this environment operates exclusively in **open-loop (`ol`) mode**. There is no IK path. The action space is also unusually narrow: a single scalar that modulates a fixed standing signal.

| Property | Value |
|---|---|
| Source file | `rex_gym/envs/gym/standup_env.py` |
| Class name | `RexStandupEnv` |
| Supported signal types | `ol` only |
| Action dimensions | 1 |
| Observation dimensions | 4 |
| Target base height | 0.21 m |
| Initial pose | `INIT_POSES['rest_position']` |
| Episode budget | 400 steps |
| Fall detection (roll threshold) | 0.3 rad |
| Fall detection (pitch threshold) | 0.5 rad |

Sources: [rex_gym/envs/gym/standup_env.py:1-50]()

---

## Class Hierarchy

**Class hierarchy for `RexStandupEnv`:**

```mermaid
graph TD
    gymEnv["gym.Env\n(OpenAI Gym)"]
    base["RexGymEnv\nenvs/rex_gym_env.py\n────────────────\nstep() / reset()\n_transform_action_to_motor_command()\n_reward() / _termination()"]
    standup["RexStandupEnv\nenvs/gym/standup_env.py\n────────────────\nreset() → rest_position\n_signal() brake ramp\n_reward() height target\nis_fallen() thresholds\n_get_observation() roll/pitch"]

    gymEnv --> base --> standup
```

Sources: [rex_gym/envs/gym/standup_env.py:17-27]()

---

## Constructor and Parameters

`RexStandupEnv.__init__` passes all physics parameters up to `RexGymEnv`. Notable fixed values set at construction:

[rex_gym/envs/gym/standup_env.py:76-107]()

| Parameter | Default | Notes |
|---|---|---|
| `signal_type` | `"ol"` | Only open-loop is supported |
| `accurate_motor_model_enabled` | `True` | Always enabled (passed to base) |
| `motor_overheat_protection` | `True` | Always enabled |
| `hard_reset` | `False` | Soft reset between episodes |
| `action_repeat` | 5 | Simulation steps per control step |
| `control_time_step` | 0.005 s | Physics timestep |
| `motor_kp` | 1.0 | Position gain |
| `motor_kd` | 0.02 | Derivative gain |

The action space is constructed as a 1-dimensional `Box` with bounds `[-0.1, 0.1]`:

[rex_gym/envs/gym/standup_env.py:99-101]()

---

## Episode Lifecycle

**Episode flow from reset to termination:**

```mermaid
sequenceDiagram
    participant Agent
    participant "RexStandupEnv" as Env
    participant "RexGymEnv" as Base
    participant "Rex" as Model

    Agent ->> Env: "reset()"
    Env ->> Base: "super().reset(initial_motor_angles=INIT_POSES['rest_position'], reset_duration=0.5)"
    Base ->> Model: "ApplyAction(rest_position for 0.5s)"
    Base -->> Agent: "observation [roll, pitch, roll_rate, pitch_rate]"

    loop "Each step (up to 400)"
        Agent ->> Env: "step(action)"
        Env ->> Env: "_transform_action_to_motor_command(action)"
        Env ->> Env: "_signal(t, action) → 12 motor angles"
        Env ->> Env: "_convert_from_leg_model()"
        Env ->> Base: "super()._transform_action_to_motor_command()"
        Base ->> Model: "Step(motor_angles)"
        Model -->> Env: "base position, roll, pitch"
        Env ->> Env: "_reward() → height reward"
        Env ->> Env: "_termination() → is_fallen()?"
        Env -->> Agent: "obs, reward, done, info"
    end
```

Sources: [rex_gym/envs/gym/standup_env.py:108-134]()

### Reset

[rex_gym/envs/gym/standup_env.py:108-111]()

`reset()` calls the base class reset with `initial_motor_angles=rex_constants.INIT_POSES['rest_position']` and `reset_duration=0.5`. This drives Rex into the rest (prone) pose over 0.5 simulated seconds before returning the first observation.

---

## Brake Signal and Action Pipeline

The signal pipeline is the core mechanism for this environment. The single agent action modulates a **brake multiplier** applied to the target standing pose during a brief ramp-up phase.

[rex_gym/envs/gym/standup_env.py:113-119]()

### `_signal(t, action)` logic

```
if t > 0.1:
    return INIT_POSES['stand']          # Full stand pose, no modification
else:
    t += 1                               # t is now in range [1.0, 1.1]
    return INIT_POSES['stand'] * ((.1 + action[0]) / t + 1.5)
```

| Phase | Condition | Output |
|---|---|---|
| Ramp phase | `t ≤ 0.1 s` | `stand_pose × (brake_factor + 1.5)` |
| Steady phase | `t > 0.1 s` | `stand_pose` (target angles directly) |

The term `(.1 + action[0]) / t` — where `t ∈ [1.0, 1.1]` after the offset — produces a small modulation. The constant offset of `1.5` scales the stand pose during the ramp phase, applying a transient overshot to initiate motion. Once elapsed time exceeds 0.1 s, the signal collapses to the plain stand pose.

The full action-to-motor command path:

**Action-to-motor command pipeline for `RexStandupEnv`:**

```mermaid
flowchart LR
    agent["Agent\naction: shape (1,)\nbounds [-0.1, 0.1]"]
    signal["_signal(t, action)\nreturns 12-element\nstand pose array"]
    leg["_convert_from_leg_model(leg_pose)\nidentity mapping:\nmotor_pose[i] = leg_pose[i]"]
    base["super()._transform_action_to_motor_command()\nbase class clipping/scaling"]
    motor["Rex.ApplyAction()\n12 motor angle targets"]

    agent --> signal --> leg --> base --> motor
```

Sources: [rex_gym/envs/gym/standup_env.py:113-134]()

Note: `_convert_from_leg_model` performs an identity copy — it maps `leg_pose[3i]`, `leg_pose[3i+1]`, `leg_pose[3i+2]` directly to the corresponding motor slots for all four legs. No IK transform is applied.

---

## Reward Function

[rex_gym/envs/gym/standup_env.py:151-167]()

The reward is entirely height-based. The target position is `[0.0, 0.0, 0.21]`.

**Computation steps:**

1. Compute Manhattan distance across all three axes to the target:
   ```
   position_reward = |t_x - x| + |t_y - y| + |t_z - z|
   ```

2. Apply sign and magnitude mapping:

| Condition | Reward formula | Interpretation |
|---|---|---|
| `distance < 0.1` | `1.0 - distance` | Positive reward near target |
| `distance ≥ 0.1` | `-distance` | Penalty proportional to distance |
| `base_z > 0.21` | `-1.0 - reward` | Extra penalty for overshooting height |

The reward reaches its maximum value of approximately **1.0** when Rex's base is within 0.1 m of the target position. A height overshoot (base rising above 0.21 m) inverts and amplifies the penalty.

---

## Termination Condition

[rex_gym/envs/gym/standup_env.py:136-149]()

`_termination()` delegates entirely to `is_fallen()`.

```python
def is_fallen(self):
    roll, pitch, _ = self.rex.GetTrueBaseRollPitchYaw()
    return math.fabs(roll) > 0.3 or math.fabs(pitch) > 0.5
```

| Axis | Threshold (radians) | Notes |
|---|---|---|
| Roll | 0.3 rad (~17°) | Tight — prevents lateral tipping |
| Pitch | 0.5 rad (~29°) | Looser — allows forward lean during standup |

The asymmetric thresholds reflect the task: some forward pitch is expected during the standup motion, but lateral roll indicates a loss of balance.

---

## Observation Space

[rex_gym/envs/gym/standup_env.py:185-207]()

The observation is a 4-element vector containing only orientation and angular rate information. No motor angles or positions are included.

| Index | Signal | Source method |
|---|---|---|
| 0 | Roll (rad) | `rex.GetBaseRollPitchYaw()` |
| 1 | Pitch (rad) | `rex.GetBaseRollPitchYaw()` |
| 2 | Roll rate (rad/s) | `rex.GetBaseRollPitchYawRate()` |
| 3 | Pitch rate (rad/s) | `rex.GetBaseRollPitchYawRate()` |

**Bounds:**

| Indices | Upper bound | Lower bound |
|---|---|---|
| 0–1 (angles) | `2π` | `-2π` |
| 2–3 (rates) | `2π / time_step` | `-(2π / time_step)` |

A separate `_get_true_observation()` method exists for logging/debugging. It reads from `GetTrueBaseRollPitchYaw()` and `GetTrueBaseRollPitchYawRate()` (bypassing any sensor noise model) but returns the same four-element structure.

Sources: [rex_gym/envs/gym/standup_env.py:169-207]()

---

## Summary: Key Methods

| Method | Role |
|---|---|
| `__init__` | Constructs env, sets 1D action space `[-0.1, 0.1]` |
| `reset()` | Soft-resets Rex to `INIT_POSES['rest_position']` over 0.5 s |
| `_signal(t, action)` | Brake ramp for `t ≤ 0.1 s`, then pure stand pose |
| `_convert_from_leg_model(leg_pose)` | Identity mapping from leg pose to 12 motor angles |
| `_transform_action_to_motor_command(action)` | Chains `_signal` → `_convert_from_leg_model` → base transform |
| `_reward()` | Manhattan distance to target `[0, 0, 0.21]`, height-gated sign |
| `_termination()` | Calls `is_fallen()` |
| `is_fallen()` | Returns `True` if `|roll| > 0.3` or `|pitch| > 0.5` |
| `_get_observation()` | Returns `[roll, pitch, roll_rate, pitch_rate]` |
| `_get_true_observation()` | Same structure, uses true (noiseless) sensor reads |

Sources: [rex_gym/envs/gym/standup_env.py:108-207]()

---

# Page: Poses Environment

# Poses Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rex_gym/envs/gym/poses_env.py](rex_gym/envs/gym/poses_env.py)
- [rex_gym/model/gait_planner.py](rex_gym/model/gait_planner.py)

</details>



This page covers `RexPosesEnv`, the gym environment for teaching the Rex robot to achieve static body poses. Unlike the locomotion environments (walk, gallop, turn), this environment focuses on holding and transitioning between static configurations of the robot's body — varying base position (x, y, z) and orientation (roll, pitch, yaw). It also includes a manual-control path via the PyBullet GUI.

For general base-class behavior (episode lifecycle, motor control, terrain loading), see [Base Environment](#3.2). For the IK/kinematics solver used here, see [Kinematics](#4.3). For how environments are registered, see [Environment Registration](#3.1).

---

## Class Overview

`RexPosesEnv` is defined in [rex_gym/envs/gym/poses_env.py]() and extends `RexGymEnv`.

**Key characteristics:**

| Property | Value |
|---|---|
| File | `rex_gym/envs/gym/poses_env.py` |
| Class | `RexPosesEnv` |
| Signal type | IK only (`signal_type='ik'`) |
| Action dimension | 1 |
| Action bounds | `[-0.1, 0.1]` |
| Observation dimension | 4 |
| Reward | Always `1.0` while standing |
| Fall detection | Always `False` |

The single action dimension controls the ramp duration of each pose transition (see [Stage Coefficient Ramp](#stage-coefficient-ramp) below).

**Sources:** [rex_gym/envs/gym/poses_env.py:21-125]()

---

## Observation and Action Spaces

### Observation

The observation vector has four elements, identical in both the noisy `_get_observation()` and ground-truth `_get_true_observation()` paths:

| Index | Value |
|---|---|
| 0 | Base roll (radians) |
| 1 | Base pitch (radians) |
| 2 | Roll rate (radians/s) |
| 3 | Pitch rate (radians/s) |

Bounds: `[-2π, 2π]` for angles, `[-2π/timestep, 2π/timestep]` for rates.

### Action Space

The action space is a 1-D `Box` in `[-0.1, 0.1]`. This single scalar is consumed by `_evaluate_stage_coefficient()` to modulate how quickly the robot ramps to a target pose value. It does **not** directly encode a motor angle.

**Sources:** [rex_gym/envs/gym/poses_env.py:115-117](), [rex_gym/envs/gym/poses_env.py:295-309]()

---

## Pose Queue and Reset Logic

At each call to `reset()`, the environment selects which body-pose dimension to target for the coming episode. There are two modes:

### Automatic Mode (training)

When no explicit pose overrides are passed at construction (`base_y`, `base_z`, `base_roll`, `base_pitch`, `base_yaw` are all `None`), the environment cycles through poses using a rotating `deque`. On each reset:

1. Pop `next_pose` from the left of `self._queue`.
2. Re-append it to the right (rotation).
3. Draw a random `target_value` uniformly from the pose's `[min, max]` range in `self._ranges`.

This ensures every pose dimension is visited in round-robin order across episodes.

### Explicit Override Mode (evaluation / scripted)

When one or more pose overrides are non-zero at construction, `fill_next_pose_and_target()` determines `next_pose` and `target_value` from the constructor arguments in this priority order: `base_y` → `base_z` → `roll` → `pitch` → `yaw`.

### Manual UI Mode (rendering)

When `render=True`, the first call to `reset()` calls `setup_ui_params()`, which creates six PyBullet debug sliders (one per degree of freedom). From that point on, `manual_control` is set to `True` and the slider values are read live each step rather than using the queue.

**Pose queue rotation diagram:**

```mermaid
sequenceDiagram
    participant Env as "RexPosesEnv"
    participant Queue as "self._queue (deque)"
    participant Ranges as "self._ranges"

    Env->>Queue: "popleft() → next_pose"
    Env->>Queue: "append(next_pose)"
    Env->>Ranges: "uniform(ranges[next_pose][0], ranges[next_pose][1])"
    Ranges-->>Env: "target_value"
    Env->>Env: "self.values = self._ranges.copy()"
```

**Sources:** [rex_gym/envs/gym/poses_env.py:152-170](), [rex_gym/envs/gym/poses_env.py:172-187]()

---

## Stage Coefficient Ramp

`_evaluate_stage_coefficient(current_t, action, end_t=0.0)` implements a linear ramp that prevents the robot from snapping instantaneously to a target pose.

[rex_gym/envs/gym/poses_env.py:189-196]()

The ramp threshold `p` is computed as:

```
p = 0.8 + action[0]
```

Given `action[0] ∈ [-0.1, 0.1]`, `p` ranges from `0.7` to `0.9`.

**Behavior:**

| Condition | Return value |
|---|---|
| `end_t ≤ current_t ≤ p + end_t` | `current_t` (linearly grows) |
| `current_t > p + end_t` | `1.0` (fully at target) |

The `staged_value` applied to the active pose dimension each step is:

```
staged_value = target_value × stage_coeff
```

This means the pose interpolates from `0` toward `target_value` over the ramp window, then holds `target_value` for the remainder of the episode.

**Sources:** [rex_gym/envs/gym/poses_env.py:189-204]()

---

## Signal Generation and Motor Command Pipeline

`_transform_action_to_motor_command(action)` is the extension point called each step. The pipeline is IK-only — there is no open-loop sinusoidal mode.

**Pipeline diagram:**

```mermaid
flowchart TD
    A["agent action\n(shape: 1)"] --> B["_signal(t, action)"]
    B --> C{"manual_control?"}
    C -->|"False"| D["_evaluate_stage_coefficient(t, action)"]
    D --> E["staged_value = target_value × stage_coeff"]
    E --> F["update self.values[next_pose]"]
    F --> G["build position array\n[base_x, base_y, base_z]"]
    F --> H["build orientation array\n[roll, pitch, yaw]"]
    C -->|"True"| I["_read_inputs()\nread PyBullet sliders"]
    I --> G
    I --> H
    G --> J["Kinematics().solve(orientation, position)"]
    H --> J
    J --> K["fr_angles, fl_angles, rr_angles, rl_angles\n(12 joint angles)"]
    K --> L["_convert_from_leg_model()\n→ motor_pose (shape: 12)"]
    L --> M["super()._transform_action_to_motor_command(action)\napply PD control via MotorModel"]
    M --> N["12 motor torque/angle commands"]
```

**Sources:** [rex_gym/envs/gym/poses_env.py:198-257]()

### `_signal(t, action)`

[rex_gym/envs/gym/poses_env.py:198-225]()

- Computes `stage_coeff` and updates `self.values[next_pose]` with the ramped value.
- Assembles `position = [base_x, base_y, base_z]` and `orientation = [roll, pitch, yaw]` from `self.values`.
- Instantiates `Kinematics()` and calls `kinematics.solve(orientation, position)`, returning per-leg angle triplets.
- Returns a flat 12-element list ordered as: FL, FR, RL, RR (3 joints each).

### `_convert_from_leg_model(leg_pose)`

[rex_gym/envs/gym/poses_env.py:244-251]()

A direct 1:1 copy from the 12-element leg-angle list into a `motor_pose` array. No reordering or transformation is performed.

---

## Manual UI Control Path

When running with `render=True`, `setup_ui_params()` registers six PyBullet debug sliders:

| Slider name | Range source |
|---|---|
| `base_x` | `self._ranges["base_x"]` |
| `base_y` | `self._ranges["base_y"]` |
| `base_z` | `self._ranges["base_z"]` |
| `roll` | `self._ranges["roll"]` |
| `pitch` | `self._ranges["pitch"]` |
| `yaw` | `self._ranges["yaw"]` |

Each tuple in `self._ranges` is `(min, max, default)`. The default value initializes the slider.

[rex_gym/envs/gym/poses_env.py:126-150]()

When `manual_control = True`, `_signal()` calls `_read_inputs()` instead of computing staged values. `_read_inputs()` calls `self._pybullet_client.readUserDebugParameter()` for each of the six slider handles, assembling live `position` and `orientation` arrays that are passed directly to `Kinematics().solve()`.

[rex_gym/envs/gym/poses_env.py:227-242]()

This path bypasses the pose queue, the ramp function, and the target value entirely — the robot simply tracks whatever the user sets with the sliders in real time.

**UI vs. training control path:**

```mermaid
flowchart LR
    subgraph "Training (render=False)"
        Q["_queue deque\n(pose rotation)"] --> NP["next_pose, target_value"]
        NP --> SC["_evaluate_stage_coefficient()\n(ramp)"]
        SC --> KS["Kinematics.solve()"]
    end

    subgraph "Rendering (render=True)"
        SL["PyBullet debug sliders\n(base_x, base_y, base_z,\nroll, pitch, yaw)"] --> RI["_read_inputs()"]
        RI --> KS2["Kinematics.solve()"]
    end

    KS --> MC["motor commands\n(12 joints)"]
    KS2 --> MC
```

**Sources:** [rex_gym/envs/gym/poses_env.py:126-168](), [rex_gym/envs/gym/poses_env.py:227-242]()

---

## Reward Function

[rex_gym/envs/gym/poses_env.py:267-269]()

```python
def _reward(self):
    # positive reward as long as rex stands
    return 1.0
```

The reward is unconditionally `1.0` every step. There is no distance-to-target term, no energy penalty, and no pose-error term. The policy is rewarded simply for surviving (not terminating).

---

## Fall Detection

[rex_gym/envs/gym/poses_env.py:259-265]()

`is_fallen()` always returns `False`. The poses environment never terminates an episode due to the robot falling. The episode ends only when the step budget (`num_steps_to_log`, default 1000) is exhausted.

This is consistent with the always-positive reward — since there is no penalty for any orientation, the robot is never considered to have failed.

---

## Constructor Parameters

The constructor signature mirrors other environments with the addition of explicit pose overrides:

| Parameter | Default | Purpose |
|---|---|---|
| `signal_type` | `'ik'` | Must be `'ik'`; OL mode is not supported |
| `base_y` | `None` | Override: fix target base_y offset |
| `base_z` | `None` | Override: fix target base_z height |
| `base_roll` | `None` | Override: fix target roll |
| `base_pitch` | `None` | Override: fix target pitch |
| `base_yaw` | `None` | Override: fix target yaw |
| `mark` | `'base'` | URDF variant to load |
| `on_rack` | `False` | Suspend robot for visualization |

When any pose override is non-`None` and non-zero, `fill_next_pose_and_target()` is used instead of the queue on each reset.

**Sources:** [rex_gym/envs/gym/poses_env.py:35-113]()

---

# Page: Environment Wrappers

# Environment Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rex_gym/agents/tools/wrappers.py](rex_gym/agents/tools/wrappers.py)
- [rex_gym/cli/entry_point.py](rex_gym/cli/entry_point.py)
- [rex_gym/envs/gym/walk_env.py](rex_gym/envs/gym/walk_env.py)
- [rex_gym/playground/policy_player.py](rex_gym/playground/policy_player.py)
- [rex_gym/playground/trainer.py](rex_gym/playground/trainer.py)

</details>



This page documents the wrapper classes defined in `rex_gym/agents/tools/wrappers.py`. These wrappers modify or extend the behavior of OpenAI Gym-compatible environments without altering the environments themselves. They are applied by the `Trainer` during batch training to prepare environments for use with the PPO algorithm.

This page does not cover the gym environments themselves (see [Gym Environments](#3)) or the Trainer that applies the wrappers (see [Trainer](#5.1)).

---

## Overview

All wrapper classes follow the same structural convention: they accept an `env` in their constructor, store it as `self._env`, and delegate unknown attribute access to the wrapped environment via `__getattr__`. This makes them composable — wrappers can be stacked on top of one another.

**Composition pattern used in training** (`rex_gym/playground/trainer.py`, `_create_environment`):

[rex_gym/playground/trainer.py:47-53]()

The standard training wrapper stack, applied in order:

```
gym.make(config.env)
  → LimitDuration(env, config.max_length)
  → RangeNormalize(env)
  → ClipAction(env)
  → ConvertTo32Bit(env)
```

For parallel training, each fully-wrapped environment is additionally passed to `ExternalProcess` via `utility.define_batch_env`.

---

## Wrapper Stack Diagram (Training Path)

**Wrapper composition during batch training**

```mermaid
graph TD
    raw["gym.make(config.env)\nRaw Gym Environment"]
    ld["LimitDuration\nEnds episode after N steps"]
    rn["RangeNormalize\nScales obs/actions to [-1, 1]"]
    ca["ClipAction\nExpands action_space to (-inf, inf)\nClips before forwarding"]
    c32["ConvertTo32Bit\nCasts float64→float32, int64→int32"]
    ep["ExternalProcess\nRuns wrapped env in subprocess"]
    ppo["PPO Training Loop"]

    raw --> ld --> rn --> ca --> c32 --> ep --> ppo
```

Sources: [rex_gym/agents/tools/wrappers.py:1-545](), [rex_gym/playground/trainer.py:31-53]()

---

## Wrapper Reference

### `AutoReset`

[rex_gym/agents/tools/wrappers.py:27-47]()

Automatically resets the environment at the start of a step call if the previous episode ended with `done=True`. This avoids the need for the caller to manually detect and handle episode boundaries.

| Method | Behavior |
|--------|----------|
| `step(action)` | If `done` from last step: calls `reset()` and returns `(obs, 0.0, False, {})`. Otherwise calls `env.step(action)`. |
| `reset()` | Calls `env.reset()`, sets internal `_done = False`. |

**Note:** When the reset path is taken inside `step`, the `action` argument is ignored for that call.

---

### `ActionRepeat`

[rex_gym/agents/tools/wrappers.py:50-68]()

Repeats a single agent action for `amount` consecutive environment steps, accumulating rewards. Stops early if `done` is signaled.

| Parameter | Type | Description |
|-----------|------|-------------|
| `env` | gym.Env | Environment to wrap |
| `amount` | int | Number of times to repeat each action |

| Method | Behavior |
|--------|----------|
| `step(action)` | Loops `env.step(action)` up to `amount` times, sums `reward`. Returns last `(observ, total_reward, done, info)`. |

---

### `RandomStart`

[rex_gym/agents/tools/wrappers.py:71-90]()

At the beginning of each episode, takes a random number (0 to `max_steps`) of random actions before returning control to the agent. This helps diversify the initial state distribution.

| Parameter | Type | Description |
|-----------|------|-------------|
| `env` | gym.Env | Environment to wrap |
| `max_steps` | int | Upper bound on random steps |

| Method | Behavior |
|--------|----------|
| `reset()` | Calls `env.reset()`, then steps with `action_space.sample()` for a random count. If `done` is hit during random steps, recursively calls `self.reset()`. |

---

### `FrameHistory`

[rex_gym/agents/tools/wrappers.py:93-151]()

Augments observations with past observations from a ring buffer. Requires index `0` to be in `past_indices` (the current frame). Can either stack or flatten the selected frames.

| Parameter | Type | Description |
|-----------|------|-------------|
| `env` | gym.Env | Environment to wrap |
| `past_indices` | list of int | Time offsets from current step to include (must include `0`) |
| `flatten` | bool | If `True`, concatenate past observations into 1D; if `False`, stack into a new leading dimension |

**`observation_space` property:** Returns a new `gym.spaces.Box` whose shape reflects the additional history dimension.

**Internal state:**

- `_buffer`: NumPy array of shape `(capacity, *obs_shape)`, filled with the reset observation initially.
- `_step`: Running step counter (modulo `capacity`) for ring buffer indexing.

| Method | Behavior |
|--------|----------|
| `step(action)` | Calls `env.step`, writes new observation into `_buffer`, returns selected frames. |
| `reset()` | Calls `env.reset`, fills `_buffer` with the reset observation repeated `capacity` times. |
| `_select_frames()` | Computes buffer indices for each entry in `past_indices` and returns the corresponding observations. |

---

### `FrameDelta`

[rex_gym/agents/tools/wrappers.py:154-180]()

Replaces the raw observation with the difference between the current and previous observation. On `reset`, returns the raw observation and caches it.

**`observation_space` property:** Adjusts bounds to `[low - high, high - low]` to reflect the valid difference range.

| Method | Behavior |
|--------|----------|
| `step(action)` | Returns `observ - self._last` as the observation; updates `_last`. |
| `reset()` | Returns raw observation; caches it as `_last`. |

---

### `RangeNormalize`

[rex_gym/agents/tools/wrappers.py:183-245]()

Scales observations and/or actions between their declared bounds to the range `[-1, 1]`. Both normalization directions are individually optional and conditioned on whether the space has finite bounds.

| Parameter | Type | Description |
|-----------|------|-------------|
| `env` | gym.Env | Environment to wrap |
| `observ` | bool or None | `True` to require, `False` to disable, `None` to auto-detect |
| `action` | bool or None | Same as `observ` but for actions |

**Normalization formulae:**

| Direction | Formula |
|-----------|---------|
| Observation → `[-1, 1]` | `2 * (obs - low) / (high - low) - 1` |
| Action `[-1, 1]` → original | `(action + 1) / 2 * (high - low) + low` |

**`observation_space` and `action_space` properties:** Return `Box(-1, 1, shape)` when normalization is active for that space.

**Used in training:** `RangeNormalize(env)` is called with no explicit `observ`/`action` arguments, so both default to `None` (auto-detect from space finiteness).

---

### `ClipAction`

[rex_gym/agents/tools/wrappers.py:248-265]()

Clips actions to the wrapped environment's declared action space before forwarding them. Simultaneously exposes an unbounded `action_space` (`(-inf, inf)`) to upstream callers, so that the PPO algorithm is not constrained to sample within bounds.

**`action_space` property:** Returns `Box(-inf, inf, shape)`.

| Method | Behavior |
|--------|----------|
| `step(action)` | Clips `action` to `[env.action_space.low, env.action_space.high]`, then calls `env.step`. |

---

### `LimitDuration`

[rex_gym/agents/tools/wrappers.py:268-291]()

Enforces a hard episode length limit. When the step count reaches `duration`, it forces `done = True` regardless of the environment's own termination signal.

| Parameter | Type | Description |
|-----------|------|-------------|
| `env` | gym.Env | Environment to wrap |
| `duration` | int | Maximum number of steps per episode |

| Method | Behavior |
|--------|----------|
| `step(action)` | Raises `RuntimeError` if called before `reset()`. Increments `_step`; sets `done = True` and `_step = None` when limit is reached. |
| `reset()` | Sets `_step = 0`, calls `env.reset()`. |

**Used in training:** Applied only when `config.max_length` is set — see [PPO Configuration](#5.2) for per-task values.

---

### `ExternalProcess`

[rex_gym/agents/tools/wrappers.py:294-458]()

Runs the wrapped environment in a separate `multiprocessing.Process`, enabling lock-free parallelism for batch environment stepping. Communication between the main process and the worker uses a `multiprocessing.Pipe`.

**Message types** (integer constants):

| Constant | Value | Direction | Meaning |
|----------|-------|-----------|---------|
| `_ACTION` | 1 | main → worker | Call `env.step(action)` |
| `_RESET` | 2 | main → worker | Call `env.reset()` |
| `_CLOSE` | 3 | main → worker | Shut down the worker |
| `_ATTRIBUTE` | 4 | main → worker | Access an attribute |
| `_TRANSITION` | 5 | worker → main | Result of `step` |
| `_OBSERV` | 6 | worker → main | Result of `reset` |
| `_EXCEPTION` | 7 | worker → main | Exception in worker |
| `_VALUE` | 8 | worker → main | Attribute value |

| Method | Key Behavior |
|--------|--------------|
| `step(action, blocking=True)` | Sends `_ACTION`. If `blocking=True`, waits for `_TRANSITION`; otherwise returns a callable. |
| `reset(blocking=True)` | Sends `_RESET`. If `blocking=True`, waits for `_OBSERV`; otherwise returns a callable. |
| `close()` | Sends `_CLOSE`, closes pipe, joins process. Registered with `atexit`. |
| `__getattr__(name)` | Sends `_ATTRIBUTE`, receives `_VALUE`. Slow — avoid in hot paths. |
| `observation_space` | Cached property; fetches from worker on first access. |
| `action_space` | Cached property; fetches from worker on first access. |

**Worker loop** (`_worker`): Polls the pipe with a 0.1-second timeout (allowing keyboard interrupt propagation), dispatches messages to the local env instance, and sends results back. Exceptions are caught, serialized as tracebacks, and sent as `_EXCEPTION` messages.

**Platform note:** In `trainer.py`, `ExternalProcess` is disabled on Windows (`enable_processes = False`) due to `multiprocessing` limitations on that platform.

[rex_gym/playground/trainer.py:135-137]()

---

### `ConvertTo32Bit`

[rex_gym/agents/tools/wrappers.py:461-544]()

Converts observation and reward arrays to 32-bit numeric types. Also validates that neither observations nor rewards contain infinite values.

| Conversion | Condition |
|------------|-----------|
| `float64` → `float32` | observation dtype is `np.float64` |
| `int64` → `int32` | observation dtype is `np.int64` |
| Other dtypes | Passed through unchanged |

| Method | Behavior |
|--------|----------|
| `step(action)` | Forwards action, converts `observ` and `reward`, raises `ValueError` on infinite values. |
| `reset()` | Resets env, converts returned `observ`. |

This is always the outermost wrapper in the training stack, ensuring TensorFlow (which defaults to 32-bit) receives compatible data.

---

## Wrapper Roles by Concern

**Wrapper composition diagram (by concern)**

```mermaid
graph LR
    subgraph "Episode Control"
        AutoReset["AutoReset\n(auto-resets on done)"]
        LimitDuration["LimitDuration\n(max steps/episode)"]
        RandomStart["RandomStart\n(random initial actions)"]
    end

    subgraph "Observation Shaping"
        FrameHistory["FrameHistory\n(ring buffer of past obs)"]
        FrameDelta["FrameDelta\n(obs → delta from prev obs)"]
    end

    subgraph "Action / Space Conditioning"
        RangeNormalize["RangeNormalize\n(scale to [-1, 1])"]
        ClipAction["ClipAction\n(clip before env.step)"]
    end

    subgraph "Infrastructure"
        ExternalProcess["ExternalProcess\n(subprocess worker)"]
        ConvertTo32Bit["ConvertTo32Bit\n(dtype casting)"]
    end
```

Sources: [rex_gym/agents/tools/wrappers.py:1-545]()

---

## Wrappers Used in Training vs. Available

Not all wrappers are applied by the `Trainer`. The table below shows which are active by default in the training pipeline.

| Wrapper | Applied in `_create_environment` | Applied via `define_batch_env` | Purpose |
|---------|----------------------------------|-------------------------------|---------|
| `LimitDuration` | ✅ (if `config.max_length` set) | — | Hard episode cutoff |
| `RangeNormalize` | ✅ | — | Normalize spaces to [-1, 1] |
| `ClipAction` | ✅ | — | Clip out-of-bound actions |
| `ConvertTo32Bit` | ✅ | — | TF-compatible dtypes |
| `ExternalProcess` | — | ✅ (non-Windows) | Subprocess parallelism |
| `AutoReset` | ❌ not used | — | Available for custom use |
| `ActionRepeat` | ❌ not used | — | Available for custom use |
| `RandomStart` | ❌ not used | — | Available for custom use |
| `FrameHistory` | ❌ not used | — | Available for custom use |
| `FrameDelta` | ❌ not used | — | Available for custom use |

Sources: [rex_gym/playground/trainer.py:31-53](), [rex_gym/playground/trainer.py:89-126]()

---

## Attribute Delegation

All wrappers implement `__getattr__` to forward attribute access to `self._env`. This means any attribute not explicitly defined on the wrapper (such as `reward_range`, `metadata`, `spec`, or custom environment properties like `rex`) is transparently accessible through the entire wrapper stack.

```python
def __getattr__(self, name):
    return getattr(self._env, name)
```

[rex_gym/agents/tools/wrappers.py:34-35]()

`ExternalProcess` differs: its `__getattr__` sends a `_ATTRIBUTE` message to the subprocess and blocks for a `_VALUE` response, making it slower than a local attribute lookup.

[rex_gym/agents/tools/wrappers.py:341-354]()

---

# Page: Robot Model

# Robot Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rex_gym/envs/gym/poses_env.py](rex_gym/envs/gym/poses_env.py)
- [rex_gym/model/gait_planner.py](rex_gym/model/gait_planner.py)
- [rex_gym/model/kinematics.py](rex_gym/model/kinematics.py)
- [rex_gym/model/motor.py](rex_gym/model/motor.py)
- [rex_gym/model/rex.py](rex_gym/model/rex.py)

</details>



This page covers the **model layer** of rex-gym: the five Python modules that together simulate Rex as a physical quadruped robot inside PyBullet. It describes what each module is responsible for, how they compose inside a running environment, and where to find the detail for each component.

This page is scoped to the simulation model only. For how Gym environments use the model, see [Gym Environments](#3). For the URDF asset files themselves, see [URDF and Simulation Assets](#4.6).

---

## Overview

The model layer sits between the Gym environment layer and the PyBullet physics engine. Every `RexGymEnv` instance owns a `Rex` object, which in turn drives `MotorModel` and interacts with the loaded URDF. Locomotion environments additionally instantiate `GaitPlanner` and `Kinematics` to compute foot trajectories and joint angles. `Terrain` is managed by the base environment to generate the ground surface.

**Component map:**

| Class | File | Role |
|---|---|---|
| `Rex` | `rex_gym/model/rex.py` | Top-level robot simulator. Loads URDF, runs step/reset lifecycle, dispatches motor commands. |
| `MotorModel` | `rex_gym/model/motor.py` | DC motor physics. Converts position commands to torques via PD + back-EMF model. |
| `Kinematics` | `rex_gym/model/kinematics.py` | Closed-form 3-DOF inverse kinematics. Converts 4-leg foot positions to 12 joint angles. |
| `GaitPlanner` | `rex_gym/model/gait_planner.py` | Bezier-curve gait trajectory. Produces per-leg foot-position offsets each timestep. |
| `Terrain` | `rex_gym/model/terrain.py` | Heightfield generation. Loads random, CSV, or PNG terrain into PyBullet. |

Sources: [rex_gym/model/rex.py:1-10](), [rex_gym/model/motor.py:1-15](), [rex_gym/model/kinematics.py:1-27](), [rex_gym/model/gait_planner.py:1-21]()

---

## Composition Inside a Running Environment

**Diagram: Model Layer Ownership and Call Flow**

```mermaid
graph TD
    subgraph "RexGymEnv (rex_gym_env.py)"
        bc["BulletClient"]
        terrain["Terrain\n(model/terrain.py)"]
        rex["Rex\n(model/rex.py)"]
    end

    subgraph "Rex internals"
        motor["MotorModel\n(model/motor.py)"]
        urdf["rex.urdf\n(util/pybullet_data/assets/urdf/)"]
    end

    subgraph "Locomotion env (per-environment)"
        gait["GaitPlanner\n(model/gait_planner.py)"]
        kin["Kinematics\n(model/kinematics.py)"]
    end

    pybullet["PyBullet physics engine"]

    bc -->|"loadURDF / stepSimulation"| pybullet
    bc --> terrain
    bc --> rex
    rex --> motor
    rex --> urdf
    urdf -->|"loaded into"| pybullet
    pybullet -->|"getJointState / getBasePositionAndOrientation"| rex

    gait -->|"4x3 foot frames"| kin
    kin -->|"12 joint angles"| rex
```

Sources: [rex_gym/model/rex.py:44-154](), [rex_gym/model/gait_planner.py:96-134](), [rex_gym/model/kinematics.py:104-142]()

---

## Step Lifecycle

Every `env.step(action)` call ultimately drives the following sequence inside the model layer:

**Diagram: Per-Step Data Flow Through the Model**

```mermaid
sequenceDiagram
    participant "Gym Env" as env
    participant "GaitPlanner.loop()" as gait
    participant "Kinematics.solve()" as kin
    participant "Rex.Step()" as rex
    participant "MotorModel.convert_to_torque()" as motor
    participant "PyBullet" as pb

    env->>gait: "v, angle, w_rot, t, direction"
    gait-->>kin: "4x3 foot position frames"
    kin-->>env: "12 joint angles"
    env->>rex: "Step(motor_commands)"
    rex->>motor: "convert_to_torque(commands, q, qdot)"
    motor-->>rex: "actual_torque, observed_torque"
    rex->>pb: "setJointMotorControl2 (torque)"
    pb-->>rex: "stepSimulation"
    rex->>pb: "getJointState / getBasePositionAndOrientation"
    pb-->>rex: "ReceiveObservation()"
    rex-->>env: "GetBasePosition, GetMotorAngles, etc."
```

> **Note:** `GaitPlanner` and `Kinematics` are only used in IK-mode locomotion environments. Open-loop environments pass sinusoidal signals directly to `Rex.Step()`. The `MotorModel` path is only active when `accurate_motor_model_enabled=True`.

Sources: [rex_gym/model/rex.py:158-163](), [rex_gym/model/rex.py:568-641](), [rex_gym/model/rex.py:726-733](), [rex_gym/model/gait_planner.py:96-134](), [rex_gym/model/kinematics.py:104-142]()

---

## Component Summaries

### Rex (`rex_gym/model/rex.py`)

The `Rex` class is the root of the model layer. It is constructed by `RexGymEnv` and holds every simulation handle needed to control and observe the physical robot body.

Key responsibilities:
- Loads the correct URDF variant via `mark` parameter and `mark_constants.MARK_DETAILS` [rex_gym/model/rex.py:103-108]()
- Builds internal joint/link ID tables: `_BuildJointNameToIdDict`, `_BuildUrdfIds`, `_BuildMotorIdList` [rex_gym/model/rex.py:197-241]()
- Drives PyBullet at each step: `Step()` → `ApplyAction()` → `stepSimulation()` → `ReceiveObservation()` [rex_gym/model/rex.py:158-163]()
- Maintains a 100-entry observation history deque for latency simulation [rex_gym/model/rex.py:122]()
- Tracks overheat counters per motor when `motor_overheat_protection=True` [rex_gym/model/rex.py:601-608]()

See [Rex Simulation Model](#4.1) for full detail.

---

### MotorModel (`rex_gym/model/motor.py`)

`MotorModel` models a DC servo as a current-driven actuator. It is instantiated inside `Rex` only when `accurate_motor_model_enabled=True`.

Key parameters:

| Parameter | Value | Meaning |
|---|---|---|
| `MOTOR_VOLTAGE` | 32.0 V | Supply voltage |
| `MOTOR_RESISTANCE` | 0.186 Ω | Winding resistance |
| `MOTOR_TORQUE_CONSTANT` | 0.0954 | N·m/A |
| `VOLTAGE_CLIPPING` | 50 V | Diode clamp on controller |
| `OBSERVED_TORQUE_LIMIT` | 5.7 N·m | Sensor saturation |

The central method is `convert_to_torque()` [rex_gym/model/motor.py:76-114](), which:
1. Computes a PWM signal from position error via PD control (or passes through a raw PWM in torque-control mode).
2. Clips PWM to `[-1, 1]`.
3. Converts to torque via `_convert_to_torque_from_pwm()`, accounting for back-EMF, viscous damping, and a current→torque lookup table.

See [Motor Model](#4.2) for full detail.

---

### Kinematics (`rex_gym/model/kinematics.py`)

`Kinematics` provides the geometric model of the robot body and a closed-form 3-DOF IK solver for each leg.

Physical constants stored at construction [rex_gym/model/kinematics.py:6-13]():

| Attribute | Value (m) | Meaning |
|---|---|---|
| `_l` | 0.23 | Body length |
| `_w` | 0.075 | Body width |
| `_hip` | 0.055 | Hip link length |
| `_leg` | 0.10652 | Upper leg link length |
| `_foot` | 0.145 | Lower leg link length |
| `height` | 0.2 | Default standing height |

The `solve(orientation, position, frames)` method [rex_gym/model/kinematics.py:104-142]() takes a body orientation/position and a 4×3 matrix of target foot positions, then returns four 3-element angle arrays (shoulder, leg, foot joint) — 12 angles total.

See [Kinematics](#4.3) for full detail.

---

### GaitPlanner (`rex_gym/model/gait_planner.py`)

`GaitPlanner` generates foot trajectories that implement a trot (gallop) or walk gait. It is constructed with a `mode` string (`"walk"` or `"gallop"`) that sets the per-leg phase offsets [rex_gym/model/gait_planner.py:8-20]().

| Mode | Phase offsets (`_offset`) |
|---|---|
| `"walk"` | `[0.0, 0.5, 0.5, 0.0]` |
| `"gallop"` | `[0.0, 0.0, 0.8, 0.8]` |

The `loop(v, angle, w_rot, t, direction, frames)` method [rex_gym/model/gait_planner.py:96-134]() is called each step. It:
1. Advances an internal phase clock `_phi` based on wall time and cycle period `t`.
2. Calls `step_trajectory()` for each of the four legs, computing an (x, y, z) offset.
3. Returns a 4×3 `_frame` matrix of absolute foot positions for the current timestep.

Internally, the swing phase is a Bezier curve (`calculate_bezier_swing`) and the stance phase is a linear push (`calculate_stance`).

See [Gait Planner](#4.4) for full detail.

---

### Terrain (`rex_gym/model/terrain.py`)

`Terrain` generates the ground surface loaded into PyBullet at environment reset. It supports multiple terrain types and is owned by `RexGymEnv`.

The `ROBOT_INIT_POSITION` lookup table (referenced in `Rex.__init__` at [rex_gym/model/rex.py:149]()) maps terrain type strings to the robot's starting Z height, so Rex spawns at the correct elevation above the surface.

See [Terrain Generation](#4.5) for full detail.

---

## Diagram: Class Relationships With Code Identifiers

```mermaid
classDiagram
    class Rex {
        +mark: str
        +num_motors: int
        +quadruped: int
        +_motor_model: MotorModel
        +_observation_history: deque
        +_overheat_counter: ndarray
        +Step(action)
        +ApplyAction(motor_commands)
        +ReceiveObservation()
        +Reset(reload_urdf, default_motor_angles, reset_time)
        +GetBasePosition()
        +GetMotorAngles()
        +GetTrueBaseRollPitchYaw()
    }

    class MotorModel {
        +_kp: float
        +_kd: float
        +_voltage: float
        +_resistance: float
        +_torque_constant: float
        +_strength_ratios: list
        +convert_to_torque(motor_commands, motor_angle, motor_velocity, true_motor_velocity)
        +set_strength_ratios(ratios)
        +set_motor_gains(kp, kd)
    }

    class Kinematics {
        +_l: float
        +_w: float
        +_hip: float
        +_leg: float
        +_foot: float
        +height: float
        +solve(orientation, position, frames)
        +get_RT(orientation, position)
        +_solve_IK(coord, hip, leg, foot, right_side)
    }

    class GaitPlanner {
        +_phi: float
        +_offset: ndarray
        +step_offset: float
        +loop(v, angle, w_rot, t, direction, frames)
        +step_trajectory(phi, v, angle, w_rot, center_to_foot, direction)
        +calculate_bezier_swing(phi_sw, v, angle, direction)
        +calculate_stance(phi_st, v, angle)
    }

    class Terrain {
        +generate_terrain(env)
        +update_terrain()
    }

    Rex --> MotorModel : "owns when accurate_motor_model_enabled"
    GaitPlanner --> Kinematics : "passes frames to solve()"
    Kinematics ..> Rex : "returns 12 joint angles"
    Terrain ..> Rex : "ROBOT_INIT_POSITION sets init_position"
```

Sources: [rex_gym/model/rex.py:44-154](), [rex_gym/model/motor.py:16-50](), [rex_gym/model/kinematics.py:4-27](), [rex_gym/model/gait_planner.py:7-21]()

---

## Control Mode and Motor Model Selection

Two flags on `Rex.__init__` govern how motor commands are ultimately applied to PyBullet joints:

| Flag | Effect |
|---|---|
| `accurate_motor_model_enabled=True` | Instantiates `MotorModel`; `ApplyAction` calls `convert_to_torque()` and then `setJointMotorControl2(TORQUE_CONTROL, ...)` |
| `pd_control_enabled=True` | No `MotorModel`; `ApplyAction` computes `torque = -kp*(q-cmd) - kd*qdot` directly |
| Neither | `ApplyAction` calls `setJointMotorControl2(POSITION_CONTROL, ...)` directly |

[rex_gym/model/rex.py:595-641]()

The base environment `RexGymEnv` passes `accurate_motor_model_enabled=True` and `motor_overheat_protection=True` when constructing `Rex` for most task environments (e.g. `RexPosesEnv` [rex_gym/envs/gym/poses_env.py:89-90]()).

---

## Detailed Sub-Pages

| Page | Contents |
|---|---|
| [Rex Simulation Model](#4.1) | Constructor parameters, URDF loading, mark variants, full step/reset lifecycle, observation history, overheat protection |
| [Motor Model](#4.2) | DC motor physics, `convert_to_torque`, PD vs torque control, strength ratios |
| [Kinematics](#4.3) | Body geometry, homogeneous transforms (`get_Rx/Ry/Rz/Rxyz/RT`), closed-form IK solver, four-leg `solve()` pipeline |
| [Gait Planner](#4.4) | Bezier swing phase, stance phase, per-leg phase offsets, `loop()` output |
| [Terrain Generation](#4.5) | Heightfield sources, `FLAG_TO_FILENAME`, `ROBOT_INIT_POSITION`, `generate_terrain` / `update_terrain` |
| [URDF and Simulation Assets](#4.6) | `rex.urdf` kinematic tree, 12 revolute joints, STL meshes, `cube_small.urdf` goal marker |

---

# Page: Rex Simulation Model

# Rex Simulation Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rex_gym/agents/scripts/__init__.py](rex_gym/agents/scripts/__init__.py)
- [rex_gym/model/motor.py](rex_gym/model/motor.py)
- [rex_gym/model/rex.py](rex_gym/model/rex.py)
- [rex_gym/util/pybullet_data/assets/urdf/rex.urdf](rex_gym/util/pybullet_data/assets/urdf/rex.urdf)

</details>



This page documents the `Rex` class in [rex_gym/model/rex.py](), which is the core simulation object representing the Rex quadruped robot in PyBullet. It covers the constructor parameters, URDF loading, motor ID mapping, the step/observation/reset lifecycle, latency and noise modelling, and the overheat protection mechanism.

For the `MotorModel` that `Rex` optionally delegates torque computation to, see [Motor Model](#4.2). For the URDF kinematic structure in detail, see [URDF and Simulation Assets](#4.6). For the `GaitPlanner` and `Kinematics` objects used by the environments that wrap `Rex`, see [Gait Planner](#4.4) and [Kinematics](#4.3).

---

## Overview

`Rex` encapsulates all PyBullet interactions for a single robot body. Every gym environment (see [Base Environment](#3.2)) owns exactly one `Rex` instance and drives it through three primary operations each control step:

1. **`ApplyAction(motor_commands)`** — send desired joint angles (or torques) to the simulator
2. **`pybullet_client.stepSimulation()`** — advance physics
3. **`ReceiveObservation()`** — read joint states and IMU data into the internal history buffer

The `Step(action)` method on `Rex` repeats this loop `action_repeat` times per call.

Sources: [rex_gym/model/rex.py:158-163]()

---

## Constructor Parameters

`Rex.__init__` accepts a large set of keyword arguments that govern physics fidelity, latency simulation, and which URDF variant to load.

| Parameter | Type | Default | Purpose |
|---|---|---|---|
| `pybullet_client` | `BulletClient` | — | PyBullet session handle |
| `urdf_root` | `str` | `pybullet_data.getDataPath()` | Root directory for URDF assets |
| `time_step` | `float` | `0.01` | Simulation time step in seconds |
| `action_repeat` | `int` | `1` | Physics steps per `Step()` call |
| `self_collision_enabled` | `bool` | `False` | Enables URDF self-collision flag |
| `motor_velocity_limit` | `float` | `np.inf` | Clips commanded angle delta per step |
| `pd_control_enabled` | `bool` | `False` | Uses manual PD torque (kp=8, kd=0.3) |
| `accurate_motor_model_enabled` | `bool` | `False` | Uses `MotorModel` DC motor physics |
| `remove_default_joint_damping` | `bool` | `False` | Zeros PyBullet joint damping |
| `motor_kp` | `float` | `1.0` | Proportional gain for `MotorModel` |
| `motor_kd` | `float` | `0.02` | Derivative gain for `MotorModel` |
| `pd_latency` | `float` | `0.0` | Seconds of latency for PD observation |
| `control_latency` | `float` | `0.0` | Seconds of latency for control observation |
| `observation_noise_stdev` | `tuple` | `(0,0,0,0,0)` | Per-sensor Gaussian noise stddev |
| `torque_control_enabled` | `bool` | `False` | Treats action as PWM signal |
| `motor_overheat_protection` | `bool` | `False` | Disables motors that exceed torque threshold |
| `on_rack` | `bool` | `False` | Fixes base in air for gait debugging |
| `pose_id` | `str` | `'stand'` | Key into `rex_constants.INIT_POSES` |
| `terrain_id` | `str` | `'plane'` | Key into `terrain.ROBOT_INIT_POSITION` |
| `mark` | `str` | `'base'` | URDF variant selector |

Sources: [rex_gym/model/rex.py:47-154]()

---

## URDF Loading and Mark Variants

The `mark` parameter selects which URDF file to load and how many motors the robot has. It drives lookups into `mark_constants.MARK_DETAILS`:

| `MARK_DETAILS` key | Role |
|---|---|
| `'motors_num'` | Sets `self.num_motors` |
| `'motors_names'` | Sets `self.motors_name` (list of joint name strings) |
| `'urdf_name'` | Filename loaded from `assets/urdf/` |

The URDF path constructed at load time is:

```
pybullet_data.getDataPath() + f"/assets/urdf/{mark_constants.MARK_DETAILS['urdf_name'][self.mark]}"
```

The `'base'` mark loads `rex.urdf`, which defines 12 revolute joints across four legs. The URDF is reloaded every hard reset (see Reset section below).

Sources: [rex_gym/model/rex.py:103-107](), [rex_gym/model/rex.py:274-287]()

---

## Motor ID Mapping

After loading the URDF, `Reset()` calls three builder methods to establish the mapping between joint name strings and PyBullet integer IDs.

**Step 1 — `_BuildJointNameToIdDict()`**

Iterates all joints via `getJointInfo` and populates `self._joint_name_to_id`, a `dict[str, int]`.

**Step 2 — `_BuildUrdfIds()`**

Classifies each joint into one of five ID lists using compiled regex patterns:

| Pattern constant | Regex | Target list |
|---|---|---|
| `_CHASSIS_NAME_PATTERN` | `r"chassis\D*"` | `_chassis_link_ids` |
| `_MOTOR_NAME_PATTERN` | `r"motor\D*"` | `_motor_link_ids` |
| `_FOOT_NAME_PATTERN` | `r"foot_motor\D*"` | `_foot_link_ids` |
| `_ARM_NAME_PATTERN` | `r"arm\D*"` | `_arm_link_ids` |
| *(no match)* | — | `_leg_link_ids` |

Note that `_foot_link_ids` are also appended into `_leg_link_ids`. The base link is always added to `_chassis_link_ids` with ID `-1`.

**Step 3 — `_BuildMotorIdList()`**

Builds `self._motor_id_list` as an ordered list of PyBullet joint IDs by looking up each name in `self.motors_name` from the joint name-to-ID dictionary.

Sources: [rex_gym/model/rex.py:197-241]()

---

## Step / Observe / Reset Lifecycle

**Diagram: Rex Control Loop per `Step()` Call**

```mermaid
sequenceDiagram
    participant env as "RexGymEnv"
    participant rex as "Rex"
    participant pb as "PyBullet"

    loop "action_repeat times"
        env->>rex: "Step(action)"
        rex->>rex: "ApplyAction(action)"
        rex->>pb: "setJointMotorControl2 (×num_motors)"
        rex->>pb: "stepSimulation()"
        rex->>rex: "ReceiveObservation()"
        rex->>pb: "getJointState (×num_motors)"
        rex->>pb: "getBasePositionAndOrientation()"
        rex->>pb: "getBaseVelocity()"
        rex->>rex: "_observation_history.appendleft(...)"
        rex->>rex: "_step_counter += 1"
    end
    rex-->>env: "return"
```

Sources: [rex_gym/model/rex.py:158-163](), [rex_gym/model/rex.py:726-733]()

---

### `Reset(reload_urdf, default_motor_angles, reset_time)`

`Reset` has two modes controlled by `reload_urdf`:

| Mode | `reload_urdf` | What happens |
|---|---|---|
| Hard reset | `True` | Calls `loadURDF`, rebuilds all ID dicts, calls `ResetPose` |
| Soft reset | `False` | Calls `resetBasePositionAndOrientation` + `resetBaseVelocity`, calls `ResetPose` |

After either mode, the following state is always cleared:

- `_overheat_counter` — zeroed (`np.zeros(num_motors)`)
- `_motor_enabled_list` — all set to `True`
- `_step_counter` — set to `0`
- `_observation_history` — cleared (deque emptied)

If `reset_time > 0` and `default_motor_angles` is provided, the robot holds its initial pose for 100 steps then transitions to `default_motor_angles` over `reset_time / time_step` steps.

The constructor always calls `Reset(reset_time=-1)`, which skips the motion phase.

Sources: [rex_gym/model/rex.py:255-324]()

---

### `ResetPose()`

Calls `_ResetPoseForLeg(i)` for each of the four legs. Each leg resets three joints by name:

- `motor_{leg_position}_shoulder`
- `motor_{leg_position}_leg`
- `foot_motor_{leg_position}`

Joint angles are taken from `rex_constants.INIT_POSES[self.pose_id]`, indexed as `3 * leg_id`, `3 * leg_id + 1`, `3 * leg_id + 2`.

If `accurate_motor_model_enabled` or `pd_control_enabled` is set, the PyBullet built-in motor for each joint is disabled by setting it to `VELOCITY_CONTROL` with zero force, so that the external torque control path has full authority.

Sources: [rex_gym/model/rex.py:344-393]()

---

## `ApplyAction` — Motor Control Modes

**Diagram: `ApplyAction` Dispatch Logic**

```mermaid
flowchart TD
    A["ApplyAction(motor_commands)"]
    B{"motor_velocity_limit\n< inf?"}
    C["Clip commands to\nangle delta limit"]
    D{"accurate_motor_model_enabled\nor pd_control_enabled?"}
    E{"accurate_motor_model_enabled?"}
    F["_motor_model.convert_to_torque()\n→ actual_torque, observed_torque"]
    G["Check _overheat_counter\nper motor"]
    H["_SetMotorTorqueById()\nfor each enabled motor"]
    I["PD torque:\n-kp*(q - cmd) - kd*qdot"]
    J["_SetMotorTorqueById()"]
    K["_SetDesiredMotorAngleById()\nPOSITION_CONTROL"]

    A --> B
    B -- "yes" --> C --> D
    B -- "no" --> D
    D -- "yes" --> E
    E -- "yes (MotorModel path)" --> F --> G --> H
    E -- "no (simple PD path)" --> I --> J
    D -- "no (position control)" --> K
```

Sources: [rex_gym/model/rex.py:568-641]()

The three control modes differ in kp/kd defaults and how torque is computed:

| Mode | `accurate_motor_model_enabled` | `pd_control_enabled` | kp / kd | Torque computation |
|---|---|---|---|---|
| Position control (default) | `False` | `False` | kp=1, kd=1 | PyBullet `POSITION_CONTROL` |
| Simple PD | `False` | `True` | kp=8, kd=0.3 | `-kp*(q - cmd) - kd*qdot` |
| DC motor model | `True` | any | from constructor | `MotorModel.convert_to_torque()` |

Sources: [rex_gym/model/rex.py:132-145](), [rex_gym/model/rex.py:595-641]()

---

## Observation History and Latency

`ReceiveObservation()` calls `GetTrueObservation()` and prepends the result to `_observation_history`, a `collections.deque(maxlen=100)`. This deque stores up to 100 past observations, representing 1 second of history at the default 10ms time step.

**Observation vector layout** (returned by `GetTrueObservation()`):

| Slice | Content | Size |
|---|---|---|
| `[0 : num_motors]` | Motor angles | `num_motors` |
| `[num_motors : 2*num_motors]` | Motor velocities | `num_motors` |
| `[2*num_motors : 3*num_motors]` | Motor torques | `num_motors` |
| `[3*num_motors : 3*num_motors+4]` | Base orientation (quaternion) | 4 |
| `[3*num_motors+4 : 3*num_motors+7]` | Base angular velocity (roll/pitch/yaw rate) | 3 |

`_GetDelayedObservation(latency)` reconstructs a past observation by:
1. Computing `n_steps_ago = int(latency / time_step)`
2. Linearly interpolating between `_observation_history[n_steps_ago]` and `[n_steps_ago + 1]`

Two latency parameters apply at different points:
- `_pd_latency` — used by `_GetPDObservation()`, fed into `ApplyAction` for torque computation
- `_control_latency` — used by `_GetControlObservation()`, stored as `_control_observation`, fed into the noisy getters like `GetMotorAngles()`, `GetBaseRollPitchYaw()`

Sources: [rex_gym/model/rex.py:122](), [rex_gym/model/rex.py:726-763]()

---

## Sensor Noise

All "public" sensor getters (`GetMotorAngles`, `GetMotorVelocities`, `GetMotorTorques`, `GetBaseRollPitchYaw`, `GetBaseRollPitchYawRate`) read from `_control_observation` (the latency-delayed snapshot) and then pass through `_AddSensorNoise`, which adds zero-mean Gaussian noise with the corresponding element of `observation_noise_stdev`:

| Index in `observation_noise_stdev` | Applied to |
|---|---|
| `[0]` | motor angles |
| `[1]` | motor velocities |
| `[2]` | motor torques |
| `[3]` | base roll/pitch/yaw |
| `[4]` | base angular velocity |

The default tuple `SENSOR_NOISE_STDDEV = (0.0, 0.0, 0.0, 0.0, 0.0)` disables all noise. The "True" getters (e.g. `GetTrueMotorAngles`) bypass both latency and noise.

Sources: [rex_gym/model/rex.py:22](), [rex_gym/model/rex.py:765-769]()

---

## Overheat Protection

When `motor_overheat_protection=True` and `accurate_motor_model_enabled=True`, `ApplyAction` tracks per-motor overheat counters:

- If `|actual_torque[i]| > OVERHEAT_SHUTDOWN_TORQUE` (2.45 N·m), `_overheat_counter[i]` increments each step.
- Otherwise it resets to 0.
- If `_overheat_counter[i] > OVERHEAT_SHUTDOWN_TIME / time_step` (100 steps at default 10ms), `_motor_enabled_list[i]` is set to `False`.
- Disabled motors receive zero torque for all subsequent steps until the next `Reset()`.

| Constant | Value |
|---|---|
| `OVERHEAT_SHUTDOWN_TORQUE` | 2.45 N·m |
| `OVERHEAT_SHUTDOWN_TIME` | 1.0 s |

Sources: [rex_gym/model/rex.py:13-14](), [rex_gym/model/rex.py:601-623]()

---

## Component Relationships

**Diagram: `Rex` Internal Composition and Key Method Calls**

```mermaid
graph TD
    subgraph rex ["Rex (rex_gym/model/rex.py)"]
        init["__init__(\nmark, time_step,\naction_repeat,\naccurate_motor_model_enabled,\n...)"]
        step["Step(action)\n→ ApplyAction × action_repeat\n→ stepSimulation\n→ ReceiveObservation"]
        apply["ApplyAction(motor_commands)\n→ _SetMotorTorqueById()\nor _SetDesiredMotorAngleById()"]
        observe["ReceiveObservation()\n→ _observation_history.appendleft(\nGetTrueObservation())"]
        reset["Reset(reload_urdf, ...)\n→ loadURDF\n→ _BuildJointNameToIdDict\n→ _BuildUrdfIds\n→ _BuildMotorIdList\n→ ResetPose"]
        pose["ResetPose()\n→ _ResetPoseForLeg(0..3)\n→ _ResetArmMotors"]
        history["_observation_history\ncollections.deque(maxlen=100)"]
        overheat["_overheat_counter\nnp.zeros(num_motors)"]
        motorids["_motor_id_list\nlist[int]"]
    end

    markconst["mark_constants.MARK_DETAILS\n(motors_num, motors_names, urdf_name)"]
    rexconst["rex_constants.INIT_POSES\nARM_POSES"]
    terrain_mod["terrain.ROBOT_INIT_POSITION"]
    motormodel["MotorModel\nmodel/motor.py\nconvert_to_torque()"]
    pybullet["BulletClient\n(PyBullet)"]
    urdf["rex.urdf\nassets/urdf/"]

    init --> markconst
    init --> terrain_mod
    init --> rexconst
    init -->|"if accurate_motor_model_enabled"| motormodel
    reset --> pybullet
    reset --> urdf
    apply --> motormodel
    apply --> pybullet
    observe --> pybullet
    observe --> history
    apply --> overheat
    reset --> motorids
```

Sources: [rex_gym/model/rex.py:1-153](), [rex_gym/model/rex.py:255-324](), [rex_gym/model/rex.py:568-641](), [rex_gym/model/rex.py:726-733]()

---

## `GetTimeSinceReset` and Step Counter

`_step_counter` is incremented once per inner physics step inside `Step()`. `GetTimeSinceReset()` returns `_step_counter * time_step`, giving elapsed simulation seconds since the last `Reset()`. This is used by environments to compute time-based rewards and termination conditions.

Sources: [rex_gym/model/rex.py:155-156](), [rex_gym/model/rex.py:159-163]()

---

## URDF Joint Structure Summary

The base `rex.urdf` defines four identical kinematic chains, one per leg, each with three revolute joints:

| Joint name pattern | Parent → Child | Axis | Limits (rad) |
|---|---|---|---|
| `motor_{pos}_shoulder` | `base_link` → `{pos}_shoulder_link` | X | −1.0 to +1.0 |
| `motor_{pos}_leg` | `{pos}_shoulder_link` → `{pos}_leg_link` | Y | −2.17 to +0.97 |
| `foot_motor_{pos}` | `{pos}_leg_link` → `{pos}_foot_link` | Y | −0.1 to +2.59 |

Where `{pos}` is one of `front_left`, `front_right`, `rear_left`, `rear_right`. The toe and leg-cover joints are fixed (not actuated). This yields exactly 12 revolute joints for the base mark.

Sources: [rex_gym/util/pybullet_data/assets/urdf/rex.urdf:201-609]()

---

# Page: Motor Model

# Motor Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rex_gym/model/motor.py](rex_gym/model/motor.py)
- [rex_gym/model/rex.py](rex_gym/model/rex.py)

</details>



This page documents `MotorModel` in [rex_gym/model/motor.py](), which implements a physics-based DC motor simulation used during action application in the Rex simulator. It is activated only when `accurate_motor_model_enabled=True` is passed to the `Rex` constructor. For documentation of how `Rex` instantiates and calls `MotorModel`, see [4.1](#4.1). For the overall robot model layer, see [4](#4).

---

## Overview

`MotorModel` converts high-level motor commands—either desired joint angles or raw PWM signals—into physically-modeled torques that are applied to PyBullet joints. It accounts for:

- PD control error (position control mode)
- Back-EMF voltage from motor motion
- Viscous damping
- A current-to-torque saturation table derived from empirical measurements
- Per-motor strength ratio scaling

This model bridges the gap between the idealized position commands produced by the policy and the actual torque values submitted to the physics engine, making simulation more representative of real servo behavior.

---

## Module-Level Constants

These constants in [rex_gym/model/motor.py:6-13]() define the default electrical parameters of the motor.

| Constant | Value | Description |
|---|---|---|
| `VOLTAGE_CLIPPING` | `50` V | Maximum net voltage (clamped by motor controller diodes) |
| `OBSERVED_TORQUE_LIMIT` | `5.7` Nm | Clip limit on the torque value returned to the sensor |
| `MOTOR_VOLTAGE` | `32.0` V | Supply voltage |
| `MOTOR_RESISTANCE` | `0.186` Ω | Winding resistance |
| `MOTOR_TORQUE_CONSTANT` | `0.0954` Nm/A | Torque per unit of current |
| `MOTOR_VISCOUS_DAMPING` | `0` | Viscous friction coefficient (currently zero) |
| `MOTOR_SPEED_LIMIT` | `V / (damping + K_t)` | Theoretical no-load max speed |

> **Note:** The source file contains a TODO indicating these parameters are intended to match the MG996R servo but have not been fully calibrated [rex_gym/model/motor.py:5]().

Sources: [rex_gym/model/motor.py:1-13]()

---

## MotorModel Class

### Constructor

[rex_gym/model/motor.py:29-40]()

```
MotorModel(motors_num, torque_control_enabled=False, kp=1.2, kd=0)
```

| Parameter | Default | Description |
|---|---|---|
| `motors_num` | — | Number of motors (matches Rex's `num_motors`) |
| `torque_control_enabled` | `False` | Selects torque control mode vs. position control mode |
| `kp` | `1.2` | Proportional gain for PD control |
| `kd` | `0` | Derivative gain for PD control |

On construction, the model initialises:

- `_strength_ratios` as a list of `1.0` values, one per motor
- `_current_table` and `_torque_table` as lookup arrays for current-to-torque saturation

The current-to-torque lookup table [rex_gym/model/motor.py:38-39]():

| Current (A) | 0 | 10 | 20 | 30 | 40 | 50 | 60 |
|---|---|---|---|---|---|---|---|
| Torque (Nm) | 0 | 1 | 1.9 | 2.45 | 3.0 | 3.25 | 3.5 |

This table saturates the output torque at high currents, approximating real servo behaviour.

Sources: [rex_gym/model/motor.py:29-40]()

---

## Control Modes

**Diagram: Control Mode Selection in `convert_to_torque`**

```mermaid
flowchart TD
    cmd["motor_commands"]
    mode{"torque_control_enabled?"}
    pd["PD error computation\npwm = -kp*(angle - cmd) - kd*velocity"]
    direct["Direct PWM\npwm = motor_commands"]
    clip["np.clip(pwm, -1.0, 1.0)"]
    physics["_convert_to_torque_from_pwm(pwm, true_velocity)"]
    out["(actual_torque, observed_torque)"]

    cmd --> mode
    mode -->|"True"| direct
    mode -->|"False"| pd
    direct --> clip
    pd --> clip
    clip --> physics
    physics --> out
```

Sources: [rex_gym/model/motor.py:76-114]()

### Position Control Mode (`torque_control_enabled=False`)

The `convert_to_torque` method [rex_gym/model/motor.py:76-114]() computes a PWM signal from the position error:

```
pwm = -kp * (motor_angle - motor_commands) - kd * motor_velocity
```

- `motor_angle` and `motor_velocity` are the PD-latency-delayed observations from `_GetPDObservation()` in `Rex`.
- The result is clipped to `[-1.0, 1.0]` before being fed to the physics model.
- Per-call `kp` and `kd` arrays can override the instance defaults.

### Torque Control Mode (`torque_control_enabled=True`)

`motor_commands` is treated directly as a PWM signal in `[-1.0, 1.0]`. No PD computation is performed. This path is used when the policy outputs raw torque-like signals rather than target angles.

Sources: [rex_gym/model/motor.py:104-114]()

---

## DC Motor Physics: `_convert_to_torque_from_pwm`

[rex_gym/model/motor.py:116-143]()

This private method converts a clipped PWM value into a pair of torques using a two-track calculation.

**Diagram: Physics computation inside `_convert_to_torque_from_pwm`**

```mermaid
flowchart LR
    pwm["pwm [-1, 1]"]
    vel["true_motor_velocity"]

    subgraph "observed_torque path"
        obs_calc["K_t * (pwm * V / R)\nclipped to OBSERVED_TORQUE_LIMIT"]
        observed["observed_torque"]
    end

    subgraph "actual_torque path"
        net_v["voltage_net = clip(pwm*V - (K_t + damping)*vel, -VOLTAGE_CLIPPING, VOLTAGE_CLIPPING)"]
        current["current = voltage_net / R"]
        sign["current_sign = sign(current)"]
        mag["current_magnitude = abs(current)"]
        interp["np.interp(magnitude, current_table, torque_table)"]
        mul_sign["multiply by current_sign"]
        mul_ratio["multiply by strength_ratios"]
        actual["actual_torque"]
    end

    pwm --> obs_calc --> observed
    pwm --> net_v
    vel --> net_v
    net_v --> current --> sign & mag
    mag --> interp --> mul_sign --> mul_ratio --> actual
    sign --> mul_sign
```

### Observed Torque

```
observed_torque = clip(K_t * pwm * V / R,  -OBSERVED_TORQUE_LIMIT, OBSERVED_TORQUE_LIMIT)
```

This is a simplified linear estimate returned to sensors and stored in `_observed_motor_torques` on `Rex`.

### Actual Torque

1. **Net voltage** accounts for back-EMF and viscous damping:
   ```
   voltage_net = clip(pwm*V - (K_t + damping)*velocity, -50, 50)
   ```
2. **Current** is derived from net voltage:
   ```
   current = voltage_net / R
   ```
3. **Torque saturation** is applied via `numpy.interp` against the lookup table, producing a nonlinear current-to-torque mapping.
4. Sign of current is reapplied to preserve direction.
5. **Strength ratio** scales the final torque per motor.

The distinction between `observed_torque` and `actual_torque` exists because sensor readings use the simpler linear formula, while the physics engine receives the full nonlinear result.

Sources: [rex_gym/model/motor.py:116-143]()

---

## Strength Ratio Scaling

`set_strength_ratios(ratios)` [rex_gym/model/motor.py:42-49]() accepts a numpy array of per-motor scale factors in `[0.0, 1.0]`. These are applied as an element-wise multiplication against `actual_torque` in `_convert_to_torque_from_pwm`. A ratio of `0.0` disables a motor; `1.0` applies full output. This is useful for domain randomization — weakening individual motors to simulate wear or asymmetric hardware.

---

## Configurable Parameters

| Method | What it controls |
|---|---|
| `set_strength_ratios(ratios)` | Per-motor output scaling |
| `set_motor_gains(kp, kd)` | PD gains for all motors |
| `set_voltage(voltage)` | Supply voltage `V` |
| `get_voltage()` | Returns current `V` |
| `set_viscous_damping(viscous_damping)` | Viscous friction coefficient |
| `get_viscous_dampling()` | Returns current damping value |

Sources: [rex_gym/model/motor.py:42-74]()

---

## Integration with Rex

`MotorModel` is constructed inside `Rex.__init__` only when `accurate_motor_model_enabled=True` [rex_gym/model/rex.py:133-139]():

```python
self._motor_model = motor.MotorModel(
    motors_num=self.num_motors,
    torque_control_enabled=self._torque_control_enabled,
    kp=self._kp,
    kd=self._kd
)
```

The `kp` and `kd` passed in come from `Rex` constructor parameters `motor_kp` (default `1.0`) and `motor_kd` (default `0.02`).

**Diagram: `ApplyAction` flow when `accurate_motor_model_enabled=True`**

```mermaid
sequenceDiagram
    participant env as "RexGymEnv"
    participant rex as "Rex.ApplyAction()"
    participant pd as "_GetPDObservation()"
    participant mm as "MotorModel.convert_to_torque()"
    participant pb as "PyBullet TORQUE_CONTROL"

    env ->> rex: "motor_commands (12 angles)"
    rex ->> pd: "fetch delayed q, qdot"
    pd -->> rex: "q, qdot"
    rex ->> mm: "convert_to_torque(commands, q, qdot, qdot_true, kps, kds)"
    mm -->> rex: "actual_torque, observed_torque"
    rex ->> rex: "overheat check per motor"
    rex ->> pb: "_SetMotorTorqueById() for each enabled motor"
```

After `convert_to_torque` returns:

- `observed_torque` is stored in `self._observed_motor_torques`, which feeds `GetTrueMotorTorques()` [rex_gym/model/rex.py:612]().
- `actual_torque` is multiplied by `_motor_direction` and submitted to PyBullet via `_SetMotorTorqueById` [rex_gym/model/rex.py:615-623]().
- If `motor_overheat_protection=True`, motors exceeding `OVERHEAT_SHUTDOWN_TORQUE` (2.45 Nm) for more than `OVERHEAT_SHUTDOWN_TIME` (1.0 s) are disabled by zeroing their torque [rex_gym/model/rex.py:601-608]().

### Fallback: PD-Only Mode

When `accurate_motor_model_enabled=False` but `pd_control_enabled=True`, `Rex.ApplyAction` [rex_gym/model/rex.py:625-636]() computes torque directly without `MotorModel`:

```
torque = -kp * (q - motor_commands) - kd * qdot
```

This is a simpler PD controller with no back-EMF or saturation modelling.

When both flags are `False`, PyBullet's built-in `POSITION_CONTROL` mode is used instead [rex_gym/model/rex.py:637-641]().

Sources: [rex_gym/model/rex.py:133-139](), [rex_gym/model/rex.py:568-641](), [rex_gym/model/rex.py:594-636]()

---

## Summary: Control Mode Comparison

| Mode | Flag | Torque Source | Back-EMF | Saturation |
|---|---|---|---|---|
| Position + MotorModel | `accurate_motor_model_enabled=True` | `MotorModel.convert_to_torque()` | ✓ | ✓ |
| PD-only | `pd_control_enabled=True` | Inline PD formula in `ApplyAction` | ✗ | ✗ |
| PyBullet position | both `False` | PyBullet `POSITION_CONTROL` | ✗ | ✗ |

---

# Page: Kinematics

# Kinematics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rex_gym/model/kinematics.py](rex_gym/model/kinematics.py)

</details>



This page covers the `Kinematics` class in `rex_gym/model/kinematics.py`, which is responsible for converting desired foot-tip positions (in world space) into the three joint angles required to reach each position — the inverse kinematics (IK) solver used in the robot model layer.

For information about how foot positions are generated in the first place, see the GaitPlanner page [4.4](#4.4). For information about how the resulting joint angles are applied to the simulated robot, see the Rex Simulation Model page [4.1](#4.1). For context on which environments use this class, see Control Modes: IK and Open Loop [3.3](#3.3).

---

## Role in the System

`Kinematics` sits between `GaitPlanner` and `Rex` in the data pipeline. `GaitPlanner.loop()` outputs a 4×3 matrix of foot-tip positions; `Kinematics.solve()` converts those positions into 12 joint angles; those angles are passed to `Rex` as motor targets.

**Data flow through the IK path:**

```mermaid
flowchart LR
    GP["GaitPlanner\n.loop()"] -->|"4x3 foot\nposition frames"| KIN["Kinematics\n.solve()"]
    KIN -->|"12 joint angles\n(theta, alpha, gamma)\nper leg"| REX["Rex\n.ApplyAction()"]
```

Sources: `rex_gym/model/kinematics.py`

---

## Physical Geometry

The constructor defines all physical constants used in the IK calculations. These values correspond to measured link lengths of the Rex robot.

**Physical constants defined in `__init__`:**

| Attribute | Value (m) | Description |
|---|---|---|
| `_l` | 0.23 | Body length (longitudinal) |
| `_w` | 0.075 | Body width (lateral, center to hip mount) |
| `_hip` | 0.055 | Hip abductor link length |
| `_leg` | 0.10652 | Upper leg (femur) link length |
| `_foot` | 0.145 | Lower leg (tibia) link length |
| `y_dist` | 0.185 | Default lateral foot spread from body center |
| `x_dist` | 0.23 (`_l`) | Default longitudinal foot spread from body center |
| `height` | 0.2 | Default standing height (positive, applied downward) |

Sources: [rex_gym/model/kinematics.py:5-13]()

### Hip Attachment Points

Four hip attachment vectors are defined from the body center, one per leg. These vectors locate the origin of each leg's kinematic chain in body space:

[rex_gym/model/kinematics.py:15-18]()

| Attribute | Position `[x, y, z]` |
|---|---|
| `_hip_front_right_v` | `[+l/2, -w/2, 0]` |
| `_hip_front_left_v` | `[+l/2, +w/2, 0]` |
| `_hip_rear_right_v` | `[-l/2, -w/2, 0]` |
| `_hip_rear_left_v` | `[-l/2, +w/2, 0]` |

### Default Foot Positions

The `_frames` matrix is a 4×3 numpy matrix of default foot positions, stored in `[front_right, front_left, rear_right, rear_left]` row order. Each entry is `[±x_dist/2, ±y_dist/2, -height]`.

[rex_gym/model/kinematics.py:23-26]()

This default is overridden at runtime when `solve()` receives an explicit `frames` argument from the gait planner.

---

## Homogeneous Transformation Matrices

The class uses 4×4 homogeneous matrices throughout for rotations and rigid-body transforms.

**Rotation matrix methods:**

| Method | Signature | Description |
|---|---|---|
| `get_Rx` | `(x)` | Rotation about X axis (roll) |
| `get_Ry` | `(y)` | Rotation about Y axis (pitch) |
| `get_Rz` | `(z)` | Rotation about Z axis (yaw) |
| `get_Rxyz` | `(x, y, z)` | Composed rotation: `Rx * Ry * Rz`. Returns `identity(4)` when all angles are zero. |
| `get_RT` | `(orientation, position)` | Full rigid-body transform: `Rxyz * T` where `T` is the translation matrix |
| `transform` | `(coord, rotation, translation)` | Applies `get_RT` to a 3D coordinate, returns a 3D result |

Sources: [rex_gym/model/kinematics.py:28-78]()

`get_RT` extracts roll/pitch/yaw from `orientation[0,1,2]` and x/y/z from `position[0,1,2]`, builds a translation matrix, and returns `rotation * translation`.

[rex_gym/model/kinematics.py:56-69]()

---

## IK Solver (`_solve_IK`)

`_solve_IK` is a closed-form, geometric inverse kinematics solver for a single 3-DOF leg. It operates in the leg's local frame.

**Signature:** `_solve_IK(coord, hip, leg, foot, right_side) → np.array([theta, -alpha, -gamma])`

| Parameter | Description |
|---|---|
| `coord` | 3D vector from hip origin to foot target, in leg-local frame |
| `hip` | Hip abductor link length |
| `leg` | Femur link length |
| `foot` | Tibia link length |
| `right_side` | `True` for right legs; flips sign of `hip` in `theta` calculation |

**Output angles:**

| Symbol | Joint | Formula basis |
|---|---|---|
| `theta` | Hip abductor (roll) | `arctan2(-coord[2], coord[1]) - arctan2(sqrt_value, ±hip)` |
| `alpha` | Shoulder / upper leg (pitch) | `arctan2(-coord[0], sqrt_value) - arctan2(foot*sin(gamma), leg + foot*cos(gamma))` |
| `gamma` | Knee / lower leg (flex) | `arctan2(-sqrt(1 - domain²), domain)` via law of cosines |

Sources: [rex_gym/model/kinematics.py:89-102]()

### Domain Clamping

Before computing `gamma`, the cosine value `domain` is checked against `[-1, 1]`. If it falls outside this range (which can happen due to floating-point accumulation or unreachable target positions), it is clamped to `±0.99` rather than raising an error.

[rex_gym/model/kinematics.py:80-87]()

Similarly, the intermediate `sqrt_value` inside `_solve_IK` is clamped to `0.0` if it would otherwise produce a negative under a square root:

[rex_gym/model/kinematics.py:93-95]()

---

## Four-Leg Pipeline (`solve`)

`solve()` is the main public entry point. It orchestrates the full body-frame transform and calls `_solve_IK` for all four legs.

**Signature:**
```
solve(orientation, position, frames=None)
    → (front_right_angles, front_left_angles, rear_right_angles, rear_left_angles, t_frames)
```

Each returned angles array is `[theta, -alpha, -gamma]` (3 values). `t_frames` is the 4×3 matrix of transformed foot positions.

**Pipeline diagram:**

```mermaid
flowchart TD
    A["solve(orientation, position, frames)"]
    A --> B["Extract foot targets\nfrom self._frames or\nprovided frames"]
    B --> C["transform() each hip\nattachment vector using\norientation + position"]
    C --> D["Compute leg vectors:\nfoot_pos - hip_vertex\nfor each of 4 legs"]
    D --> E["transform() each leg vector\nusing inv_orientation, inv_position\nback to body-local space"]
    E --> F1["_solve_IK(t_front_right_coord,\n_hip, _leg, _foot, right=True)"]
    E --> F2["_solve_IK(t_front_left_coord,\n_hip, _leg, _foot, right=False)"]
    E --> F3["_solve_IK(t_rear_right_coord,\n_hip, _leg, _foot, right=True)"]
    E --> F4["_solve_IK(t_rear_left_coord,\n_hip, _leg, _foot, right=False)"]
    F1 & F2 & F3 & F4 --> G["Return 4x angle triplets\n+ t_frames 4x3 matrix"]
```

Sources: [rex_gym/model/kinematics.py:104-142]()

### Step-by-Step Detail

| Step | Code Location | Action |
|---|---|---|
| 1. Load foot targets | [kinematics.py:105-110]() | If `frames` arg is non-None, overwrite `self._frames`. Extract 4 row vectors. |
| 2. Compute hip vertices | [kinematics.py:112-115]() | Apply `transform()` to each `_hip_*_v` using body `orientation` and `position`. |
| 3. Compute leg vectors | [kinematics.py:117-120]() | For each leg: `foot_target - hip_vertex`. |
| 4. Inverse transform | [kinematics.py:122-127]() | Apply `transform()` with **negated** orientation and position to each leg vector, converting to body-local space. |
| 5. Solve IK per leg | [kinematics.py:129-132]() | Call `_solve_IK` four times. Right legs pass `right_side=True`. |
| 6. Assemble output | [kinematics.py:134-142]() | Compute `t_frames` and return all results. |

---

## Class and Method Summary

```mermaid
classDiagram
    class Kinematics {
        +float _l
        +float _w
        +float _hip
        +float _leg
        +float _foot
        +float y_dist
        +float x_dist
        +float height
        +ndarray _frames
        +get_Rx(x) ndarray
        +get_Ry(y) ndarray
        +get_Rz(z) ndarray
        +get_Rxyz(x, y, z) ndarray
        +get_RT(orientation, position) ndarray
        +transform(coord, rotation, translation) ndarray
        +check_domain(domain) float
        +_solve_IK(coord, hip, leg, foot, right_side) ndarray
        +solve(orientation, position, frames) tuple
    }
```

Sources: `rex_gym/model/kinematics.py`

---

## Usage Context

`Kinematics.solve()` is called within locomotion environments (gallop, walk, turn, poses) on every simulation step when running in IK mode. The caller is responsible for:

1. Constructing a `Kinematics` instance (typically once per environment).
2. Calling `GaitPlanner.loop()` to get the current `frames` (4×3 foot positions).
3. Passing the robot's current `orientation` and `position` along with `frames` to `solve()`.
4. Mapping the 12 returned angles to the motor command array consumed by `Rex.Step()`.

For the complete action-to-motor-command pipeline, see [3.3](#3.3). For how GaitPlanner produces `frames`, see [4.4](#4.4).

---

# Page: Gait Planner

# Gait Planner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rex_gym/envs/gym/poses_env.py](rex_gym/envs/gym/poses_env.py)
- [rex_gym/model/gait_planner.py](rex_gym/model/gait_planner.py)

</details>



The `GaitPlanner` class (`rex_gym/model/gait_planner.py`) is responsible for computing per-leg foot-position trajectories at each simulation timestep. It outputs a 4×3 matrix of foot positions in the robot body frame, which is then consumed by the `Kinematics` solver to produce joint angles. For the IK solver that consumes this output, see [Kinematics](#4.3). For how environments wire these components together, see [Control Modes: IK and Open Loop](#3.3).

---

## Role in the Model Layer

`GaitPlanner` sits between the locomotion environments and the `Kinematics` class. Environments that use the IK control path call `loop()` on every step to get foot targets, then pass those targets to `Kinematics.solve()`.

**Diagram: Data Flow through GaitPlanner**

```mermaid
flowchart LR
    env["locomotion env\n(gallop/walk/turn)"]
    gp["GaitPlanner\ngait_planner.py\n──────────────\nloop(v, angle, w_rot, t, direction)"]
    kin["Kinematics\nkinematics.py\n──────────────\nsolve(orientation, position, frames)"]
    rex["Rex\nrex.py\n──────────────\nApplyAction()"]

    env -->|"v, angle, w_rot, t, direction"| gp
    gp -->|"_frame: 4x3 foot positions"| kin
    kin -->|"12 joint angles"| rex
```

Sources: [rex_gym/model/gait_planner.py:1-135]()

---

## Constructor and State

```
GaitPlanner(mode)
```

The constructor selects a **gait mode** (`"walk"` or anything else, defaulting to gallop) and initializes internal state.

| Field | Type | Description |
|---|---|---|
| `_frame` | `np.zeros([4,3])` | Current output: 4 legs × (x, y, z) foot positions |
| `_phi` | `float` | Current gait phase, in [0, 1) |
| `_last_time` | `float` | Timestamp of the last phase-cycle reset |
| `_alpha` | `float` | Running rotational angle offset for turning |
| `_offset` | `np.array([4])` | Per-leg phase offsets (see table below) |
| `step_offset` | `float` | Phase fraction allocated to stance (both modes: 0.5) |

Sources: [rex_gym/model/gait_planner.py:8-20]()

---

## Gait Modes and Phase Offsets

The phase offset for each leg determines when in the gait cycle that leg enters stance vs. swing. Leg order in the offset array is **FR, FL, BR, BL**.

| Mode | FR | FL | BR | BL | Pattern |
|---|---|---|---|---|---|
| `"walk"` | 0.0 | 0.5 | 0.5 | 0.0 | Diagonal pairs in phase |
| gallop (default) | 0.0 | 0.0 | 0.8 | 0.8 | Front pair leads, rear pair follows |

In walk mode the front-right and back-left legs move together, offset by 0.5 from the front-left / back-right pair, producing a classic trot pattern. In gallop mode, both front legs are in phase and both rear legs are offset by 0.8.

Sources: [rex_gym/model/gait_planner.py:15-20]()

---

## Phase Cycle

`_phi` is a real-time phase variable that advances continuously based on wall-clock time:

```
_phi = (time.time() - _last_time) / t
```

- `t` is the gait period in seconds (minimum clamped to 0.01).
- When `_phi >= 0.99`, `_last_time` resets to the current time, restarting the cycle.
- Each leg receives its own effective phase by adding its `_offset` entry to `_phi`:

```
leg_phi = _phi + _offset[leg_index]
```

A value ≥ 1.0 wraps back by 1.0 inside `step_trajectory`.

Sources: [rex_gym/model/gait_planner.py:96-134]()

---

## Per-Step Trajectory: `step_trajectory`

```python
step_trajectory(phi, v, angle, w_rot, center_to_foot, direction) → np.array([3])
```

This method converts a single leg's phase value into a 3D displacement (x, y, z) relative to the leg's rest position. It handles both a **longitudinal** component (straight travel) and a **rotational** component (turning) independently, then sums them.

| Parameter | Description |
|---|---|
| `phi` | Leg phase in [0, 1) |
| `v` | Forward velocity magnitude |
| `angle` | Travel direction angle in degrees |
| `w_rot` | Rotational velocity |
| `center_to_foot` | Rest foot position vector from body center |
| `direction` | +1 for forward, −1 for backward |

**Phase split:**

```
if phi <= step_offset:   # stance phase (default: phi ≤ 0.5)
    phi_stance = phi / step_offset         # normalize to [0, 1]
    call calculate_stance(...)
else:                    # swing phase
    phi_swing = (phi - step_offset) / (1 - step_offset)   # normalize to [0, 1]
    call calculate_bezier_swing(...)
```

The rotational component uses a `circle_trajectory` angle derived from the leg's polar position relative to the body center, and `_alpha` is updated each call to accumulate the rotation.

Sources: [rex_gym/model/gait_planner.py:60-94]()

---

## Stance Phase: `calculate_stance`

```python
calculate_stance(phi_st, v, angle) → (stance_x, stance_y, stance_z)
```

During stance the foot moves backward relative to the body (propulsion), tracing a nearly flat arc.

| Constant | Value | Meaning |
|---|---|---|
| `A` | 0.001 | Vertical oscillation amplitude during stance |
| `half_l` | 0.05 | Half the stride length |

The position along the stance segment is:

```
p_stance = half_l * (1 - 2 * phi_st)
```

This sweeps from `+half_l` (start of stance) to `−half_l` (end of stance). The x and y components are scaled by `cos(angle)` and `sin(angle)` respectively, and by the velocity `|v|`. The z component is a small cosine dip to simulate ground compliance.

Sources: [rex_gym/model/gait_planner.py:31-39]()

---

## Swing Phase: `calculate_bezier_swing`

```python
calculate_bezier_swing(phi_sw, v, angle, direction) → (swing_x, swing_y, swing_z)
```

During swing the foot lifts off the ground and moves forward. The trajectory is a **degree-11 Bézier curve** parameterized by `phi_sw` ∈ [0, 1].

Twelve control points are defined for each axis:

| Axis | Control points purpose |
|---|---|
| X | Longitudinal foot travel (negative = backward at start, positive = forward) |
| Y | Lateral component derived from X: `Y = \|v\| * sin(angle) * (-X)` |
| Z | Vertical lift profile (max ~0.05 m at mid-swing) |

```python
def bezier_curve(t, k, point):
    n = 11
    return point * C(n,k) * t^k * (1-t)^(n-k)
```

The Z control points define the lift profile:

```
Z = [0, 0, 0.0405, 0.0405, 0.0405, 0.0405, 0.0405, 0.0495, 0.0495, 0.0495, 0, 0]
```

> **Note:** A comment at [rex_gym/model/gait_planner.py:53]() marks that the loop currently only sums the first 10 of 12 control points (`for i in range(10)`).

Sources: [rex_gym/model/gait_planner.py:42-58](), [rex_gym/model/gait_planner.py:23-28]()

---

## Swing vs. Stance Shape

**Diagram: Single Leg Gait Cycle (phi from 0 to 1)**

```mermaid
xychart-beta
    title "Conceptual foot z-height over one gait cycle"
    x-axis ["0.0", "0.1", "0.2", "0.3", "0.4", "0.5", "0.6", "0.7", "0.8", "0.9", "1.0"]
    y-axis "z offset (relative)" 0 --> 1
    line [0, 0, 0, 0, 0, 0, 0.4, 0.8, 1.0, 0.5, 0]
```

- **phi ∈ [0, 0.5]**: stance — foot on ground, small z dip via cosine
- **phi ∈ (0.5, 1.0]**: swing — foot lifts, advances, and returns to ground

Sources: [rex_gym/model/gait_planner.py:60-94]()

---

## Main Entry Point: `loop`

```python
loop(v, angle, w_rot, t, direction, frames=None) → np.ndarray shape (4, 3)
```

`loop` is called every simulation step by the environment. It updates `_phi`, calls `step_trajectory` for each of the four legs, and returns the updated `_frame`.

**Parameters:**

| Parameter | Type | Description |
|---|---|---|
| `v` | float | Commanded forward speed |
| `angle` | float | Travel direction in degrees |
| `w_rot` | float | Rotational (yaw) speed |
| `t` | float | Gait period in seconds |
| `direction` | int | +1 forward, −1 backward |
| `frames` | ndarray or None | Rest foot positions; loaded from `Kinematics` if None |

**Default foot rest positions** (when `frames=None`):

```
FR: [ x_dist/2, -y_dist/2, -height ]
FL: [ x_dist/2,  y_dist/2, -height ]
BR: [-x_dist/2, -y_dist/2, -height ]
BL: [-x_dist/2,  y_dist/2, -height ]
```

These come from `Kinematics.x_dist`, `Kinematics.y_dist`, and `Kinematics.height`. The returned `_frame[i]` is the rest position plus the displacement from `step_trajectory`.

**Diagram: `loop()` Internal Call Structure**

```mermaid
flowchart TD
    loop["loop(v, angle, w_rot, t, direction, frames)"]
    phi_update["Update _phi\n_phi = (time.time() - _last_time) / t"]
    default_frames["Load default frames\nfrom Kinematics geometry\n(x_dist, y_dist, height)"]
    
    fr["step_trajectory(_phi + _offset[0], ...)\nFR leg"]
    fl["step_trajectory(_phi + _offset[1], ...)\nFL leg"]
    br["step_trajectory(_phi + _offset[2], ...)\nBR leg"]
    bl["step_trajectory(_phi + _offset[3], ...)\nBL leg"]
    
    stance_or_swing{"phi <= step_offset?"}
    stance["calculate_stance(phi_stance, v, angle)\ncalculate_stance(phi_stance, w_rot, circle_traj)"]
    swing["calculate_bezier_swing(phi_swing, v, angle, dir)\ncalculate_bezier_swing(phi_swing, w_rot, circle_traj, dir)"]
    
    sum_coord["coord = long + rot\nfor x, y, z"]
    frame_out["_frame[i] = frames[i] + coord"]
    output["return _frame  shape=(4,3)"]

    loop --> phi_update
    loop --> default_frames
    default_frames --> fr & fl & br & bl
    phi_update --> fr & fl & br & bl
    fr & fl & br & bl --> stance_or_swing
    stance_or_swing -->|"yes"| stance
    stance_or_swing -->|"no"| swing
    stance --> sum_coord
    swing --> sum_coord
    sum_coord --> frame_out
    frame_out --> output
```

Sources: [rex_gym/model/gait_planner.py:96-134]()

---

## Per-Leg Phase Offsets Visualized

**Diagram: Phase relationships across legs (walk mode)**

```mermaid
gantt
    title "Walk mode: stance windows per leg (phi 0.0 to 1.0)"
    dateFormat X
    axisFormat %s
    section "FR (offset 0.0)"
        "stance" : 0, 50
        "swing"  : 50, 100
    section "FL (offset 0.5)"
        "swing"  : 0, 0
        "stance" : 50, 100
    section "BR (offset 0.5)"
        "swing"  : 0, 0
        "stance" : 50, 100
    section "BL (offset 0.0)"
        "stance" : 0, 50
        "swing"  : 50, 100
```

In walk mode, FR+BL are in stance while FL+BR are in swing, then they swap — a standard trot pattern.

Sources: [rex_gym/model/gait_planner.py:15-17]()

---

## Summary of Public Interface

| Method | Signature | Returns |
|---|---|---|
| `__init__` | `(mode: str)` | — |
| `loop` | `(v, angle, w_rot, t, direction, frames=None)` | `np.ndarray (4, 3)` |
| `step_trajectory` | `(phi, v, angle, w_rot, center_to_foot, direction)` | `np.ndarray (3,)` |
| `calculate_stance` | `(phi_st, v, angle)` | `(x, y, z)` |
| `calculate_bezier_swing` | `(phi_sw, v, angle, direction)` | `(x, y, z)` |
| `bezier_curve` | `(t, k, point)` | `float` |
| `solve_bin_factor` | `(n, k)` | `float` |

Sources: [rex_gym/model/gait_planner.py:7-134]()

---

# Page: Terrain Generation

# Terrain Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/heightfield.gif](images/heightfield.gif)
- [images/hills.gif](images/hills.gif)
- [images/maze.gif](images/maze.gif)
- [rex_gym/model/terrain.py](rex_gym/model/terrain.py)
- [rex_gym/util/pybullet_data/grass.png](rex_gym/util/pybullet_data/grass.png)

</details>



This page documents the `Terrain` class in `rex_gym/model/terrain.py`, which is responsible for constructing simulation ground geometry inside PyBullet. It covers the three terrain *sources* (how height data is produced), the five terrain *types* (named configurations exposed to the CLI), the spawn-position lookup table, and the two public methods (`generate_terrain` and `update_terrain`).

For how terrain is selected at runtime from the command line, see the CLI Reference [2](). For how `RexGymEnv` instantiates and invokes `Terrain`, see the Base Environment page [3.2]().

---

## Module-Level Lookup Tables

Two module-level dictionaries act as the configuration registry for named terrain types.

### `FLAG_TO_FILENAME`

Maps a terrain type name to the relative path of its PNG heightmap asset. Only PNG-backed types appear here.

[rex_gym/model/terrain.py:9-12]()

| Key | PNG Path |
|---|---|
| `'mounts'` | `"heightmaps/wm_height_out.png"` |
| `'maze'` | `"heightmaps/Maze.png"` |

### `ROBOT_INIT_POSITION`

Maps each terrain type name to an `[x, y, z]` world-space spawn position for the robot. This compensates for the differing vertical scales of each heightmap.

[rex_gym/model/terrain.py:14-20]()

| Terrain Type | Spawn Position `[x, y, z]` | Notes |
|---|---|---|
| `'plane'` | `[0, 0, 0.21]` | Default flat ground |
| `'random'` | `[0, 0, 0.21]` | Low random perturbation |
| `'maze'` | `[0, 0, 0.21]` | Flat scale PNG |
| `'mounts'` | `[0, 0, 0.85]` | Elevated start (tall peaks) |
| `'hills'` | `[0, 0, 1.98]` | Highest spawn (CSV heightmap) |

---

## The `Terrain` Class

**File:** [rex_gym/model/terrain.py:23-106]()

```
Terrain(terrain_source, terrain_id, columns=256, rows=256)
```

| Parameter | Type | Purpose |
|---|---|---|
| `terrain_source` | `str` | Which generation strategy to use: `'random'`, `'csv'`, or `'png'` |
| `terrain_id` | `str` | Named terrain type used as key in `FLAG_TO_FILENAME` and `ROBOT_INIT_POSITION` |
| `columns` | `int` | Width of the heightfield grid (default 256) |
| `rows` | `int` | Height of the heightfield grid (default 256) |

The constructor seeds Python's `random` module with a fixed seed (`10`) so that `'random'` terrain is deterministic across runs.

[rex_gym/model/terrain.py:25-30]()

---

## Terrain Sources

The `terrain_source` parameter selects one of three distinct code paths inside `generate_terrain`.

**Diagram: Terrain Source Decision Tree**

```mermaid
flowchart TD
    S["generate_terrain(env)"] --> R{"terrain_source?"}
    R -->|"'random'"| RND["Procedural heightfield\nrandom.uniform per cell"]
    R -->|"'csv'"| CSV["File-based heightfield\nheightmaps/ground0.txt"]
    R -->|"'png'"| PNG["Image-based heightfield\nFLAG_TO_FILENAME[terrain_id]"]
    RND --> CB1["createCollisionShape\nGEOM_HEIGHTFIELD\nmeshScale=[.05,.05,1]"]
    CSV --> CB2["createCollisionShape\nGEOM_HEIGHTFIELD\nmeshScale=[.5,.5,.5]"]
    PNG --> ID{"terrain_id?"}
    ID -->|"'mounts'"| MNT["meshScale=[.1,.1,24]\n+ texture gimp_overlay_out.png"]
    ID -->|"'maze'"| MZ["meshScale=[.1,.1,1]\nno extra texture"]
    CB1 & CB2 & MNT & MZ --> MB["createMultiBody\nresetBasePositionAndOrientation"]
    MB --> VS["changeVisualShape\nrgbaColor=[1,1,1,1]"]
    MB --> STORE["self.terrain_shape = terrain_shape"]
```

Sources: [rex_gym/model/terrain.py:32-82]()

### `'random'` Source

Generates a 256×256 heightfield procedurally. Each 2×2 block of cells is assigned a uniform random height in `[0, height_perturbation_range]` (default `0.05`). The result is a low-amplitude bumpy surface.

[rex_gym/model/terrain.py:37-53]()

Key PyBullet parameters:

| Parameter | Value |
|---|---|
| `shapeType` | `GEOM_HEIGHTFIELD` |
| `meshScale` | `[0.05, 0.05, 1]` |
| `heightfieldTextureScaling` | `(rows - 1) / 2` |
| `numHeightfieldRows` | `rows` (256) |
| `numHeightfieldColumns` | `columns` (256) |

The body is positioned at world origin `[0, 0, 0]`.

### `'csv'` Source

Loads a pre-built heightmap from the file `"heightmaps/ground0.txt"` (relative to PyBullet's default data path). A grass texture (`rex_gym/util/pybullet_data/grass.png`) is applied to the visual shape. The body is offset to `[1, 0, 2]`.

[rex_gym/model/terrain.py:55-64]()

| Parameter | Value |
|---|---|
| `meshScale` | `[0.5, 0.5, 0.5]` |
| `heightfieldTextureScaling` | `128` |

### `'png'` Source

Loads a heightmap directly from a PNG image. The `terrain_id` selects the file via `FLAG_TO_FILENAME` and controls the vertical scale:

- **`'mounts'`** — vertical scale `24`, textured with `"heightmaps/gimp_overlay_out.png"`, body at `[0, 0, 2]`.
- **`'maze'`** — vertical scale `1`, no extra texture, body at `[0, 0, 0]`.

[rex_gym/model/terrain.py:67-79]()

---

## `generate_terrain` Method

[rex_gym/model/terrain.py:32-82]()

Signature: `generate_terrain(self, env, height_perturbation_range=0.05)`

This method operates on `env.pybullet_client` (the `BulletClient` wrapper instance owned by `RexGymEnv`). It:

1. Calls `setAdditionalSearchPath(pd.getDataPath())` to allow PyBullet to resolve heightmap file names relative to the `pybullet_data` package.
2. Disables debug rendering during setup via `configureDebugVisualizer(COV_ENABLE_RENDERING, 0)`.
3. Dispatches to the appropriate source path based on `self.terrain_source`.
4. Stores the resulting collision shape handle as `self.terrain_shape` (needed by `update_terrain`).
5. Sets `rgbaColor=[1, 1, 1, 1]` (white, fully opaque) on the visual shape.

> **Note:** The rendering is disabled but not explicitly re-enabled at the end of `generate_terrain`; there is a commented-out `configureDebugVisualizer` call at line 82 that would re-enable it. This is marked as a known issue in the source.

---

## `update_terrain` Method

[rex_gym/model/terrain.py:84-106]()

Signature: `update_terrain(self, height_perturbation_range=0.05)`

This method is **only active for `'random'` terrain** (checked via `flag_mapper.TERRAIN_TYPE['random']`). It regenerates the heightfield data in-place using `replaceHeightfieldIndex=self.terrain_shape`, which avoids destroying and recreating the PyBullet body.

The key difference from `generate_terrain` is the use of the `p.GEOM_CONCAVE_INTERNAL_EDGE` flag, which reduces the chance of the robot's feet getting stuck on internal triangle edges during simulation.

```
flags = p.GEOM_CONCAVE_INTERNAL_EDGE
```

It calls `p.createCollisionShape(...)` directly (using the top-level `pybullet` module `p`) rather than going through `env.pybullet_client`, since no environment reference is passed to this method.

---

## Integration with `RexGymEnv`

**Diagram: `Terrain` Class Integration Points**

```mermaid
flowchart LR
    subgraph "rex_gym/envs/rex_gym_env.py"
        ENV["RexGymEnv"]
        RESET["reset()"]
        STEP["step()"]
    end

    subgraph "rex_gym/model/terrain.py"
        TC["Terrain\n__init__(terrain_source, terrain_id)"]
        GT["generate_terrain(env)"]
        UT["update_terrain()"]
        FTF["FLAG_TO_FILENAME"]
        RIP["ROBOT_INIT_POSITION"]
    end

    subgraph "PyBullet"
        BC["BulletClient\n(env.pybullet_client)"]
        GH["GEOM_HEIGHTFIELD\ncollision shape"]
    end

    ENV -->|"instantiates"| TC
    TC --> FTF
    RIP -->|"robot spawn z"| ENV
    RESET -->|"calls"| GT
    GT -->|"uses"| BC
    BC -->|"createCollisionShape\ncreateMultiBody"| GH
    GH -->|"terrain_shape handle"| TC
    STEP -.->|"optionally calls"| UT
    UT -->|"p.createCollisionShape\nreplaceHeightfieldIndex"| GH
```

Sources: [rex_gym/model/terrain.py:1-106]()

`RexGymEnv` constructs a `Terrain` object using the `terrain_source` and `terrain_id` values passed through its constructor (from the CLI `--terrain` flag). On each `reset()`, `generate_terrain(env)` is called to build the heightfield geometry. The `ROBOT_INIT_POSITION` dict is read to place the robot at an appropriate height above the terrain surface.

---

## Terrain Type Summary

**Diagram: Terrain Type to Source and Asset Mapping**

```mermaid
graph LR
    subgraph "CLI --terrain flag value"
        PLANE["'plane'"]
        RANDOM["'random'"]
        HILLS["'hills'"]
        MOUNTS["'mounts'"]
        MAZE["'maze'"]
    end

    subgraph "terrain_source value"
        SRC_NONE["no Terrain object\n(default PyBullet plane)"]
        SRC_RANDOM["'random'\nprocedural generation"]
        SRC_CSV["'csv'\nheightmaps/ground0.txt"]
        SRC_PNG["'png'\nFLAG_TO_FILENAME lookup"]
    end

    subgraph "ROBOT_INIT_POSITION z"
        Z021["z = 0.21"]
        Z085["z = 0.85"]
        Z198["z = 1.98"]
    end

    PLANE --> SRC_NONE --> Z021
    RANDOM --> SRC_RANDOM --> Z021
    HILLS --> SRC_CSV --> Z198
    MOUNTS --> SRC_PNG --> Z085
    MAZE --> SRC_PNG --> Z021
```

Sources: [rex_gym/model/terrain.py:9-20]()

| Terrain Type | `terrain_source` | Asset File | `meshScale` (Z) | Robot Spawn Z |
|---|---|---|---|---|
| `plane` | *(none)* | *(default plane)* | — | `0.21` |
| `random` | `'random'` | procedural | `1` | `0.21` |
| `hills` | `'csv'` | `heightmaps/ground0.txt` | `0.5` | `1.98` |
| `mounts` | `'png'` | `heightmaps/wm_height_out.png` | `24` | `0.85` |
| `maze` | `'png'` | `heightmaps/Maze.png` | `1` | `0.21` |

---

## Asset Files Referenced

| File | Role |
|---|---|
| `heightmaps/ground0.txt` | CSV heightmap for `hills` terrain |
| `heightmaps/wm_height_out.png` | PNG heightmap for `mounts` terrain |
| `heightmaps/Maze.png` | PNG heightmap for `maze` terrain |
| `heightmaps/gimp_overlay_out.png` | Color texture overlaid on `mounts` |
| `rex_gym/util/pybullet_data/grass.png` | Texture applied to `hills` (CSV) terrain |

The PNG heightmap files are resolved relative to PyBullet's built-in data path (set via `setAdditionalSearchPath`). The grass texture is resolved relative to `rex_gym`'s own `util/pybullet_data` directory via `rpd.getDataPath()`.

Sources: [rex_gym/model/terrain.py:1-8](), [rex_gym/model/terrain.py:59-75]()

---

# Page: URDF and Simulation Assets

# URDF and Simulation Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rex_gym/agents/scripts/__init__.py](rex_gym/agents/scripts/__init__.py)
- [rex_gym/util/pybullet_data/assets/urdf/rex.urdf](rex_gym/util/pybullet_data/assets/urdf/rex.urdf)
- [rex_gym/util/pybullet_data/cube.mtl](rex_gym/util/pybullet_data/cube.mtl)
- [rex_gym/util/pybullet_data/cube.obj](rex_gym/util/pybullet_data/cube.obj)
- [rex_gym/util/pybullet_data/cube.png](rex_gym/util/pybullet_data/cube.png)
- [rex_gym/util/pybullet_data/cube_small.urdf](rex_gym/util/pybullet_data/cube_small.urdf)

</details>



This page describes the static data files that define the Rex robot's physical model in PyBullet: the `rex.urdf` kinematic description, the STL mesh assets it references, and the `cube_small.urdf` goal-marker object. It covers the link/joint hierarchy, physical parameters, collision geometry, and mesh references embedded in these files.

For how the `Rex` class loads and manages these assets at runtime, see [4.1](#4.1). For how terrain assets are generated separately, see [4.5](#4.5).

---

## Asset Directory Layout

All simulation data lives under `rex_gym/util/pybullet_data/`. The directory contains:

| Path | Purpose |
|---|---|
| `assets/urdf/rex.urdf` | Main robot kinematic description |
| `assets/urdf/stl/` | STL mesh files for all visual/collision geometry |
| `cube_small.urdf` | Goal-marker object used by turn and go environments |
| `cube.obj` | OBJ mesh for the goal cube |
| `cube.mtl` | Material definition for cube.obj |
| `cube.png` | Texture for the cube |

---

## rex.urdf — Kinematic Tree

[rex_gym/util/pybullet_data/assets/urdf/rex.urdf:1-610]()

The URDF defines a robot named `rex` with a single floating root link (`base_link`) and four symmetric leg chains hanging off it. Each leg chain has three revolute (motorized) joints.

### Link Hierarchy

**Kinematic tree for `rex.urdf`**

```mermaid
graph TD
    BL["base_link\n(root, 1.20 kg)"]
    CFL["chassis_front_link\n(0.05 kg, fixed)"]
    CRL["chassis_rear_link\n(0.05 kg, fixed)"]

    FLSH["front_left_shoulder_link\n(0.10 kg)"]
    FLLE["front_left_leg_link\n(0.10 kg)"]
    FLLC["front_left_leg_link_cover\n(0.5 kg, fixed)"]
    FLFO["front_left_foot_link\n(0.10 kg)"]
    FLTO["front_left_toe_link\n(0.005 kg, fixed)"]

    FRSH["front_right_shoulder_link\n(0.10 kg)"]
    FRLE["front_right_leg_link\n(0.10 kg)"]
    FRLC["front_right_leg_link_cover\n(0.5 kg, fixed)"]
    FRFO["front_right_foot_link\n(0.10 kg)"]
    FRTO["front_right_toe_link\n(0.005 kg, fixed)"]

    RLSH["rear_left_shoulder_link\n(0.10 kg)"]
    RLLE["rear_left_leg_link\n(0.10 kg)"]
    RLLC["rear_left_leg_link_cover\n(0.5 kg, fixed)"]
    RLFO["rear_left_foot_link\n(0.10 kg)"]
    RLTO["rear_left_toe_link\n(0.005 kg, fixed)"]

    RRSH["rear_right_shoulder_link\n(0.10 kg)"]
    RRLE["rear_right_leg_link\n(0.10 kg)"]
    RRLC["rear_right_leg_link_cover\n(0.5 kg, fixed)"]
    RRFO["rear_right_foot_link\n(0.10 kg)"]
    RRTO["rear_right_toe_link\n(0.005 kg, fixed)"]

    BL --> CFL
    BL --> CRL

    BL -->|"motor_front_left_shoulder\n(revolute, X-axis)"| FLSH
    FLSH -->|"motor_front_left_leg\n(revolute, Y-axis)"| FLLE
    FLLE -->|"front_left_leg_cover_joint\n(fixed)"| FLLC
    FLLE -->|"foot_motor_front_left\n(revolute, Y-axis)"| FLFO
    FLFO -->|"front_left_toe\n(fixed)"| FLTO

    BL -->|"motor_front_right_shoulder\n(revolute, X-axis)"| FRSH
    FRSH -->|"motor_front_right_leg\n(revolute, Y-axis)"| FRLE
    FRLE -->|"front_right_leg_cover_joint\n(fixed)"| FRLC
    FRLE -->|"foot_motor_front_right\n(revolute, Y-axis)"| FRFO
    FRFO -->|"front_right_toe\n(fixed)"| FRTO

    BL -->|"motor_rear_left_shoulder\n(revolute, X-axis)"| RLSH
    RLSH -->|"motor_rear_left_leg\n(revolute, Y-axis)"| RLLE
    RLLE -->|"rear_left_leg_cover_joint\n(fixed)"| RLLC
    RLLE -->|"foot_motor_rear_left\n(revolute, Y-axis)"| RLFO
    RLFO -->|"rear_left_toe\n(fixed)"| RLTO

    BL -->|"motor_rear_right_shoulder\n(revolute, X-axis)"| RRSH
    RRSH -->|"motor_rear_right_leg\n(revolute, Y-axis)"| RRLE
    RRLE -->|"rear_right_leg_cover_joint\n(fixed)"| RRLC
    RRLE -->|"foot_motor_rear_right\n(revolute, Y-axis)"| RRFO
    RRFO -->|"rear_right_toe\n(fixed)"| RRTO
```

Sources: [rex_gym/util/pybullet_data/assets/urdf/rex.urdf:14-609]()

---

### Revolute Joints and Motor Limits

There are **12 revolute joints** total — three per leg. These are the joints controlled by the RL policy and executed by the `MotorModel`. Fixed joints (toe attachments, leg covers, chassis panels) carry no motor index.

**Joint naming convention:** `motor_<position>_<segment>` for shoulders and legs; `foot_motor_<position>` for the knee/foot joint.

| Joint Name | Axis | Parent → Child | Lower (rad) | Upper (rad) | Max Velocity (rad/s) | Max Effort (N·m) | Damping | Friction |
|---|---|---|---|---|---|---|---|---|
| `motor_front_left_shoulder` | X | `base_link` → `front_left_shoulder_link` | -1.0 | 1.0 | 0.7 | 100.0 | 0.0 | 0.5 |
| `motor_front_left_leg` | Y | `front_left_shoulder_link` → `front_left_leg_link` | -2.17 | 0.97 | 0.5 | 100.0 | 0.0 | 0.0 |
| `foot_motor_front_left` | Y | `front_left_leg_link` → `front_left_foot_link` | -0.1 | 2.59 | 0.5 | 100.0 | 0.0 | 0.5 |
| `motor_front_right_shoulder` | X | `base_link` → `front_right_shoulder_link` | -1.0 | 1.0 | 0.7 | 100.0 | 0.0 | 0.5 |
| `motor_front_right_leg` | Y | `front_right_shoulder_link` → `front_right_leg_link` | -2.17 | 0.97 | 0.5 | 100.0 | 0.0 | 0.0 |
| `foot_motor_front_right` | Y | `front_right_leg_link` → `front_right_foot_link` | -0.1 | 2.59 | 0.5 | 100.0 | 0.0 | 0.5 |
| `motor_rear_left_shoulder` | X | `base_link` → `rear_left_shoulder_link` | -1.0 | 1.0 | 0.7 | 100.0 | 0.0 | 0.5 |
| `motor_rear_left_leg` | Y | `rear_left_shoulder_link` → `rear_left_leg_link` | -2.17 | 0.97 | 0.5 | 100.0 | 0.0 | 0.0 |
| `foot_motor_rear_left` | Y | `rear_left_leg_link` → `rear_left_foot_link` | -0.1 | 2.59 | 0.5 | 100.0 | 0.0 | 0.5 |
| `motor_rear_right_shoulder` | X | `base_link` → `rear_right_shoulder_link` | -1.0 | 1.0 | 0.7 | 100.0 | 0.0 | 0.5 |
| `motor_rear_right_leg` | Y | `rear_right_shoulder_link` → `rear_right_leg_link` | -2.17 | 0.97 | 0.5 | 100.0 | 0.0 | 0.0 |
| `foot_motor_rear_right` | Y | `rear_right_leg_link` → `rear_right_foot_link` | -0.1 | 2.59 | 0.5 | 100.0 | 0.0 | 0.5 |

Sources: [rex_gym/util/pybullet_data/assets/urdf/rex.urdf:201-234](), [rex_gym/util/pybullet_data/assets/urdf/rex.urdf:326-359](), [rex_gym/util/pybullet_data/assets/urdf/rex.urdf:451-484](), [rex_gym/util/pybullet_data/assets/urdf/rex.urdf:576-609]()

---

### Shoulder Attachment Points

The four shoulder joints connect to `base_link` at fixed offsets. The front/rear axis is X, and left/right is Y:

| Leg | Shoulder Origin (x, y, z) |
|---|---|
| front_left | -0.093, -0.036, 0.0 |
| front_right | -0.093, +0.036, 0.0 |
| rear_left | +0.093, -0.036, 0.0 |
| rear_right | +0.093, +0.036, 0.0 |

Sources: [rex_gym/util/pybullet_data/assets/urdf/rex.urdf:201-208](), [rex_gym/util/pybullet_data/assets/urdf/rex.urdf:326-333](), [rex_gym/util/pybullet_data/assets/urdf/rex.urdf:451-458](), [rex_gym/util/pybullet_data/assets/urdf/rex.urdf:576-583]()

---

### Leg Segment Offsets

Within each leg chain, the segment-to-segment joint origins define limb lengths:

| Segment | Joint Origin (x, y, z) | Effective length |
|---|---|---|
| Shoulder → leg | (0, ∓0.052, 0) | 52 mm lateral hip offset |
| Leg → foot | (-0.01, 0, -0.12) | 120 mm upper leg length |
| Foot → toe | (0, 0, -0.115) | 115 mm lower leg length |

Sources: [rex_gym/util/pybullet_data/assets/urdf/rex.urdf:209-234]()

---

### Physical Properties

**`base_link`:** The main chassis body.
- Mass: 1.20 kg
- Collision box: 0.14 m × 0.11 m × 0.07 m
- Inertia tensor: diagonal identity (simplified, `ixx=iyy=izz=100`)

**Shoulder links:** 0.10 kg each, box 44 mm × 38 mm × 70 mm

**Leg links:** 0.10 kg each, box 28 mm × 36 mm × 120 mm (collision centered at z=−50 mm)

**Foot links:** 0.10 kg each, box 26 mm × 20 mm × 115 mm

**Toe links:** 0.005 kg each; use the actual `stl/foot.stl` mesh for collision, with `contact_coefficients mu="100.0"` for high ground friction

The toe link is the only link where mesh-based collision is used instead of a bounding box, which ensures accurate foot-contact detection with the terrain.

Sources: [rex_gym/util/pybullet_data/assets/urdf/rex.urdf:15-200]()

---

### STL Mesh References

All visual meshes are loaded from the `stl/` subdirectory relative to the URDF file. Every mesh uses a uniform scale of `0.001 0.001 0.001` (source units are millimeters; PyBullet works in meters).

| STL File | Used By | Material |
|---|---|---|
| `stl/mainbody.stl` | `base_link` (visual) | black |
| `stl/frontpart.stl` | `chassis_front_link` (visual) | yellow |
| `stl/backpart.stl` | `chassis_rear_link` (visual) | yellow |
| `stl/lshoulder.stl` | `front_left_shoulder_link`, `rear_left_shoulder_link` | black |
| `stl/rshoulder.stl` | `front_right_shoulder_link`, `rear_right_shoulder_link` | black |
| `stl/larm.stl` | `front_left_leg_link`, `rear_left_leg_link` | black |
| `stl/rarm.stl` | `front_right_leg_link`, `rear_right_leg_link` | black |
| `stl/larm_cover.stl` | `front_left_leg_link_cover`, `rear_left_leg_link_cover` | yellow |
| `stl/rarm_cover.stl` | `front_right_leg_link_cover`, `rear_right_leg_link_cover` | yellow |
| `stl/lfoot.stl` | `front_left_foot_link`, `rear_left_foot_link` | black |
| `stl/rfoot.stl` | `front_right_foot_link`, `rear_right_foot_link` | black |
| `stl/foot.stl` | all four `*_toe_link` (visual **and** collision) | grey |

Three named materials are declared globally in the URDF: `yellow` (rgba 0.92, 0.83, 0.0, 1), `black` (rgba 0.1, 0.1, 0.1, 1), and `grey` (rgba 0.6, 0.6, 0.6, 1).

Sources: [rex_gym/util/pybullet_data/assets/urdf/rex.urdf:1-12](), [rex_gym/util/pybullet_data/assets/urdf/rex.urdf:15-200]()

---

### Commented-Out Lidar Link

The URDF contains a commented-out section for a lidar sensor backpack (`lidar_link` / `base_lidar` joint), marked with `@TODO add lidar sensor`. This feature is not active in any current environment.

Sources: [rex_gym/util/pybullet_data/assets/urdf/rex.urdf:35-60]()

---

## cube_small.urdf — Goal Marker

[rex_gym/util/pybullet_data/cube_small.urdf:1-29]()

This asset is a small red cube placed in the simulation as a visual target marker. It is used by the turn environment (`RexTurnEnv`) and the go environment (`RexGoEnv`) to mark the goal location in the rendered simulation view. See [3.5](#3.5) and [3.6](#3.6) for how it is spawned.

**Structure:**
- Single link: `baseLink`
- Mass: 0.1 kg
- Collision: box 0.05 m × 0.05 m × 0.05 m
- Visual: `cube.obj` mesh scaled to 0.05 × 0.05 × 0.05
- Friction: `lateral_friction value="1.0"` with `friction_anchor`
- Color: declared as "white" material with `rgba="255 0 0 1"` (appears red)

The supporting assets for `cube_small.urdf`:

| File | Role |
|---|---|
| `cube.obj` | 8-vertex unit cube mesh with UV coordinates |
| `cube.mtl` | Material definition; references `cube.png` as diffuse texture |
| `cube.png` | PNG texture applied to the cube |

Sources: [rex_gym/util/pybullet_data/cube_small.urdf:1-29](), [rex_gym/util/pybullet_data/cube.obj:1-48](), [rex_gym/util/pybullet_data/cube.mtl:1-16]()

---

## Asset Loading in the Simulation

**Asset loading path through code entities**

```mermaid
flowchart TD
    RexGymEnv["RexGymEnv\nenvs/rex_gym_env.py"]
    Rex["Rex\nmodel/rex.py"]
    URDF["rex.urdf\nutil/pybullet_data/assets/urdf/rex.urdf"]
    STLs["stl/*.stl\nvisual meshes"]
    BC["BulletClient\n(PyBullet wrapper)"]
    PB["PyBullet\n(physics engine)"]
    TurnEnv["RexTurnEnv\nenvs/gym/turn_env.py"]
    GoEnv["RexGoEnv\nenvs/gym/go_env.py"]
    CubeURDF["cube_small.urdf\nutil/pybullet_data/cube_small.urdf"]
    CubeMesh["cube.obj\nutil/pybullet_data/cube.obj"]

    RexGymEnv -->|"instantiates"| Rex
    RexGymEnv -->|"uses"| BC
    Rex -->|"loadURDF(rex.urdf)"| BC
    BC -->|"physics API"| PB
    URDF -->|"loaded by"| PB
    STLs -->|"referenced by"| URDF

    TurnEnv -->|"loadURDF(cube_small.urdf)"| BC
    GoEnv -->|"loadURDF(cube_small.urdf)"| BC
    CubeURDF -->|"loaded by"| PB
    CubeMesh -->|"referenced by"| CubeURDF
```

Sources: [rex_gym/util/pybullet_data/assets/urdf/rex.urdf:1-10](), [rex_gym/util/pybullet_data/cube_small.urdf:1-29]()

---

## Joint Index Mapping

Because the URDF has both revolute and fixed joints, the PyBullet joint indices are not contiguous across only the revolute joints. The `Rex` class (see [4.1](#4.1)) maintains explicit motor-ID lists that skip over fixed joints (toe attachments, leg covers, chassis joints) to address only the 12 revolute motors.

The ordering of joints as PyBullet parses the URDF follows document order. The table below summarizes which joints are motorized versus structural:

| Joint | Type | Motorized |
|---|---|---|
| `chassis_base_front` | fixed | No |
| `chassis_base_rear` | fixed | No |
| `motor_front_left_shoulder` | revolute | **Yes** |
| `motor_front_left_leg` | revolute | **Yes** |
| `front_left_leg_cover_joint` | fixed | No |
| `foot_motor_front_left` | revolute | **Yes** |
| `front_left_toe` | fixed | No |
| `motor_front_right_shoulder` | revolute | **Yes** |
| `motor_front_right_leg` | revolute | **Yes** |
| `front_right_leg_cover_joint` | fixed | No |
| `foot_motor_front_right` | revolute | **Yes** |
| `front_right_toe` | fixed | No |
| `motor_rear_left_shoulder` | revolute | **Yes** |
| `motor_rear_left_leg` | revolute | **Yes** |
| `rear_left_leg_cover_joint` | fixed | No |
| `foot_motor_rear_left` | revolute | **Yes** |
| `rear_left_toe` | fixed | No |
| `motor_rear_right_shoulder` | revolute | **Yes** |
| `motor_rear_right_leg` | revolute | **Yes** |
| `rear_right_leg_cover_joint` | fixed | No |
| `foot_motor_rear_right` | revolute | **Yes** |
| `rear_right_toe` | fixed | No |

Sources: [rex_gym/util/pybullet_data/assets/urdf/rex.urdf:82-609]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rex_gym/agents/scripts/configs.py](rex_gym/agents/scripts/configs.py)
- [rex_gym/cli/entry_point.py](rex_gym/cli/entry_point.py)
- [rex_gym/playground/policy_player.py](rex_gym/playground/policy_player.py)
- [rex_gym/playground/trainer.py](rex_gym/playground/trainer.py)

</details>



This page covers the end-to-end training pipeline: how a CLI invocation becomes a running PPO training session, how per-task configurations are selected, how parallel environments are constructed and wrapped, and how a finished checkpoint is loaded for inference.

- For the `Trainer` class internals, see [Trainer](#5.1).
- For the full set of PPO hyperparameters and per-task configs, see [PPO Configuration](#5.2).
- For checkpoint format and `PolicyPlayer` execution, see [Pre-trained Policies](#5.3).
- For wrapper details, see [Environment Wrappers](#3.9).

---

## Overview

The training system has three main responsibilities:

1. **Configuration resolution** — map an environment ID and signal type to a named config function in `configs.py`.
2. **Batch environment construction** — instantiate *N* parallel gym environments, each wrapped for duration limiting, observation normalization, and action clipping.
3. **PPO execution** — run a TensorFlow PPO graph against the batch environments, periodically writing checkpoints to a log directory.

The inference path (`PolicyPlayer`) is the reverse: load a checkpoint, construct a single rendered environment, and step through it.

**Training System: Module Responsibilities**

```mermaid
flowchart LR
    CLI["rex_gym/cli/entry_point.py\ntrain command"] --> Trainer["rex_gym/playground/trainer.py\nTrainer"]
    Trainer --> configs["rex_gym/agents/scripts/configs.py\nconfigs.&lt;env_id&gt;()"]
    Trainer --> utility["rex_gym/agents/scripts/utility.py\ndefine_batch_env\ndefine_simulation_graph\ndefine_saver"]
    Trainer --> wrappers["rex_gym/agents/tools/wrappers.py\nLimitDuration\nRangeNormalize\nClipAction\nConvertTo32Bit"]
    Trainer --> Loop["rex_gym/agents/tools/loop.py\nLoop"]
    configs --> PPOAlgorithm["rex_gym/agents/ppo/algorithm.py\nPPOAlgorithm"]
    configs --> networks["rex_gym/agents/scripts/networks.py\nForwardGaussianPolicy"]

    CLI2["rex_gym/cli/entry_point.py\npolicy command"] --> PolicyPlayer["rex_gym/playground/policy_player.py\nPolicyPlayer"]
    PolicyPlayer --> SimplePPO["rex_gym/agents/ppo/simple_ppo_agent.py\nSimplePPOPolicy"]
    PolicyPlayer --> ckpt["policies/\nTF Checkpoints"]
```

Sources: [rex_gym/playground/trainer.py:1-16](), [rex_gym/playground/policy_player.py:1-11](), [rex_gym/cli/entry_point.py:1-6]()

---

## CLI to Trainer Handoff

The `train` CLI command in [rex_gym/cli/entry_point.py:34-54]() assembles environment keyword arguments and resolves the signal type, then delegates entirely to `Trainer`.

The important parameters passed from CLI to `Trainer.__init__` are:

| CLI flag | `Trainer` attribute | Effect |
|---|---|---|
| `--env` | `env_id` | Base env name (e.g. `gallop`) |
| `--open-loop` / `--inverse-kinematics` | `signal_type` | Appended to env ID: `gallop_ol` or `gallop_ik` |
| `--log-dir` | `log_dir` | Root directory for timestamped run subdirectory |
| `--playground` | `playground` | Single agent, rendering enabled |
| `--agents-number` | `agents` | Overrides config's `num_agents` |
| `--terrain`, `--mark`, `--arg` | `args` dict | Forwarded to `gym.make()` |

If no signal type is given on the CLI, `flag_mapper.DEFAULT_SIGNAL[env_id]` supplies the default ([rex_gym/playground/trainer.py:25-29]()).

The final environment string — e.g. `gallop_ol` — is used both as the config function name (`configs.gallop_ol()`) and as part of the log directory name.

Sources: [rex_gym/cli/entry_point.py:34-54](), [rex_gym/playground/trainer.py:18-29]()

---

## Config Resolution

`start_training()` calls `getattr(configs, self.env_id)()` to retrieve the config dictionary for the current task ([rex_gym/playground/trainer.py:133]()). The result is wrapped in an `AttrDict` for attribute-style access.

**Config function → Gym environment mapping**

| Config function | Gym env ID | `max_length` | `steps` |
|---|---|---|---|
| `gallop_ik()` | `RexGalloping-v0` | 2000 | 1 M |
| `gallop_ol()` | `RexGalloping-v0` | 2000 | 2 M |
| `walk_ik()` | `RexWalk-v0` | 2000 | 1 M |
| `walk_ol()` | `RexWalk-v0` | 2000 | 2 M |
| `turn_ik()` | `RexTurn-v0` | 1000 | 1 M |
| `turn_ol()` | `RexTurn-v0` | 1000 | 1 M |
| `standup_ol()` | `RexStandup-v0` | 500 | 1 M |
| `go()` | `RexGo-v0` | 1000 | 5 M |
| `poses_ik()` | `RexPoses-v0` | 1000 | 1 M |

All configs share the same `default()` base ([rex_gym/agents/scripts/configs.py:21-49]()), which sets `num_agents=25`, `eval_episodes=25`, and the `ForwardGaussianPolicy` network with Adam optimizers.

Sources: [rex_gym/agents/scripts/configs.py:21-139](), [rex_gym/playground/trainer.py:128-138]()

---

## Training Pipeline

**`start_training()` → `_train()` execution flow**

```mermaid
flowchart TD
    start_training["Trainer.start_training()"] --> setup_logging["utility.set_up_logging()"]
    setup_logging --> mk_logdir["Build timestamped log dir\nos.path.join(log_dir, timestamp-env_id)"]
    mk_logdir --> load_config["configs.&lt;env_id&gt;()\nwrapped in AttrDict"]
    load_config --> save_config["utility.save_config(config, logdir)\nserializes config to disk"]
    save_config --> detect_os["platform.system()\nenable_processes = not Windows"]
    detect_os --> _train["Trainer._train(config, env_processes)"]

    _train --> reset_graph["tf.reset_default_graph()"]
    reset_graph --> patch_config["Patch config:\nconfig.network = partial(define_network)\nconfig.policy_optimizer = tf.train.AdamOptimizer\nconfig.value_optimizer = tf.train.AdamOptimizer"]
    patch_config --> cpu_device["tf.device('/cpu:0')"]
    cpu_device --> batch_env["utility.define_batch_env(\n  _create_environment,\n  num_agents,\n  env_processes\n)"]
    batch_env --> sim_graph["utility.define_simulation_graph(\n  batch_env,\n  PPOAlgorithm,\n  config\n)"]
    sim_graph --> define_loop["Trainer._define_loop(\n  graph, logdir,\n  train_steps, eval_steps\n)"]
    define_loop --> tf_session["tf.Session()"]
    tf_session --> init_vars["utility.initialize_variables(\n  sess, saver, logdir\n)"]
    init_vars --> run_loop["Loop.run(sess, saver, total_steps)\nyields scores per epoch"]
    run_loop --> close["batch_env.close()"]
```

Sources: [rex_gym/playground/trainer.py:89-138]()

---

## Environment Construction and Wrapping

`_create_environment(config)` in [rex_gym/playground/trainer.py:31-53]() creates one environment instance. It is called once per agent by `utility.define_batch_env`.

In playground mode (`--playground`), `render=True` and `debug=True` are injected into the `args` dict before `gym.make()` is called. In normal training, `debug=False`.

Each environment instance is wrapped in the following fixed sequence:

```
gym.make(config.env, **args)
  └─ LimitDuration(env, config.max_length)
       └─ RangeNormalize(env)
            └─ ClipAction(env)
                 └─ ConvertTo32Bit(env)
```

| Wrapper | Purpose |
|---|---|
| `LimitDuration` | Hard-caps episode length to `config.max_length` steps |
| `RangeNormalize` | Normalizes observation and action spaces to `[-1, 1]` |
| `ClipAction` | Clips actions to the normalized action space bounds |
| `ConvertTo32Bit` | Casts all observations and rewards to `float32` |

When `env_processes=True` (all non-Windows platforms), `define_batch_env` further wraps each environment in `ExternalProcess` so each of the *N* agents runs in its own subprocess.

Sources: [rex_gym/playground/trainer.py:31-53](), [rex_gym/playground/trainer.py:109-115]()

---

## Training Loop Structure

`_define_loop` ([rex_gym/playground/trainer.py:55-87]()) configures a `Loop` object with two phases per epoch:

| Phase | Steps per epoch | Checkpoints | `is_training` |
|---|---|---|---|
| `train` | `update_every × max_length` | Never | `True` |
| `eval` | `eval_episodes × max_length` | Every `10 × eval_steps` | `False` |

The total number of steps across all epochs is:

```
total_steps = int(steps / update_every * (update_every + eval_episodes))
```

Logs are written every `train_steps // 2` steps during training and every `eval_steps // 2` steps during evaluation. Episode-related TF variables are excluded from checkpoints (the regex `r'.*_temporary/.*'`) since Python environment state is not serialized.

Sources: [rex_gym/playground/trainer.py:55-87](), [rex_gym/playground/trainer.py:114-119]()

---

## Playground Mode

Passing `--playground true` on the CLI sets `num_agents=1` regardless of config or `--agents-number`, and enables rendering ([rex_gym/playground/trainer.py:111]()). This is useful for visually inspecting training progress without running a full 25-agent batch. It is not intended for producing production-quality checkpoints.

Sources: [rex_gym/playground/trainer.py:110-112](), [rex_gym/cli/entry_point.py:40-41]()

---

## Checkpoint to Policy: Inference Path

After training, checkpoints are written under the timestamped log directory. Pre-trained checkpoints for bundled policies are stored under `policies/` in the repo.

`PolicyPlayer.play()` ([rex_gym/playground/policy_player.py:21-51]()) performs the following steps:

1. Resolve signal type from `flag_mapper.DEFAULT_SIGNAL` if not provided.
2. Build `policy_id` as `"{env_id}_{signal_type}"` and look up the checkpoint path in `flag_mapper.ENV_ID_TO_POLICY`.
3. Call `utility.load_config(policy_dir)` to reconstruct the config from the serialized file on disk.
4. Instantiate the environment directly (single env, `render=True`).
5. Create a `SimplePPOPolicy` in a `tf.Session`, pointing it at the checkpoint file.
6. Loop: call `agent.get_action([observation])`, step the environment, repeat until `done`.

**Inference data flow**

```mermaid
sequenceDiagram
    participant CLI as "CLI (entry_point.py)"
    participant PP as "PolicyPlayer"
    participant FM as "flag_mapper"
    participant Util as "utility"
    participant Agent as "SimplePPOPolicy"
    participant Env as "Gym Env (rendered)"

    CLI->>PP: "play()"
    PP->>FM: "DEFAULT_SIGNAL[env_id]"
    FM-->>PP: "signal_type (e.g. 'ol')"
    PP->>FM: "ENV_ID_TO_POLICY[policy_id]"
    FM-->>PP: "(policy_path, checkpoint_name)"
    PP->>Util: "load_config(policy_dir)"
    Util-->>PP: "config (network, layers)"
    PP->>Agent: "SimplePPOPolicy(sess, env, network, checkpoint)"
    loop "until done"
        Agent->>Env: "action = get_action([obs])"
        Env->>Agent: "obs, reward, done"
    end
```

Sources: [rex_gym/playground/policy_player.py:21-51](), [rex_gym/cli/entry_point.py:25-31]()

---

# Page: Trainer

# Trainer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rex_gym/cli/entry_point.py](rex_gym/cli/entry_point.py)
- [rex_gym/playground/policy_player.py](rex_gym/playground/policy_player.py)
- [rex_gym/playground/trainer.py](rex_gym/playground/trainer.py)

</details>



This page documents the `Trainer` class in [`rex_gym/playground/trainer.py`](), which is the entry point for launching a PPO training session. It covers the full `start_training()` lifecycle: config resolution, TensorFlow graph construction, environment batching, and the train/eval loop.

For the PPO configuration values consumed by `Trainer`, see [PPO Configuration](#5.2). For running a pre-trained policy without training, see [Pre-trained Policies](#5.3). For the environment wrappers applied during training, see [Environment Wrappers](#3.9).

---

## Overview

`Trainer` is the object the CLI instantiates when the user runs `rex-gym train`. It owns the entire training session lifecycle: resolving the environment ID and signal type, loading the task config, constructing the batch environment, building the TensorFlow computation graph, and running the training loop until the step budget is exhausted.

**Training path summary:**

```mermaid
flowchart TD
    cli["CLI train command\ncli/entry_point.py"]
    trainer["Trainer.__init__\n(env_id, args, playground, log_dir, agents_number, signal_type)"]
    start["Trainer.start_training()"]
    config["configs.<env_id>()\nagents/scripts/configs.py"]
    save_config["utility.save_config()\nserialize config to log_dir"]
    train["Trainer._train(config, env_processes)"]
    batch_env["utility.define_batch_env()\nN parallel environments"]
    graph["utility.define_simulation_graph()\nPPO TF graph"]
    loop["Trainer._define_loop()\nLoop: train + eval phases"]
    session["tf.Session\nutility.initialize_variables()"]
    run["loop.run(sess, saver, total_steps)"]
    ckpt["TF checkpoint\nwritten to log_dir"]

    cli --> trainer --> start
    start --> config --> save_config --> train
    train --> batch_env
    train --> graph
    train --> loop
    train --> session --> run
    run --> ckpt
```

Sources: [`rex_gym/playground/trainer.py:1-139`](), [`rex_gym/cli/entry_point.py:34-54`]()

---

## Constructor

[`rex_gym/playground/trainer.py:18-29`]()

| Parameter | Type | Purpose |
|---|---|---|
| `env_id` | `str` | Base environment name (e.g. `gallop`, `walk`) |
| `args` | `dict` | Keyword args forwarded to `gym.make()` (terrain, mark, etc.) |
| `playground` | `bool` | Single-agent mode with rendering enabled |
| `log_dir` | `str` | Root directory for checkpoints and summaries |
| `agents_number` | `int \| None` | Override for parallel agent count; `None` = use config default |
| `signal_type` | `str \| None` | `'ol'` or `'ik'`; `None` = resolved from `flag_mapper.DEFAULT_SIGNAL` |

The constructor resolves the final `env_id` by appending the signal type suffix:

```
self.env_id = f"{env_id}_{env_signal}"   # e.g. "gallop_ol"
```

This compound ID is then used to look up the task-specific config function in `configs.py` and to construct the timestamped log directory name.

Sources: [`rex_gym/playground/trainer.py:18-29`]()

---

## `start_training()` Lifecycle

[`rex_gym/playground/trainer.py:128-138`]()

`start_training()` is the only public method. Its steps in order:

1. **Logging setup** — calls `utility.set_up_logging()`.
2. **Log directory** — creates a timestamped subdirectory: `<log_dir>/<YYYYMMDDTHHMMSS>-<env_id>/`.
3. **Config loading** — calls `getattr(configs, self.env_id)()` to get the task-specific config, wraps it in `AttrDict`.
4. **Config serialization** — calls `utility.save_config(config, full_logdir)` to write the config to the log directory for reproducibility.
5. **Platform check** — sets `enable_processes = False` on Windows, `True` otherwise (Python `multiprocessing` is incompatible with PyBullet on Windows).
6. **Training loop** — calls `self._train(config, enable_processes)` and logs each yielded score.

```mermaid
sequenceDiagram
    participant CLI as "CLI (entry_point.py)"
    participant T as "Trainer"
    participant U as "utility"
    participant C as "configs.py"

    CLI->>T: "start_training()"
    T->>U: "set_up_logging()"
    T->>C: "getattr(configs, env_id)()"
    C-->>T: "raw config dict"
    T->>U: "save_config(config, full_logdir)"
    U-->>T: "AttrDict config (with logdir set)"
    T->>T: "_train(config, env_processes)"
    loop "for score in _train()"
        T->>CLI: "tf.logging.info(score)"
    end
```

Sources: [`rex_gym/playground/trainer.py:128-138`]()

---

## `_train()` — TF Graph Construction and Session

[`rex_gym/playground/trainer.py:89-126`]()

`_train()` is a generator that yields evaluation scores. All TensorFlow operations are pinned to `/cpu:0`.

### Key steps

```mermaid
flowchart LR
    subgraph "tf.device('/cpu:0')"
        A["resolve optimizers\nutility.define_network()"]
        B["utility.define_batch_env()\nN × _create_environment(config)"]
        C["utility.define_simulation_graph()\nbatch_env + algorithm + config"]
        D["Trainer._define_loop()\ngraph + logdir + steps"]
    end
    E["utility.define_saver()\nexclude .*_temporary/.*"]
    F["tf.Session\nutility.initialize_variables()"]
    G["loop.run(sess, saver, total_steps)"]
    H["yield score"]
    I["batch_env.close()"]

    A --> B --> C --> D --> E --> F --> G --> H
    G --> I
```

### Agent count resolution

```
agents = self.agents if self.agents is not None else config.num_agents
num_agents = 1 if self.playground else agents
```

- Playground mode always runs a single agent with `render=True`.
- Otherwise the CLI `--agents-number` flag overrides the config default.

### Total step calculation

[`rex_gym/playground/trainer.py:116`]()

```
total_steps = int(config.steps / config.update_every * (config.update_every + config.eval_episodes))
```

This accounts for both training steps and evaluation steps that interleave during training.

### Session configuration

A `tf.ConfigProto` with `allow_soft_placement=True` and `gpu_options.allow_growth=True` is used. This means the session will fall back gracefully if a requested device is unavailable and will not pre-allocate all GPU memory.

Sources: [`rex_gym/playground/trainer.py:89-126`]()

---

## `_create_environment()` — Wrapper Stack

[`rex_gym/playground/trainer.py:31-53`]()

Each environment instance is created and then wrapped in a fixed stack:

```mermaid
flowchart TD
    raw["gym.make(config.env, **args)\nraw Gym environment"]
    ld["wrappers.LimitDuration(env, config.max_length)\ntruncate episodes"]
    rn["wrappers.RangeNormalize(env)\nnormalize obs and actions to [-1, 1]"]
    ca["wrappers.ClipAction(env)\nclip actions to action_space bounds"]
    cb["wrappers.ConvertTo32Bit(env)\ncast observations and rewards to float32"]

    raw --> ld --> rn --> ca --> cb
```

**Playground mode** sets `args['render'] = True` and `args['debug'] = True` before calling `gym.make()`, causing the PyBullet GUI to open.

**Normal training** sets `args['debug'] = False` to suppress GUI overhead.

`signal_type` is also injected into `args` when provided, so the environment uses the correct control mode.

Sources: [`rex_gym/playground/trainer.py:31-53`](), [`rex_gym/agents/tools/wrappers.py`]()

---

## `_define_loop()` — Train and Eval Phases

[`rex_gym/playground/trainer.py:55-87`]()

`_define_loop()` constructs a `Loop` object with two phases. The `Loop` class (from `agents/tools/loop.py`) manages the alternation between these phases.

| Phase | `report_every` | `log_every` | `checkpoint_every` | `is_training` |
|---|---|---|---|---|
| `train` | `None` | `train_steps // 2` | `None` | `True` |
| `eval` | `eval_steps` | `eval_steps // 2` | `10 * eval_steps` | `False` |

- **Checkpoints are only written during the eval phase**, every `10 * eval_steps` steps.
- **Reports** (score summaries) are only emitted during the eval phase.
- The `feed` dict passes `graph.is_training` as a boolean to switch between training and inference behavior inside the graph.

Step counts passed to `_define_loop`:

```
train_steps = config.update_every * config.max_length
eval_steps  = config.eval_episodes * config.max_length
```

Sources: [`rex_gym/playground/trainer.py:55-87`]()

---

## Playground Mode

When `playground=True` is set (via `--playground` on the CLI):

- `num_agents` is forced to `1`.
- `render=True` and `debug=True` are injected into the environment args.
- `env_processes` remains as determined by the OS check, but with a single agent the process isolation is less critical.

This mode is intended for visual inspection of learning progress, not for production training runs.

Sources: [`rex_gym/playground/trainer.py:40-44`](), [`rex_gym/playground/trainer.py:110-111`](), [`rex_gym/cli/entry_point.py:40-54`]()

---

## Platform Handling

[`rex_gym/playground/trainer.py:135-136`]()

```python
os_name = platform.system()
enable_processes = False if os_name == 'Windows' else True
```

`utility.define_batch_env()` uses `ExternalProcess` wrappers to run each environment in its own subprocess when `env_processes=True`. This is disabled on Windows due to incompatibilities between Python's `multiprocessing` module and PyBullet.

Sources: [`rex_gym/playground/trainer.py:135-136`]()

---

## Key Dependencies

```mermaid
graph LR
    T["Trainer\nplayground/trainer.py"]
    U["utility\nagents/scripts/utility.py"]
    C["configs\nagents/scripts/configs.py"]
    W["wrappers\nagents/tools/wrappers.py"]
    L["Loop\nagents/tools/loop.py"]
    FM["flag_mapper\nutil/flag_mapper.py"]
    AD["AttrDict\nagents/tools/attr_dict.py"]
    GYM["gym.make()\nOpenAI Gym"]

    T -->|"define_batch_env\ndefine_simulation_graph\ndefine_saver\ninitialize_variables\nsave_config"| U
    T -->|"getattr(configs, env_id)()"| C
    T -->|"LimitDuration\nRangeNormalize\nClipAction\nConvertTo32Bit"| W
    T -->|"Loop(logdir, ...)\nadd_phase()\nrun()"| L
    T -->|"DEFAULT_SIGNAL[env_id]"| FM
    T -->|"AttrDict(config)"| AD
    T -->|"gym.make(config.env)"| GYM
```

Sources: [`rex_gym/playground/trainer.py:1-16`]()

---

# Page: PPO Configuration

# PPO Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rex_gym/agents/scripts/configs.py](rex_gym/agents/scripts/configs.py)

</details>



This page documents `rex_gym/agents/scripts/configs.py`, which defines the PPO hyperparameter configurations used by the training system. Each configuration is a plain Python function that returns a `dict` of parameters via `locals()`. The `Trainer` selects a config by name and passes it to the PPO algorithm at startup.

This page focuses on hyperparameter values and task-specific tuning. For how the `Trainer` loads and applies a config, see [Trainer](#5.1). For documentation on the PPO algorithm itself, see [Training System](#5).

---

## How Configs Work

Every config function follows the same pattern:

1. Call `default()` via `locals().update(default())` to inherit base settings.
2. Override specific fields (always `env`, `max_length`, and `steps`).
3. Return `locals()` as the config dict.

The returned dict is consumed directly by `Trainer.start_training()`, which reads fields like `num_agents`, `network`, `steps`, etc. to construct the TensorFlow graph and training loop.

Sources: [rex_gym/agents/scripts/configs.py:21-49]()

---

## The `default()` Base Configuration

All task configs inherit from `default()`. The base values are grouped into four categories.

### General

| Parameter | Value | Description |
|---|---|---|
| `algorithm` | `PPOAlgorithm` | Algorithm class from `agents/ppo/algorithm.py` |
| `num_agents` | `25` | Number of parallel environment workers |
| `eval_episodes` | `25` | Episodes per evaluation phase |
| `use_gpu` | `False` | Training runs on CPU |

### Network

| Parameter | Value | Description |
|---|---|---|
| `network` | `ForwardGaussianPolicy` | Policy network class from `agents/scripts/networks.py` |
| `weight_summaries` | `{all, policy, value}` | Regex patterns for TensorBoard weight logging |
| `policy_layers` | `(200, 100)` | Hidden layer sizes for the policy head |
| `value_layers` | `(200, 100)` | Hidden layer sizes for the value head |
| `init_mean_factor` | `0.05` | Scale factor for mean output initialization |
| `init_logstd` | `-1` | Initial log standard deviation for action distribution |

### Optimization

| Parameter | Value | Description |
|---|---|---|
| `update_every` | `25` | Collect this many episodes before each update |
| `policy_optimizer` | `'AdamOptimizer'` | Optimizer for the policy network |
| `value_optimizer` | `'AdamOptimizer'` | Optimizer for the value network |
| `update_epochs_policy` | `50` | Gradient epochs per policy update |
| `update_epochs_value` | `50` | Gradient epochs per value update |
| `policy_lr` | `1e-4` | Policy learning rate |
| `value_lr` | `3e-4` | Value learning rate |

### Losses

| Parameter | Value | Description |
|---|---|---|
| `discount` | `0.985` | Reward discount factor (γ) |
| `kl_target` | `1e-2` | Target KL divergence per update |
| `kl_cutoff_factor` | `2` | Multiplier on `kl_target` before hard penalty |
| `kl_cutoff_coef` | `1000` | Coefficient of the hard KL cutoff penalty |
| `kl_init_penalty` | `1` | Initial adaptive KL penalty coefficient |

Sources: [rex_gym/agents/scripts/configs.py:21-49]()

---

## Task-Specific Configurations

Each task function adds three fields to the base config: `env` (the Gym environment ID), `max_length` (maximum episode steps passed to the `LimitDuration` wrapper), and `steps` (total training environment steps).

### Config Function Map

**Config function to environment and training budget:**

```mermaid
graph TD
    default["default()\nagents/scripts/configs.py:21"]

    gallop_ik["gallop_ik()\nenv: RexGalloping-v0\nmax_length: 2000\nsteps: 1M"]
    gallop_ol["gallop_ol()\nenv: RexGalloping-v0\nmax_length: 2000\nsteps: 2M"]
    walk_ik["walk_ik()\nenv: RexWalk-v0\nmax_length: 2000\nsteps: 1M"]
    walk_ol["walk_ol()\nenv: RexWalk-v0\nmax_length: 2000\nsteps: 2M"]
    turn_ik["turn_ik()\nenv: RexTurn-v0\nmax_length: 1000\nsteps: 1M"]
    turn_ol["turn_ol()\nenv: RexTurn-v0\nmax_length: 1000\nsteps: 1M"]
    standup_ol["standup_ol()\nenv: RexStandup-v0\nmax_length: 500\nsteps: 1M"]
    poses_ik["poses_ik()\nenv: RexPoses-v0\nmax_length: 1000\nsteps: 1M"]
    go["go()\nenv: RexGo-v0\nmax_length: 1000\nsteps: 5M"]

    default -->|"locals().update(default())"| gallop_ik
    default --> gallop_ol
    default --> walk_ik
    default --> walk_ol
    default --> turn_ik
    default --> turn_ol
    default --> standup_ol
    default --> poses_ik
    default --> go
```

Sources: [rex_gym/agents/scripts/configs.py:52-139]()

---

### Full Config Table

| Function | Gym Env ID | `max_length` | `steps` | Control Mode |
|---|---|---|---|---|
| `gallop_ik()` | `RexGalloping-v0` | 2000 | 1 000 000 | IK |
| `gallop_ol()` | `RexGalloping-v0` | 2000 | 2 000 000 | Open Loop |
| `walk_ik()` | `RexWalk-v0` | 2000 | 1 000 000 | IK |
| `walk_ol()` | `RexWalk-v0` | 2000 | 2 000 000 | Open Loop |
| `turn_ik()` | `RexTurn-v0` | 1000 | 1 000 000 | IK |
| `turn_ol()` | `RexTurn-v0` | 1000 | 1 000 000 | Open Loop |
| `standup_ol()` | `RexStandup-v0` | 500 | 1 000 000 | Open Loop |
| `poses_ik()` | `RexPoses-v0` | 1000 | 1 000 000 | IK |
| `go()` | `RexGo-v0` | 1000 | 5 000 000 | Open Loop |

Sources: [rex_gym/agents/scripts/configs.py:52-139]()

---

## Step Budget and Task Complexity

The `steps` value represents the total number of environment interactions collected before training ends. The relationship between task difficulty and step budget follows a clear pattern.

```mermaid
graph LR
    subgraph "1M steps"
        gallop_ik2["gallop_ik\nRexGalloping-v0\nIK baseline"]
        walk_ik2["walk_ik\nRexWalk-v0\nIK baseline"]
        turn_ik2["turn_ik\nRexTurn-v0\nIK baseline"]
        turn_ol2["turn_ol\nRexTurn-v0\nOL baseline"]
        standup_ol2["standup_ol\nRexStandup-v0\nnarrow task"]
        poses_ik2["poses_ik\nRexPoses-v0\nstatic target"]
    end

    subgraph "2M steps"
        gallop_ol2["gallop_ol\nRexGalloping-v0\nOL: wider action space"]
        walk_ol2["walk_ol\nRexWalk-v0\nOL: wider action space"]
    end

    subgraph "5M steps"
        go2["go\nRexGo-v0\nnavigation task"]
    end
```

**Observations:**
- Open-loop (`_ol`) variants of gallop and walk require **2×** the steps of their IK counterparts. Because open-loop control presents a wider, less-constrained action space to the policy, more samples are needed.
- `go()` requires **5M steps**, reflecting the added complexity of goal-directed navigation with a changing target.
- `standup_ol()` uses a shorter `max_length` of 500 steps, consistent with the stand-up task's short episode structure (see [Standup Environment](#3.7)).

Sources: [rex_gym/agents/scripts/configs.py:52-139]()

---

## Config Selection in the CLI

The CLI maps environment identifiers to config function names via a lookup table in `rex_gym/util/flag_mapper.py`. When the user runs:

```
rex-gym train --env gallop_ik
```

The trainer resolves `"gallop_ik"` to the `gallop_ik` function in `configs.py` and calls it to obtain the full parameter dict. For the complete list of CLI flags and the flag-mapper tables, see [CLI Reference](#2).

---

## Config Data Flow

The following diagram traces how a config dict flows from `configs.py` into the running training session.

```mermaid
flowchart LR
    cli["CLI: rex-gym train --env gallop_ik"]
    flag_mapper["flag_mapper.py\nenv_id -> config_name"]
    config_fn["configs.gallop_ik()\nreturns dict via locals()"]
    default_fn["configs.default()\nbase hyperparameters"]
    trainer["Trainer.start_training()\nplayground/trainer.py"]
    ppo_algo["PPOAlgorithm\nagents/ppo/algorithm.py"]
    batch_env["define_batch_env()\nnum_agents=25 workers"]
    loop["_define_loop()\nsteps=1e6\nmax_length=2000"]
    network["ForwardGaussianPolicy\nagents/scripts/networks.py\npolicy_layers=(200,100)\nvalue_layers=(200,100)"]

    cli --> flag_mapper
    flag_mapper --> config_fn
    default_fn -->|"locals().update(default())"| config_fn
    config_fn -->|"config dict"| trainer
    trainer --> ppo_algo
    trainer --> batch_env
    trainer --> loop
    trainer --> network
```

Sources: [rex_gym/agents/scripts/configs.py:21-139]()

---

# Page: Pre-trained Policies

# Pre-trained Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rex_gym/cli/entry_point.py](rex_gym/cli/entry_point.py)
- [rex_gym/playground/policy_player.py](rex_gym/playground/policy_player.py)
- [rex_gym/playground/trainer.py](rex_gym/playground/trainer.py)
- [rex_gym/policies/gallop/ol/model.ckpt-4000000.data-00000-of-00001](rex_gym/policies/gallop/ol/model.ckpt-4000000.data-00000-of-00001)
- [rex_gym/policies/gallop/ol/model.ckpt-4000000.index](rex_gym/policies/gallop/ol/model.ckpt-4000000.index)
- [rex_gym/policies/gallop/ol/model.ckpt-4000000.meta](rex_gym/policies/gallop/ol/model.ckpt-4000000.meta)
- [rex_gym/policies/walk/ol/model.ckpt-4000000.data-00000-of-00001](rex_gym/policies/walk/ol/model.ckpt-4000000.data-00000-of-00001)
- [rex_gym/policies/walk/ol/model.ckpt-4000000.index](rex_gym/policies/walk/ol/model.ckpt-4000000.index)
- [rex_gym/policies/walk/ol/model.ckpt-4000000.meta](rex_gym/policies/walk/ol/model.ckpt-4000000.meta)

</details>



This page covers the TensorFlow checkpoint format used to store trained policies, the variable structure of the saved networks, where checkpoints are stored in the repository, and how `PolicyPlayer` loads and executes them at inference time.

For information on how these checkpoints are produced during training, see [Trainer](#5.1). For the PPO configurations that define the network shapes, see [PPO Configuration](#5.2).

---

## Included Policies

The repository ships two pre-trained checkpoints, both using the open-loop (`ol`) signal type. They are packaged with the Python distribution and installed into `site-packages`.

| Environment ID | Policy path (relative to `site-packages`) | Checkpoint step |
|---|---|---|
| `walk_ol` | `rex_gym/policies/walk/ol/` | 4,000,000 |
| `gallop_ol` | `rex_gym/policies/gallop/ol/` | 4,000,000 |

`PolicyPlayer` resolves the absolute path at runtime using `site.getsitepackages()[-1]`, then appends the relative path from `flag_mapper.ENV_ID_TO_POLICY`.

[rex_gym/playground/policy_player.py:15-34]()

---

## Checkpoint File Format

Each saved policy is a standard TensorFlow 1.x checkpoint composed of three files.

**Checkpoint: Policy and Loading Flow**

```mermaid
graph LR
  subgraph "Checkpoint Files (rex_gym/policies/walk/ol/)"
    meta["model.ckpt-4000000.meta\n(TF graph definition,\nall ops and variable shapes)"]
    index["model.ckpt-4000000.index\n(variable name → byte offset\nmapping into .data file)"]
    data["model.ckpt-4000000.data-00000-of-00001\n(raw tensor values,\nweights and optimizer state)"]
  end

  subgraph "policy_player.py"
    load_config["utility.load_config(policy_dir)\nreturns AttrDict with\npolicy_layers, value_layers,\nenv, network"]
    SimplePPO["simple_ppo_agent.SimplePPOPolicy\n(sess, env, network,\npolicy_layers, value_layers,\ncheckpoint=...)"]
    get_action["agent.get_action(observation)\nruns TF forward pass"]
  end

  meta -->|"graph structure"| SimplePPO
  index -->|"variable locations"| data
  data -->|"restored weights"| SimplePPO
  load_config --> SimplePPO
  SimplePPO --> get_action
```

Sources: [rex_gym/playground/policy_player.py:29-41](), [rex_gym/policies/walk/ol/model.ckpt-4000000.meta:1-20](), [rex_gym/policies/walk/ol/model.ckpt-4000000.index:1-2]()

---

## Network Variable Structure

The `.meta` and `.index` files expose the full set of named TensorFlow variables that constitute each policy. The network contains five logical groups of variables.

**Variable Groups in Checkpoint**

```mermaid
graph TD
  subgraph "Observation & Reward Normalization"
    nobs["normalize_observ/Variable\nnormalize_observ/Variable_1\nnormalize_observ/Variable_2\n(running count, mean, variance)"]
    nrew["normalize_reward/Variable\nnormalize_reward/Variable_1\nnormalize_reward/Variable_2\n(running count, mean, variance)"]
  end

  subgraph "RNN Memory State"
    mem["memory/Variable\nmemory/Variable_1 ... Variable_5\n(LSTM cell and hidden states,\npersisted across steps)"]
  end

  subgraph "Policy Network (RNN Core)"
    fc1["network/rnn/policy/fully_connected/biases\nnetwork/rnn/policy/fully_connected/weights"]
    fc2["network/rnn/policy/fully_connected_2/biases\nnetwork/rnn/policy/fully_connected_2/weights"]
    logstd["logstd\n(action log std deviation)"]
  end

  subgraph "Value Network"
    vfc1["network/rnn/value/fully_connected_1/weights"]
    vfc2["value/fully_connected/biases\nvalue/fully_connected/weights"]
  end

  subgraph "Training Bookkeeping"
    gs["global_step"]
    adam["policy_optimizer / value_optimizer\n(Adam beta powers, momentum variables)"]
    sim["simulate/Variable_0 ... Variable_3"]
  end

  nobs --> fc1
  mem --> fc1
  fc1 --> fc2
  fc2 --> logstd
  fc2 --> vfc1
  vfc1 --> vfc2
```

Sources: [rex_gym/policies/walk/ol/model.ckpt-4000000.index:1-2](), [rex_gym/policies/gallop/ol/model.ckpt-4000000.index:1-3](), [rex_gym/policies/walk/ol/model.ckpt-4000000.meta:872-1745]()

### Variable Details

| Variable Group | Variable Names | Role |
|---|---|---|
| Observation normalization | `normalize_observ/Variable`, `_1`, `_2` | Running count, mean, and variance for input normalization |
| Reward normalization | `normalize_reward/Variable`, `_1`, `_2` | Running count, mean, and variance for reward normalization |
| RNN memory | `memory/Variable` through `memory/Variable_5` | Persistent LSTM state between time steps |
| Policy layers | `network/rnn/policy/fully_connected/{biases,weights}` | First hidden layer of the policy head |
| Policy layers | `network/rnn/policy/fully_connected_2/{biases,weights}` | Second hidden layer of the policy head |
| Policy output | `logstd` | Log standard deviation of the Gaussian action distribution |
| Value layers | `network/rnn/value/fully_connected_1/weights` | Value head within the RNN |
| Value output | `value/fully_connected/{biases,weights}` | Final value estimate layer |
| Adam optimizer | `policy_optimizer`, `value_optimizer` (with `_1` variants) | Momentum and variance accumulators; present in checkpoint but unused at inference |
| Global step | `global_step` | Training step count; `4000000` for shipped checkpoints |

The optimizer variables (`policy_optimizer`, `value_optimizer`, `beta1_power`, `beta2_power`) are saved alongside learned weights. `SimplePPOPolicy` restores the full checkpoint but only uses the policy and normalization variables at inference time.

---

## Policy Loading Pipeline

`PolicyPlayer.play()` follows this sequence:

**PolicyPlayer Execution Flow**

```mermaid
sequenceDiagram
  participant CLI as "entry_point.py\n(policy command)"
  participant PP as "PolicyPlayer.play()"
  participant FM as "flag_mapper\nENV_ID_TO_POLICY"
  participant U as "agents/scripts/utility\nload_config()"
  participant GYM as "gym.make(config.env)"
  participant SPPO as "simple_ppo_agent\nSimplePPOPolicy"
  participant TF as "tf.Session"

  CLI->>PP: "PolicyPlayer(env_id, args, signal_type).play()"
  PP->>FM: "look up policy_path, checkpoint_name"
  FM-->>PP: "[rel_path, ckpt_stem]"
  PP->>U: "load_config(policy_dir)"
  U-->>PP: "AttrDict{policy_layers, value_layers, env, network}"
  PP->>GYM: "config.env(render=True, **args)"
  GYM-->>PP: "env (single environment)"
  PP->>TF: "tf.Session()"
  PP->>SPPO: "SimplePPOPolicy(sess, env, network,\npolicy_layers, value_layers, checkpoint)"
  Note over SPPO,TF: "RestoreV2 ops load weights\nfrom .data file via .index"
  loop "Until done"
    PP->>SPPO: "agent.get_action([observation])"
    SPPO-->>PP: "action"
    PP->>GYM: "env.step(action[0])"
    GYM-->>PP: "observation, reward, done, _"
  end
```

Sources: [rex_gym/playground/policy_player.py:21-51](), [rex_gym/cli/entry_point.py:25-31]()

### Path Resolution

The `policy_id` string is assembled by joining the environment name and signal type with an underscore — for example, `"walk_ol"`. `PolicyPlayer` uses this key to look up two values from `flag_mapper.ENV_ID_TO_POLICY`:

- Index `[0]`: relative path to the policy directory (e.g., `rex_gym/policies/walk/ol`)
- Index `[1]`: checkpoint filename stem (e.g., `model.ckpt-4000000`)

The absolute directory is:

```
policy_dir = os.path.join(site.getsitepackages()[-1], policy_path)
```

The checkpoint path passed to `SimplePPOPolicy` is then `os.path.join(policy_dir, checkpoint_stem)`.

[rex_gym/playground/policy_player.py:25-34]()

### Config Loading

`utility.load_config(policy_dir)` reads a serialized `AttrDict` that was written to the policy directory when training originally ran (via `utility.save_config` in `Trainer.start_training`). This config provides the network topology parameters — `policy_layers`, `value_layers`, `network` factory — needed to reconstruct the same graph shape before restoring weights.

[rex_gym/playground/policy_player.py:29-40](), [rex_gym/playground/trainer.py:131-134]()

---

## Inference Loop

After restoration, inference runs in a plain Python loop with a 2 ms sleep between steps:

```
observation = env.reset()
while True:
    action = agent.get_action([observation])
    observation, reward, done, _ = env.step(action[0])
    time.sleep(0.002)
    if done:
        break
```

`agent.get_action` executes a single TF forward pass through the restored graph. The normalization variables (`normalize_observ`, `normalize_reward`) that were computed during training remain frozen at their trained values and are applied to each incoming observation before the RNN core processes it.

The `memory/Variable` tensors (LSTM state) are not automatically reset between calls; `SimplePPOPolicy` manages their state across the loop's duration.

[rex_gym/playground/policy_player.py:43-51]()

---

## Checkpoint Storage in the Repository

```
rex_gym/policies/
├── gallop/
│   └── ol/
│       ├── model.ckpt-4000000.data-00000-of-00001
│       ├── model.ckpt-4000000.index
│       └── model.ckpt-4000000.meta
└── walk/
    └── ol/
        ├── model.ckpt-4000000.data-00000-of-00001
        ├── model.ckpt-4000000.index
        └── model.ckpt-4000000.meta
```

Both checkpoints were produced by TensorFlow 1.15. The `_output_shapes` annotations in the `.meta` graph indicate the checkpoints are self-contained and do not require the training environment to run — only `simple_ppo_agent.SimplePPOPolicy` and the target gym environment are required.

Sources: [rex_gym/policies/walk/ol/model.ckpt-4000000.meta:870-875](), [rex_gym/policies/gallop/ol/model.ckpt-4000000.meta:870-875]()

---

# Page: Development and Packaging

# Development and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page covers the build system, package metadata, source distribution configuration, and PyPI publishing workflow for `rex-gym`. It explains how the project is structured as an installable Python package and how releases are built and deployed.

For information on the CLI command entry point that this package exposes, see [CLI Reference](#2). For the pinned runtime dependency requirements as they affect the training system, see [Training System](#5).

---

## Package Metadata

Package metadata is defined in [setup.py](), which uses `distutils.core.setup` alongside `setuptools.find_packages`.

| Field | Value |
|---|---|
| Package name | `rex_gym` |
| Current version | `0.2.7` |
| License | Apache 2.0 |
| Python version | 3.7 |
| Development status | Beta (classifier `4 - Beta`) |
| Author | Nicola Russo |
| Package discovery | `find_packages()` (auto-discovers all sub-packages) |

The `long_description` field is read directly from `README.md` at build time [setup.py:11-12](). The `install_requires` field is populated by reading `requirements.txt` at build time [setup.py:14-15](), so the two files are kept in sync by construction — there is no separate list maintained inside `setup.py`.

**Entry point registration.** The `rex-gym` shell command is wired to the `cli` object in `rex_gym/cli/entry_point.py` via the `console_scripts` entry point [setup.py:30-33]():

```
rex-gym = rex_gym.cli.entry_point:cli
```

When the package is installed, `pip` generates a platform-appropriate wrapper script so that `rex-gym` can be invoked directly from a terminal.

Sources: [setup.py:1-44]()

---

## Dependencies

All runtime dependencies are pinned with exact versions in [requirements.txt](). This same file is consumed by `setup.py` as `install_requires`, so `pip install rex_gym` installs exactly these versions.

| Package | Pinned Version | Role |
|---|---|---|
| `numpy` | 1.17.3 | Numerical arrays throughout environments and model |
| `pybullet` | 2.8.3 | Physics simulation engine |
| `gym` | 0.17.1 | OpenAI Gym base classes and registry |
| `tensorflow` | 1.15.5 | PPO training graph and policy inference |
| `tensorflow-probability` | 0.8 | Probability distributions used in PPO |
| `ruamel.yaml` | (unpinned) | Config serialization in the trainer |
| `click` | (unpinned) | CLI command and option parsing |

**Important:** `tensorflow==1.15.5` and `tensorflow-probability==0.8` must be compatible with each other. `numpy==1.17.3` is also constrained because later NumPy versions dropped APIs that TF 1.15 depends on. The pins in `requirements.txt` represent a known-working combination.

Sources: [requirements.txt:1-7](), [setup.py:14-15](), [setup.py:29]()

---

## Build Workflow

The `Makefile` defines three targets that form a linear release pipeline.

**Release pipeline diagram**

```mermaid
flowchart LR
    clean["clean\nrm -rf dist/\nrm -rf *.egg-info\nrm __pycache__"]
    sdist["sdist\ndepends on: clean\npython setup.py sdist\noutput: dist/*.tar.gz"]
    deploy["deploy\ndepends on: sdist\ntwine upload dist/*\ndestination: PyPI"]

    clean --> sdist --> deploy
```

Sources: [Makefile:1-10]()

### `make clean`

[Makefile:1-4]()

Removes three categories of build artifacts:
- `dist/` — source distribution archives
- `*.egg-info` — package metadata directories created by setuptools
- `__pycache__/`, `*.pyc`, `*.pyo` — Python bytecode caches

### `make sdist`

[Makefile:6-7]()

Runs `clean` first, then executes `python setup.py sdist`. This produces a `.tar.gz` source archive under `dist/`. The contents of the archive are governed by `MANIFEST.in` (see below).

### `make deploy`

[Makefile:9-10]()

Runs `sdist` first, then calls `twine upload dist/*` to publish all archives in `dist/` to PyPI. This requires `twine` to be installed and PyPI credentials to be configured (either via environment variables or `~/.pypirc`).

---

## Source Distribution Contents

`MANIFEST.in` controls which files are included in and excluded from the source distribution tarball.

[MANIFEST.in:1-5]()

| Directive | Effect |
|---|---|
| `include *.txt` | Includes `requirements.txt` and any other top-level `.txt` files |
| `recursive-include * *` | Includes all files in all subdirectories recursively |
| `prune .git` | Excludes the entire `.git` directory |
| `prune .idea` | Excludes JetBrains IDE project files |
| `prune images` | Excludes the `images/` directory (documentation screenshots) |

The `recursive-include * *` rule is broad by design. It ensures that non-Python assets — particularly the URDF files, STL meshes, CSV terrain files, PNG heightmaps, and TensorFlow policy checkpoints under `rex_gym/util/pybullet_data/` and `rex_gym/policies/` — are included in the source distribution. The `include_package_data=True` flag in `setup.py` [setup.py:34]() ensures these same assets are installed alongside the Python source files.

**File inclusion decision tree**

```mermaid
flowchart TD
    file["File in repo"]
    isgit["In .git/?"]
    isidea["In .idea/?"]
    isimages["In images/?"]
    istxt["Top-level *.txt?"]
    default["Covered by\nrecursive-include * *"]
    included["Included in sdist"]
    excluded["Excluded from sdist"]

    file --> isgit
    isgit -->|"yes"| excluded
    isgit -->|"no"| isidea
    isidea -->|"yes"| excluded
    isidea -->|"no"| isimages
    isimages -->|"yes"| excluded
    isimages -->|"no"| istxt
    istxt -->|"yes"| included
    istxt -->|"no"| default
    default --> included
```

Sources: [MANIFEST.in:1-5](), [setup.py:34]()

---

## Version Control Hygiene

`.gitignore` excludes the following from the repository:

| Pattern | Rationale |
|---|---|
| `/venv/` | Local virtual environment directory |
| `/.idea/` | JetBrains IDE project metadata |
| `*.egg-info` | setuptools build artifacts |
| `*.DS_Store` | macOS filesystem metadata |
| `/dist` | Built source distributions |
| `/__pycache__/` | Python bytecode cache |

The `/dist` entry means that after running `make sdist` or `make deploy`, the generated `dist/` directory will not be staged for commit. The `*.egg-info` pattern similarly keeps build-time metadata out of the repository.

Sources: [.gitignore:1-6]()

---

## Relationship Between Key Files

The diagram below maps the build-time relationships between configuration files and the roles they play during installation and release.

```mermaid
graph TD
    requirements["requirements.txt\n(pinned deps)"]
    setuppy["setup.py\nname, version, entry_points,\ninstall_requires, find_packages"]
    manifest["MANIFEST.in\ninclude/prune rules"]
    makefile["Makefile\nclean / sdist / deploy"]
    readme["README.md\nlong_description source"]

    setuppy -->|"open() at build time"| requirements
    setuppy -->|"open() at build time"| readme
    makefile -->|"python setup.py sdist"| setuppy
    makefile -->|"controls archive contents"| manifest
    makefile -->|"twine upload dist/*"| pypi["PyPI"]

    setuppy -->|"console_scripts entry_point"| entrypoint["rex_gym/cli/entry_point.py\ncli object"]
    setuppy -->|"find_packages()"| packages["All rex_gym.* sub-packages"]
```

Sources: [setup.py:1-44](), [requirements.txt:1-7](), [MANIFEST.in:1-5](), [Makefile:1-10]()