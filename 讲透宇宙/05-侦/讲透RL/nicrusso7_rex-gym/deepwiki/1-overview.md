<!-- source: DeepWiki mcp.deepwiki.com · repo nicrusso7/rex-gym · page 1 Overview · fetched 2026-12-07 -->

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

