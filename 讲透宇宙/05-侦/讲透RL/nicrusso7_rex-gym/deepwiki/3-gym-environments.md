<!-- source: DeepWiki mcp.deepwiki.com · repo nicrusso7/rex-gym · page 3 Gym Environments · fetched 2026-12-07 -->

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

