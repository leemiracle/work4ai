<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Creating Custom Tasks · fetched 2026-12-07 -->

# Creating Custom Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [docs/source/_static/tutorials/cartpole_swingup.mp4](docs/source/_static/tutorials/cartpole_swingup.mp4)
- [docs/source/_static/tutorials/cartpole_training_curve.png](docs/source/_static/tutorials/cartpole_training_curve.png)
- [docs/source/installation.rst](docs/source/installation.rst)
- [docs/source/tutorials.rst](docs/source/tutorials.rst)
- [docs/source/tutorials/cartpole.rst](docs/source/tutorials/cartpole.rst)
- [notebooks/create_new_task.ipynb](notebooks/create_new_task.ipynb)
- [notebooks/demo.ipynb](notebooks/demo.ipynb)
- [src/mjlab/tasks/cartpole/__init__.py](src/mjlab/tasks/cartpole/__init__.py)
- [src/mjlab/tasks/cartpole/cartpole.xml](src/mjlab/tasks/cartpole/cartpole.xml)
- [src/mjlab/tasks/cartpole/cartpole_env_cfg.py](src/mjlab/tasks/cartpole/cartpole_env_cfg.py)
- [src/mjlab/tasks/velocity/config/g1/env_cfgs.py](src/mjlab/tasks/velocity/config/g1/env_cfgs.py)
- [src/mjlab/tasks/velocity/config/go1/env_cfgs.py](src/mjlab/tasks/velocity/config/go1/env_cfgs.py)
- [src/mjlab/tasks/velocity/mdp/observations.py](src/mjlab/tasks/velocity/mdp/observations.py)
- [src/mjlab/tasks/velocity/mdp/rewards.py](src/mjlab/tasks/velocity/mdp/rewards.py)
- [src/mjlab/tasks/velocity/velocity_env_cfg.py](src/mjlab/tasks/velocity/velocity_env_cfg.py)
- [tests/test_notebooks.py](tests/test_notebooks.py)

</details>



This page provides a step-by-step tutorial on defining new reinforcement learning tasks in `mjlab`. It covers the creation of robot XML models, environment configurations, reward design, and task registration, using a CartPole example for clarity.

## Overview

A task in `mjlab` is defined by a `ManagerBasedRlEnvCfg` object [src/mjlab/envs/manager_based_rl_env_cfg.py:10-40](). This configuration object aggregates all MDP (Markov Decision Process) components—observations, actions, rewards, terminations, and events—along with the scene and simulation settings [notebooks/create_new_task.ipynb:19-28]().

The following diagram bridges the natural language requirements of a task to the specific code entities used in `mjlab`.

Title: Task Specification to Code Entity Mapping
```mermaid
graph TB
    subgraph "Natural Language Task Specification"
        Goal["Goal: Balance a pole on a cart"]
        Limits["Constraints: Stay within rail bounds"]
        Rewards_NL["Rewards: Upright position, minimal movement"]
    end

    subgraph "Code Entity Space (ManagerBasedRlEnvCfg)"
        direction TB
        SceneCfg["mjlab.scene.SceneCfg<br/>(robot XML, num_envs)"]
        Obs["mjlab.managers.ObservationManagerCfg<br/>(joint_pos, joint_vel)"]
        Act["mjlab.managers.ActionManagerCfg<br/>(JointPositionActionCfg)"]
        Rew["mjlab.managers.RewardManagerCfg<br/>(track_upright, action_penalty)"]
        Term["mjlab.managers.TerminationManagerCfg<br/>(out_of_bounds, fell_over)"]
    end

    Goal --> Rew
    Limits --> Term
    Rewards_NL --> Rew
    SceneCfg --> [mjlab.scene.Scene]
    Obs --> [mjlab.managers.ObservationManager]
```
**Sources:** [src/mjlab/envs/manager_based_rl_env_cfg.py:10-40](), [notebooks/create_new_task.ipynb:19-28]()

## Step 1: Define the Robot (XML)

Every task begins with a MuJoCo XML file defining the physical system. For a CartPole, this includes a sliding cart and a hinged pole [docs/source/tutorials/cartpole.rst:29-52]().

```xml
<mujoco model="cartpole">
  <worldbody>
    <body name="cart" pos="0 0 1">
      <joint name="slider" type="slide" axis="1 0 0" limited="true" range="-1.8 1.8" damping="5e-4"/>
      <geom name="cart" type="box" size="0.2 0.15 0.1" mass="1"/>
      <body name="pole_1" childclass="pole">
        <joint name="hinge_1"/>
        <geom name="pole_1"/>
      </body>
    </body>
  </worldbody>
  <actuator>
    <motor name="slide" joint="slider" gear="10" ctrllimited="true" ctrlrange="-1 1"/>
  </actuator>
</mujoco>
```

In `mjlab`, you wrap this XML into an `EntityCfg` using a `spec_fn` (returning an `mujoco.MjSpec`) to allow for GPU-accelerated compilation [docs/source/tutorials/cartpole.rst:78-82]().

**Sources:** [src/mjlab/tasks/cartpole/cartpole.xml:1-37](), [docs/source/tutorials/cartpole.rst:29-52](), [notebooks/create_new_task.ipynb:187-187]()

## Step 2: Environment Configuration

