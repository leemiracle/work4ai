<!-- source: DeepWiki mcp.deepwiki.com · repo qgallouedec/panda-gym · page 6 Training with Reinforcement Learning · fetched 2026-11-13 -->

# Training with Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/custom/custom_task.rst](docs/custom/custom_task.rst)
- [docs/usage/train_with_sb3.rst](docs/usage/train_with_sb3.rst)
- [examples/PickAndPlace.ipynb](examples/PickAndPlace.ipynb)
- [examples/train_push.py](examples/train_push.py)

</details>



## Purpose and Scope

This page provides an overview of training reinforcement learning agents on panda-gym environments. It covers the design principles that make panda-gym suitable for RL, the goal-conditioned environment structure, and the general training workflow. For specific integration details, see [Stable-Baselines3 Integration](#6.1), [RL Baselines3 Zoo](#6.2), and [Training Examples](#6.3). For basic environment interaction without RL training, see [Basic Interaction](#5.1).

**Sources:** [README.md:65-67](), [docs/usage/train_with_sb3.rst:1-10]()

## Goal-Conditioned Design

panda-gym environments implement a goal-conditioned design that makes them particularly suited for reinforcement learning with techniques like Hindsight Experience Replay (HER). This design separates the observation into three distinct components:

| Component | Type | Description |
|-----------|------|-------------|
| `observation` | `dict` | Contains robot state and task-specific observations |
| `achieved_goal` | `np.ndarray` | The goal currently achieved by the agent |
| `desired_goal` | `np.ndarray` | The goal the agent should achieve |

The environment's `step()` method returns observations as a dictionary with these three keys, enabling goal-conditioned RL algorithms to work directly without modification.

### Observation Structure Diagram

```mermaid
graph TB
    subgraph "Environment Step Return"
        OBS["obs: dict"]
        REWARD["reward: float"]
        TERM["terminated: bool"]
        TRUNC["truncated: bool"]
        INFO["info: dict"]
    end
    
    subgraph "Observation Dictionary Structure"
        OBS_DICT["observation: np.ndarray<br/>(robot state + task observations)"]
        ACH_GOAL["achieved_goal: np.ndarray<br/>(current goal state)"]
        DES_GOAL["desired_goal: np.ndarray<br/>(target goal state)"]
    end
    
    subgraph "Task Methods"
        GET_OBS["Task.get_obs()"]
        GET_ACH["Task.get_achieved_goal()"]
        COMPUTE_REW["Task.compute_reward(achieved_goal, desired_goal)"]
        IS_SUCCESS["Task.is_success(achieved_goal, desired_goal)"]
    end
    
    OBS --> OBS_DICT
    OBS --> ACH_GOAL
    OBS --> DES_GOAL
    
    GET_OBS --> OBS_DICT
    GET_ACH --> ACH_GOAL
    GET_ACH --> COMPUTE_REW
    COMPUTE_REW --> REWARD
    IS_SUCCESS --> INFO
    
    DES_GOAL -.->|"sampled in Task.reset()"| GET_ACH
```

**Sources:** [docs/custom/custom_task.rst:14-20](), [examples/train_push.py:4-12]()

## Sparse vs Dense Rewards

Each environment variant is available with two reward types:

- **Sparse rewards**: Return `1.0` when the task succeeds, `0.0` otherwise. Corresponds to `Task.is_success()` cast to float.
- **Dense rewards**: Typically use negative distance to goal, providing continuous reward signal.

Sparse reward environments require techniques like HER to train effectively, as successful episodes are rare during initial exploration. Dense reward environments can be trained with standard off-policy algorithms but may be less sample-efficient for complex tasks.

Environment naming convention: 
- Sparse: `PandaPush-v3` (default)
- Dense: `PandaPushDense-v3`

**Sources:** [docs/custom/custom_task.rst:60-62](), [docs/usage/train_with_sb3.rst:19-29]()

## Training Workflow Overview

```mermaid
graph TB
    subgraph "RL Training Loop"
        MAKE["gym.make('PandaPush-v3')"]
        MODEL["RL Algorithm<br/>(DDPG, SAC, TQC, TD3)"]
        POLICY["MultiInputPolicy<br/>(handles dict observations)"]
        BUFFER["HerReplayBuffer<br/>(for sparse rewards)"]
    end
    
    subgraph "panda-gym Environment"
        ENV["RobotTaskEnv"]
        ROBOT["Panda Robot"]
        TASK["Task (Push, Reach, etc.)"]
    end
    
    subgraph "Training Data Flow"
        ACTION["action: np.ndarray"]
        OBS_OUT["obs: dict<br/>{observation, achieved_goal, desired_goal}"]
        REWARD_OUT["reward: float"]
    end
    
    subgraph "Key Components"
        HER["Hindsight Experience Replay<br/>Relabels failed transitions<br/>with achieved goals"]
        GOAL_COND["Goal-Conditioned Policy<br/>π(s, g) → a"]
    end
    
    MAKE --> ENV
    ENV --> ROBOT
    ENV --> TASK
    
    MODEL --> POLICY
    MODEL --> BUFFER
    BUFFER --> HER
    
    POLICY --> ACTION
    ACTION --> ENV
    ENV --> OBS_OUT
    ENV --> REWARD_OUT
    
    OBS_OUT --> POLICY
    OBS_OUT --> BUFFER
    REWARD_OUT --> BUFFER
    
    HER -.->|"enables sparse reward learning"| TASK
    POLICY --> GOAL_COND
    OBS_OUT -.->|"achieved_goal, desired_goal"| GOAL_COND
```

**Sources:** [examples/train_push.py:1-13](), [docs/usage/train_with_sb3.rst:16-33]()

## Reinforcement Learning Frameworks

### Primary Framework: stable-baselines3

panda-gym environments are designed to work with [stable-baselines3](https://stable-baselines3.readthedocs.io/) (SB3), a popular RL library built on PyTorch. SB3 provides:

- **Algorithms**: DDPG, SAC, TD3, TQC (all compatible with continuous action spaces)
- **MultiInputPolicy**: Handles dictionary observation spaces natively
- **HerReplayBuffer**: Implements Hindsight Experience Replay for goal-conditioned environments
- **Training utilities**: Callbacks, logging, model saving/loading

**Important Version Compatibility Note:**

⚠️ As of the current version, SB3 is **not compatible with panda-gym v3**. To use SB3 with panda-gym, you must use `panda-gym==2.0.0`. See [SB3 PR#780](https://github.com/DLR-RM/stable-baselines3/pull/780) for progress on gymnasium compatibility.

### Extended Framework: RL Baselines3 Zoo

The RL Baselines3 Zoo provides a higher-level training framework built on top of SB3, offering:

- Pre-configured hyperparameters for various environments
- Training scripts with experiment management
- Evaluation and plotting utilities
- Video recording capabilities

⚠️ The current version of RL Baselines3 Zoo provides hyperparameters for panda-gym v1 only. Users must manually configure hyperparameters in `hyperparameters/<ALGO>.yml` for newer versions.

**Sources:** [docs/usage/train_with_sb3.rst:6-43](), [README.md:65-67]()

## Training Components Mapping

The following table maps high-level RL concepts to specific code entities in the panda-gym + SB3 ecosystem:

| Concept | Code Entity | Location | Purpose |
|---------|-------------|----------|---------|
| Environment Creation | `gym.make("PandaPush-v3")` | gymnasium registry | Instantiates environment |
| Policy Network | `MultiInputPolicy` | stable_baselines3 | Handles dict observations |
| RL Algorithm | `DDPG`, `SAC`, `TQC`, `TD3` | stable_baselines3 | Off-policy algorithms |
| Experience Replay | `HerReplayBuffer` | stable_baselines3 | HER implementation |
| Observation Dict | `{"observation": ..., "achieved_goal": ..., "desired_goal": ...}` | Task methods | Goal-conditioned obs |
| Reward Function | `Task.compute_reward(achieved_goal, desired_goal, info)` | [panda_gym/envs/core.py]() | Task-specific rewards |
| Success Metric | `Task.is_success(achieved_goal, desired_goal, info)` | [panda_gym/envs/core.py]() | Binary success check |
| Goal Sampling | `Task.reset()` sets `self.goal` | Task implementations | Random goal generation |

**Sources:** [examples/train_push.py:3-11](), [docs/custom/custom_task.rst:14-62]()

## Algorithm Selection

Different tasks benefit from different RL algorithms:

### Recommended Algorithms

| Task Complexity | Algorithms | Notes |
|----------------|------------|-------|
| Simple (Reach, Push, Slide) | DDPG, TD3 | Efficient for simpler tasks |
| Medium (PickAndPlace, Flip) | SAC, TQC | Better exploration |
| Complex (Stack) | TQC, SAC | Requires sophisticated exploration |

All algorithms should be paired with `HerReplayBuffer` when using sparse rewards. For dense rewards, standard replay buffers may suffice.

### Training Configuration

Basic training configuration requires:

1. **Policy**: Always use `MultiInputPolicy` for dict observations
2. **Replay Buffer**: Use `HerReplayBuffer` for sparse rewards
3. **Timesteps**: Typical ranges:
   - Simple tasks: 30,000 - 100,000 steps
   - Complex tasks: 500,000 - 1,000,000 steps
4. **Verbosity**: Set `verbose=1` for training progress output

**Sources:** [docs/usage/train_with_sb3.rst:19-58](), [examples/train_push.py:10-12]()

## Goal-Conditioned RL and HER

### Why Hindsight Experience Replay?

With sparse rewards, random exploration rarely achieves the goal initially, making the agent receive almost all zero rewards. HER solves this by:

1. Collecting experience with the original goal (mostly failures)
2. Replaying transitions by replacing the desired goal with the achieved goal
3. Treating "failures" as successes for different goals
4. Learning value functions that generalize across goals

```mermaid
graph LR
    subgraph "Original Transition"
        S1["State: s"]
        A1["Action: a"]
        S2["Next State: s'"]
        G1["Desired Goal: g_desired"]
        R1["Reward: 0<br/>(failed to reach g_desired)"]
    end
    
    subgraph "HER Replayed Transition"
        S1_H["State: s"]
        A1_H["Action: a"]
        S2_H["Next State: s'"]
        G2["Desired Goal: g_achieved<br/>(from original achieved_goal)"]
        R2["Reward: 1<br/>(successfully reached g_achieved)"]
    end
    
    S1 --> A1
    A1 --> S2
    S2 --> G1
    G1 --> R1
    
    S1_H --> A1_H
    A1_H --> S2_H
    S2_H --> G2
    G2 --> R2
    
    R1 -.->|"HER relabeling"| R2
```

The `HerReplayBuffer` from stable-baselines3 implements this automatically when used with panda-gym's goal-conditioned observation structure.

**Sources:** [examples/train_push.py:4](), [docs/usage/train_with_sb3.rst:9-10]()

## Control Types and Training

Each task is available with two control modes, which affect action space and training difficulty:

| Control Type | Action Space Dimension | Description | Training Difficulty |
|--------------|----------------------|-------------|---------------------|
| End-effector (`ee`) | 4 (3 position + 1 gripper) | Cartesian space control | Easier (default) |
| Joint-level (`joints`) | 8 (7 joints + 1 gripper) | Joint angle control | Harder, more DoF |

Environment naming:
- End-effector: `PandaPush-v3` (default)
- Joint-level: `PandaPushJoints-v3`

The end-effector control mode is recommended for initial training as it reduces the action space dimensionality and leverages the robot's inverse kinematics.

**Sources:** [README.md:54-63]()

## Next Steps

For detailed information on specific aspects of training:

- **[Stable-Baselines3 Integration](#6.1)**: Detailed SB3 setup, API usage, and configuration options
- **[RL Baselines3 Zoo](#6.2)**: Using the Zoo framework for automated training and evaluation
- **[Training Examples](#6.3)**: Complete, runnable training scripts with explanations

For environment customization that affects training:
- **[Creating Custom Tasks](#7.1)**: Define custom reward functions and success criteria
- **[Environment Variants](#4.1)**: Understanding the 24 built-in environment variants

**Sources:** [docs/usage/train_with_sb3.rst:1-67](), [README.md:1-83]()

---