The environment configuration defines how the agent interacts with the robot. This is typically implemented as a factory function that returns a `ManagerBasedRlEnvCfg` [src/mjlab/tasks/velocity/velocity_env_cfg.py:39-41]().

### Observations and Actions

Observations are grouped into terms within an `ObservationGroupCfg` [src/mjlab/managers/observation_manager.py:19-19](). For CartPole, the agent needs the cart position and pole angle. Actions are typically defined via `JointPositionActionCfg` or `XmlActuatorCfg` [docs/source/tutorials/cartpole.rst:84-87]().

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| **Observations** | `ObservationTermCfg` | Reads `joint_pos` and `joint_vel` from `EntityData`. |
| **Actions** | `ActionTermCfg` | Maps policy output to actuator `ctrl` values. |
| **Scene** | `SceneCfg` | Instantiates the `Entity` and sets `num_envs`. |

**Sources:** [src/mjlab/tasks/velocity/velocity_env_cfg.py:76-148](), [docs/source/tutorials/cartpole.rst:131-160](), [src/mjlab/tasks/velocity/velocity_env_cfg.py:164-171]()

### Reward Design

Rewards are defined as functions that take the `ManagerBasedRlEnv` and return a `torch.Tensor` of shape `(num_envs,)` [src/mjlab/tasks/velocity/mdp/rewards.py:27-44]().

Title: Reward Calculation Data Flow
```mermaid
graph LR
    subgraph "Data Flow"
        Env["mjlab.envs.ManagerBasedRlEnv"] --> EntityData["mjlab.entity.EntityData<br/>(joint_pos, root_vel)"]
        EntityData --> RewardFunc["Reward Function<br/>(e.g., track_linear_velocity)"]
        RewardFunc --> Tensor["torch.Tensor<br/>(Batch Size: num_envs)"]
    end

    subgraph "Code Entities"
        EntityDataNode["mjlab.entity.EntityData"]
        RewardNode["mjlab.managers.RewardTermCfg"]
    end

    RewardFunc -.-> RewardNode
    EntityData -.-> EntityDataNode
```

Common reward functions in `mjlab` include `track_linear_velocity` or `upright` penalties [src/mjlab/tasks/velocity/mdp/rewards.py:27-110]().

**Sources:** [src/mjlab/tasks/velocity/mdp/rewards.py:27-110](), [docs/source/tutorials/cartpole.rst:180-184]()

## Step 3: Task Registration

To make a task accessible via the `train` and `play` scripts, it must be registered in the `mjlab` task registry using `register_mjlab_task` [src/mjlab/tasks/registry.py:22-41]().

```python
from mjlab.tasks.registry import register_mjlab_task

register_mjlab_task(
    task_id="Mjlab-CartPole-v0",
    env_cfg=cartpole_train_cfg,
    play_env_cfg=cartpole_play_cfg,
    rl_cfg=cartpole_ppo_cfg,
)
```

The registry stores these configurations and provides utility functions like `load_env_cfg` to retrieve deep copies for training [src/mjlab/tasks/registry.py:48-55]().

**Sources:** [src/mjlab/tasks/registry.py:22-41](), [src/mjlab/tasks/registry.py:48-55]()

## Step 4: Train vs. Play Configurations

It is standard practice to define two versions of the environment configuration:

1.  **Training Config (`env_cfg`)**:
    - High number of environments for parallelized GPU training [README.md:46-47]().
    - Observation noise and domain randomization (e.g., `geom_friction`) enabled [src/mjlab/tasks/velocity/velocity_env_cfg.py:238-247]().
    - Full event pipeline for resets and perturbations [src/mjlab/tasks/velocity/velocity_env_cfg.py:200-237]().

2.  **Play Config (`play_env_cfg`)**:
    - Effectively infinite episode length for continuous visualization [src/mjlab/tasks/velocity/config/g1/env_cfgs.py:164-166]().
    - Noise and randomizations disabled for clean evaluation [src/mjlab/tasks/velocity/config/g1/env_cfgs.py:168-168]().
    - Sampling modes often adjusted for deterministic playback [src/mjlab/tasks/velocity/config/g1/env_cfgs.py:172-176]().

**Sources:** [src/mjlab/tasks/velocity/config/g1/env_cfgs.py:164-185](), [src/mjlab/tasks/velocity/velocity_env_cfg.py:200-247](), [README.md:46-47]()

## Summary of Key Functions

| Function | File | Description |
|----------|------|-------------|
| `register_mjlab_task` | [src/mjlab/tasks/registry.py:22-41]() | Adds a task to the global registry. |
| `load_env_cfg` | [src/mjlab/tasks/registry.py:48-55]() | Retrieves a task's environment config. |
| `make_velocity_env_cfg` | [src/mjlab/tasks/velocity/velocity_env_cfg.py:39-300]() | Factory for base velocity tracking tasks. |
| `unitree_g1_flat_env_cfg` | [src/mjlab/tasks/velocity/config/g1/env_cfgs.py:188-210]() | Specific implementation for G1 robot on flat ground. |

**Sources:** [src/mjlab/tasks/registry.py:1-72](), [src/mjlab/tasks/velocity/velocity_env_cfg.py:39-300](), [src/mjlab/tasks/velocity/config/g1/env_cfgs.py:188-210]()

---

