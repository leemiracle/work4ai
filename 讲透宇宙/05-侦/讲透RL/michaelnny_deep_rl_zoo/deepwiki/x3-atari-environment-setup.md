<!-- source: DeepWiki mcp.deepwiki.com · repo michaelnny/deep_rl_zoo · extra page Atari Environment Setup · fetched 2026-12-07 -->

# Atari Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_rl_zoo/gym_env.py](deep_rl_zoo/gym_env.py)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document explains the Atari-specific environment preprocessing pipeline implemented in Deep RL Zoo. It covers the `create_atari_environment` function, Atari-specific wrappers, frame processing configurations, and the recommended setup according to the Nature DQN paper. For general information about environment wrappers and their implementations, see [Environment Wrappers](#2.1.1). For non-Atari environments, see [Classic and Continuous Control Setup](#2.1.3).

---

## Overview

Atari 2600 games present unique challenges for reinforcement learning agents due to their high-dimensional visual input, temporal dependencies, and deterministic behavior. The Deep RL Zoo implements a standard preprocessing pipeline based on the Nature DQN paper that addresses these challenges through a series of wrapper transformations. The primary entry point is the `create_atari_environment` function at [deep_rl_zoo/gym_env.py:421-505](), which orchestrates the application of multiple wrappers in a specific order.

**Sources:** [deep_rl_zoo/gym_env.py:421-505]()

---

## Environment Creation Function

### Function Signature

The `create_atari_environment` function provides comprehensive control over Atari preprocessing:

```python
def create_atari_environment(
    env_name: str,
    seed: int = 1,
    frame_skip: int = 4,
    frame_stack: int = 4,
    frame_height: int = 84,
    frame_width: int = 84,
    noop_max: int = 30,
    max_episode_steps: int = 108000,
    obscure_epsilon: float = 0.0,
    terminal_on_life_loss: bool = False,
    clip_reward: bool = True,
    sticky_action: bool = True,
    scale_obs: bool = False,
    channel_first: bool = True,
) -> gym.Env
```

**Sources:** [deep_rl_zoo/gym_env.py:421-436]()

### Parameter Reference

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `env_name` | str | required | Environment name without 'NoFrameskip' suffix (e.g., 'Pong', 'Breakout') |
| `seed` | int | 1 | Random seed for reproducibility |
| `frame_skip` | int | 4 | Number of frames to repeat each action (frame skipping with max pooling) |
| `frame_stack` | int | 4 | Number of consecutive frames to stack for temporal context |
| `frame_height` | int | 84 | Height of resized observation frames |
| `frame_width` | int | 84 | Width of resized observation frames |
| `noop_max` | int | 30 | Maximum random no-op actions at episode start to reduce determinism |
| `max_episode_steps` | int | 108000 | Episode timeout (30 minutes at 60 FPS) |
| `obscure_epsilon` | float | 0.0 | Probability of obscuring observations for POMDP environments |
| `terminal_on_life_loss` | bool | False | Whether to treat life loss as episode termination |
| `clip_reward` | bool | True | Clip rewards to [-1, 1] range |
| `sticky_action` | bool | True | Enable sticky actions (0.25 probability of repeating last action) |
| `scale_obs` | bool | False | Scale pixel values from [0, 255] to [0, 1] (increases memory usage) |
| `channel_first` | bool | True | Convert observation shape from [H, W, C] to [C, H, W] for PyTorch |

**Sources:** [deep_rl_zoo/gym_env.py:440-458]()

---

## Preprocessing Pipeline

### Complete Wrapper Chain

The following diagram shows the exact sequence of wrappers applied to an Atari environment. The order is critical because each wrapper's behavior depends on the observation and action spaces established by previous wrappers.

```mermaid
graph TB
    Base["gym.make(env_name + 'NoFrameskip-v4')"]
    TimeLimit["gym.wrappers.TimeLimit<br/>max_episode_steps=108000"]
    NoopReset["NoopReset<br/>noop_max=30"]
    StickyAction["StickyAction<br/>eps=0.25"]
    MaxAndSkip["MaxAndSkip<br/>skip=4"]
    ObscureObs["ObscureObservation<br/>epsilon"]
    LifeLoss["LifeLoss<br/>terminal_on_life_loss"]
    ResizeGray["ResizeAndGrayscaleFrame<br/>84x84, grayscale"]
    ScaleFrame["ScaleFrame<br/>divide by 255"]
    RecordRaw["RecordRawReward"]
    ClipReward["ClipRewardWithBound<br/>bound=1.0"]
    FrameStack["FrameStack<br/>k=4"]
    ChannelFirst["ObservationChannelFirst<br/>PyTorch format"]
    ObsToNumpy["ObservationToNumpy"]
    VisitedRoom["VisitedRoomInfo<br/>Montezuma/Pitfall only"]
    
    Base --> TimeLimit
    TimeLimit --> NoopReset
    NoopReset --> StickyAction
    StickyAction --> MaxAndSkip
    MaxAndSkip --> ObscureObs
    ObscureObs --> LifeLoss
    LifeLoss --> ResizeGray
    ResizeGray --> ScaleFrame
    ScaleFrame --> RecordRaw
    RecordRaw --> ClipReward
    ClipReward --> FrameStack
    FrameStack --> ChannelFirst
    FrameStack --> ObsToNumpy
    ChannelFirst --> VisitedRoom
    ObsToNumpy --> VisitedRoom
    
    style Base fill:#f9f9f9
    style TimeLimit fill:#e8f4f8
    style NoopReset fill:#e8f4f8
    style StickyAction fill:#e8f4f8
    style MaxAndSkip fill:#e8f4f8
    style ResizeGray fill:#fff4e6
    style ScaleFrame fill:#fff4e6
    style FrameStack fill:#fff4e6
    style ChannelFirst fill:#fff4e6
    style ClipReward fill:#f0f0f0
    style LifeLoss fill:#e8f4f8
    style VisitedRoom fill:#f0f0f0
```

**Sources:** [deep_rl_zoo/gym_env.py:465-504]()

### Pipeline Stage Details

The preprocessing pipeline can be conceptually divided into five stages:

#### Stage 1: Environment Initialization
- **Base Environment**: Creates the NoFrameskip-v4 variant [deep_rl_zoo/gym_env.py:465]()
- **TimeLimit Wrapper**: Sets episode length to 108,000 steps (30 minutes) [deep_rl_zoo/gym_env.py:470]()
- **Validation**: Ensures environment name doesn't include 'NoFrameskip' [deep_rl_zoo/gym_env.py:462-463]()

#### Stage 2: Action-Level Augmentation
- **NoopReset**: Executes 1-30 random no-op actions at episode start [deep_rl_zoo/gym_env.py:472-473]()
- **StickyAction**: Repeats previous action with 25% probability [deep_rl_zoo/gym_env.py:474-475]()
- **MaxAndSkip**: Repeats action for 4 frames, max-pools last 2 frames [deep_rl_zoo/gym_env.py:476-477]()

#### Stage 3: Observation Transformation
- **ObscureObservation**: Optionally obscures observations for POMDP experiments [deep_rl_zoo/gym_env.py:479-481]()
- **LifeLoss**: Handles agent lives for episodic training [deep_rl_zoo/gym_env.py:482-483]()
- **ResizeAndGrayscaleFrame**: Converts to 84×84 grayscale [deep_rl_zoo/gym_env.py:485]()
- **ScaleFrame**: Optional scaling to [0, 1] range [deep_rl_zoo/gym_env.py:487-488]()

#### Stage 4: Reward Processing
- **RecordRawReward**: Stores unclipped reward in info dict [deep_rl_zoo/gym_env.py:491]()
- **ClipRewardWithBound**: Clips rewards to [-1, 1] [deep_rl_zoo/gym_env.py:492]()

#### Stage 5: Frame Stacking and Format Conversion
- **FrameStack**: Stacks 4 consecutive frames [deep_rl_zoo/gym_env.py:494-495]()
- **ObservationChannelFirst**: Converts [H, W, C] to [C, H, W] for PyTorch [deep_rl_zoo/gym_env.py:496-497]()
- **ObservationToNumpy**: Alternative to channel-first for non-PyTorch frameworks [deep_rl_zoo/gym_env.py:500]()
- **VisitedRoomInfo**: Tracks unique rooms visited (Montezuma's Revenge, Pitfall) [deep_rl_zoo/gym_env.py:502-503]()

**Sources:** [deep_rl_zoo/gym_env.py:465-504]()

---

## Atari-Specific Wrappers

### NoopReset Wrapper

The `NoopReset` wrapper reduces environment determinism by executing a random number of no-op actions (1 to `noop_max`) at the beginning of each episode.

```mermaid
graph LR
    Reset["env.reset()"]
    Sample["sample noops ~ U(1, 30)"]
    Execute["execute noops"]
    Terminal{"done?"}
    ResetAgain["reset again"]
    Return["return observation"]
    
    Reset --> Sample
    Sample --> Execute
    Execute --> Terminal
    Terminal -->|yes| ResetAgain
    Terminal -->|no| Return
    ResetAgain --> Execute
```

**Implementation Details:**
- Wrapper class: `NoopReset` [deep_rl_zoo/gym_env.py:58-86]()
- Assumes action 0 is the no-op action [deep_rl_zoo/gym_env.py:67-68]()
- Validates no-op exists via `get_action_meanings()` [deep_rl_zoo/gym_env.py:68]()
- Resets environment if episode terminates during no-ops [deep_rl_zoo/gym_env.py:81-82]()

**Sources:** [deep_rl_zoo/gym_env.py:58-86]()

### StickyAction Wrapper

The `StickyAction` wrapper introduces stochasticity by repeating the previous action with probability ε (default 0.25) instead of executing the requested action.

**Implementation Details:**
- Wrapper class: `StickyAction` [deep_rl_zoo/gym_env.py:111-128]()
- Default probability: 0.25 [deep_rl_zoo/gym_env.py:114]()
- Maintains `last_action` state variable [deep_rl_zoo/gym_env.py:117]()
- Resets `last_action` to 0 on episode reset [deep_rl_zoo/gym_env.py:127]()

**Purpose:** This wrapper simulates the hardware limitations of the Atari 2600, where the joystick could occasionally "stick" in the previous position. It provides a more realistic evaluation environment and prevents agents from over-fitting to deterministic dynamics.

**Sources:** [deep_rl_zoo/gym_env.py:111-128]()

### MaxAndSkip Wrapper

The `MaxAndSkip` wrapper implements frame skipping with max pooling to address computational efficiency and flickering sprites in Atari games.

```mermaid
graph TB
    Input["action from agent"]
    Buffer["obs_buffer[2]"]
    Skip["repeat action skip=4 times"]
    Store1["obs_buffer[0] = obs at t-1"]
    Store2["obs_buffer[1] = obs at t"]
    MaxPool["max_frame = max(obs_buffer)"]
    Accumulate["total_reward += reward"]
    Output["return max_frame, total_reward"]
    
    Input --> Skip
    Skip --> Store1
    Skip --> Store2
    Store1 --> Buffer
    Store2 --> Buffer
    Buffer --> MaxPool
    Skip --> Accumulate
    MaxPool --> Output
    Accumulate --> Output
```

**Implementation Details:**
- Wrapper class: `MaxAndSkip` [deep_rl_zoo/gym_env.py:170-199]()
- Default skip value: 4 frames [deep_rl_zoo/gym_env.py:173]()
- Maintains 2-frame buffer for max pooling [deep_rl_zoo/gym_env.py:176]()
- Stores observations at positions `skip-2` and `skip-1` [deep_rl_zoo/gym_env.py:185-188]()
- Sums rewards across skipped frames [deep_rl_zoo/gym_env.py:189]()
- Breaks early if episode terminates [deep_rl_zoo/gym_env.py:190-191]()
- Applies element-wise max pooling [deep_rl_zoo/gym_env.py:194]()

**Rationale:** Max pooling over the last two frames addresses sprite flickering issues in some Atari games where objects alternate between visible and invisible across consecutive frames. Frame skipping reduces computational cost by a factor of 4 while maintaining game playability.

**Sources:** [deep_rl_zoo/gym_env.py:170-199]()

### LifeLoss Wrapper

The `LifeLoss` wrapper provides fine-grained control over episode termination in games with multiple lives.

**Implementation Details:**
- Wrapper class: `LifeLoss` [deep_rl_zoo/gym_env.py:131-167]()
- Tracks current lives via `ale.lives()` [deep_rl_zoo/gym_env.py:144]()
- Adds `loss_life` boolean to info dict [deep_rl_zoo/gym_env.py:150]()
- Only sets `loss_life=True` when lives decrease and `lives > 0` [deep_rl_zoo/gym_env.py:146-150]()
- Resets only on true game over (`was_real_terminated`) [deep_rl_zoo/gym_env.py:161-162]()
- Executes no-op step if not truly terminated [deep_rl_zoo/gym_env.py:164-165]()

**Design Rationale:** This wrapper allows algorithms to distinguish between life loss (which might be used for episodic termination in training) and true game over, while ensuring all game states remain reachable during training.

**Sources:** [deep_rl_zoo/gym_env.py:131-167]()

### VisitedRoomInfo Wrapper

For exploration-focused games like Montezuma's Revenge and Pitfall, the `VisitedRoomInfo` wrapper tracks the number of unique rooms visited during an episode.

**Implementation Details:**
- Wrapper class: `VisitedRoomInfo` [deep_rl_zoo/gym_env.py:321-342]()
- Reads room ID from Atari RAM at specified address [deep_rl_zoo/gym_env.py:331-334]()
- Montezuma's Revenge: room address 3 [deep_rl_zoo/gym_env.py:503]()
- Pitfall: room address 1 [deep_rl_zoo/gym_env.py:503]()
- Maintains `visited_rooms` set [deep_rl_zoo/gym_env.py:329]()
- Adds `episode_visited_rooms` to info dict on episode end [deep_rl_zoo/gym_env.py:340]()
- Clears visited rooms set after episode [deep_rl_zoo/gym_env.py:341]()

**Sources:** [deep_rl_zoo/gym_env.py:321-342](), [deep_rl_zoo/gym_env.py:502-503]()

---

## Frame Processing

### ResizeAndGrayscaleFrame Wrapper

This wrapper performs the standard Nature DQN image preprocessing: conversion to grayscale and resizing to 84×84 pixels.

**Implementation Details:**
- Wrapper class: `ResizeAndGrayscaleFrame` [deep_rl_zoo/gym_env.py:202-235]()
- Default dimensions: 84×84 [deep_rl_zoo/gym_env.py:207]()
- Grayscale conversion: `cv2.COLOR_RGB2GRAY` [deep_rl_zoo/gym_env.py:228]()
- Resize method: `cv2.INTER_AREA` interpolation [deep_rl_zoo/gym_env.py:229]()
- Expands grayscale to [H, W, 1] shape [deep_rl_zoo/gym_env.py:233]()
- Updates observation space to reflect new dimensions [deep_rl_zoo/gym_env.py:217-222]()

**Sources:** [deep_rl_zoo/gym_env.py:202-235]()

### ScaleFrame Wrapper

The optional `ScaleFrame` wrapper normalizes pixel values from [0, 255] to [0, 1].

**Implementation Details:**
- Wrapper class: `ScaleFrame` [deep_rl_zoo/gym_env.py:308-318]()
- Division operation: `np.array(obs).astype(np.float32) / 255.0` [deep_rl_zoo/gym_env.py:318]()
- Changes dtype from `uint8` to `float32` [deep_rl_zoo/gym_env.py:313]()
- Updates observation space bounds to [0.0, 1.0] [deep_rl_zoo/gym_env.py:313]()

**Warning:** This wrapper undoes the memory optimization of `LazyFrames` and requires 4-5× more memory in replay buffers. It is disabled by default (`scale_obs=False`).

**Sources:** [deep_rl_zoo/gym_env.py:308-318](), [deep_rl_zoo/gym_env.py:456]()

### FrameStack Wrapper and LazyFrames

The `FrameStack` wrapper stacks multiple consecutive frames to provide temporal context. It uses `LazyFrames` for memory efficiency.

**FrameStack Implementation:**
- Wrapper class: `FrameStack` [deep_rl_zoo/gym_env.py:238-266]()
- Default stack size: 4 frames [deep_rl_zoo/gym_env.py:246]()
- Uses `collections.deque` with `maxlen=k` [deep_rl_zoo/gym_env.py:249]()
- Returns `LazyFrames` object [deep_rl_zoo/gym_env.py:266]()
- Updates observation space: `shape[-1] * k` channels [deep_rl_zoo/gym_env.py:251]()
- Initializes with `k` copies of initial observation on reset [deep_rl_zoo/gym_env.py:254-256]()

**LazyFrames Optimization:**
- Class: `LazyFrames` [deep_rl_zoo/gym_env.py:269-305]()
- Stores frame references instead of concatenated array [deep_rl_zoo/gym_env.py:279]()
- Defers concatenation until `__array__()` is called [deep_rl_zoo/gym_env.py:282-286]()
- Crucial for memory efficiency in replay buffers [deep_rl_zoo/gym_env.py:271-273]()
- Provides array-like interface: `__getitem__`, `__len__` [deep_rl_zoo/gym_env.py:297-298]()
- Utility methods: `frame(i)` returns individual frame [deep_rl_zoo/gym_env.py:304-305]()

**Sources:** [deep_rl_zoo/gym_env.py:238-305]()

### ObservationChannelFirst Wrapper

For PyTorch compatibility, this wrapper converts observations from [H, W, C] to [C, H, W] format.

**Implementation Details:**
- Wrapper class: `ObservationChannelFirst` [deep_rl_zoo/gym_env.py:372-388]()
- Transpose operation: `(2, 0, 1)` [deep_rl_zoo/gym_env.py:386]()
- Ensures C-contiguous memory layout [deep_rl_zoo/gym_env.py:388]()
- Important for state compression in replay buffers [deep_rl_zoo/gym_env.py:387]()
- Updates observation space shape [deep_rl_zoo/gym_env.py:377-381]()

**Sources:** [deep_rl_zoo/gym_env.py:372-388]()

---

## Environment Name Format

### NoFrameskip Suffix

The system explicitly requires environment names without the 'NoFrameskip' suffix and automatically appends it:

```python
if 'NoFrameskip' in env_name:
    raise ValueError(f'Environment name should not include NoFrameskip, got {env_name}')

env = gym.make(f'{env_name}NoFrameskip-v4')
```

**Correct Usage:**
- ✓ `create_atari_environment('Pong')`
- ✓ `create_atari_environment('Breakout')`
- ✓ `create_atari_environment('MontezumaRevenge')`

**Incorrect Usage:**
- ✗ `create_atari_environment('PongNoFrameskip-v4')`

**Rationale:** The NoFrameskip variant provides frame-level control, allowing the `MaxAndSkip` wrapper to implement custom frame skipping. Non-NoFrameskip variants have built-in frame skipping that cannot be controlled.

**Sources:** [deep_rl_zoo/gym_env.py:462-465]()

### Version Specification

All Atari environments use the `-v4` version suffix automatically:

```python
env = gym.make(f'{env_name}NoFrameskip-v4')
```

This ensures consistency with the ALE (Arcade Learning Environment) version 0.7+ which introduced improved reproducibility and determinism controls.

**Sources:** [deep_rl_zoo/gym_env.py:465](), [requirements.txt:8]()

---

## Configuration Patterns

### Standard Nature DQN Setup

The default parameters replicate the Nature DQN preprocessing pipeline:

```python
env = create_atari_environment(
    env_name='Pong',
    frame_skip=4,           # 4-frame action repeat
    frame_stack=4,          # Stack 4 frames
    frame_height=84,        # 84×84 resolution
    frame_width=84,
    noop_max=30,           # Random 1-30 no-ops
    clip_reward=True,       # Clip to [-1, 1]
    sticky_action=True,     # 0.25 sticky probability
    scale_obs=False,        # Keep uint8 format
    channel_first=True,     # PyTorch [C, H, W]
)
```

**Sources:** [deep_rl_zoo/gym_env.py:421-436]()

### Configuration for Different Algorithms

| Algorithm | `terminal_on_life_loss` | `scale_obs` | `max_episode_steps` | Rationale |
|-----------|------------------------|-------------|---------------------|-----------|
| DQN, DDQN | False | False | 108000 | Standard value-based setup |
| DRQN, R2D2 | False | False | 108000 | Recurrent networks need full episodes |
| A2C, PPO | False | False | 108000 | Policy gradient with full trajectories |
| IMPALA | False | False | 108000 | Distributed training with long episodes |
| Agent57, NGU | False | False | 108000 | Exploration algorithms need episode continuity |

**Memory Considerations:**
- `scale_obs=False`: Recommended for algorithms using large replay buffers (DQN variants, R2D2)
- `scale_obs=True`: Can be used for on-policy algorithms (PPO, A2C) with smaller memory footprints

**Sources:** [deep_rl_zoo/gym_env.py:456]()

### POMDP Experiments

To create partially observable environments for testing recurrent architectures:

```python
env = create_atari_environment(
    env_name='Pong',
    obscure_epsilon=0.5,    # Obscure 50% of frames
    frame_stack=1,          # Reduce or disable frame stacking
    terminal_on_life_loss=False,
)
```

The `obscure_epsilon` parameter causes observations to be zeroed out with the specified probability, forcing the agent to maintain memory of past states.

**Sources:** [deep_rl_zoo/gym_env.py:452](), [deep_rl_zoo/gym_env.py:479-481]()

---

## Observation Space Transformation

The following table shows how observation shapes transform through the preprocessing pipeline:

| Stage | Shape | Dtype | Memory per Frame |
|-------|-------|-------|------------------|
| Raw ALE | [210, 160, 3] | uint8 | 100.8 KB |
| After MaxAndSkip | [210, 160, 3] | uint8 | 100.8 KB |
| After ResizeAndGrayscale | [84, 84, 1] | uint8 | 7.056 KB |
| After ScaleFrame (optional) | [84, 84, 1] | float32 | 28.224 KB |
| After FrameStack (k=4) | [84, 84, 4] | uint8 / float32 | 28.224 KB / 112.896 KB |
| After ObservationChannelFirst | [4, 84, 84] | uint8 / float32 | 28.224 KB / 112.896 KB |

**Memory Impact:**
- Frame stacking with `LazyFrames`: Minimal overhead (shared frames)
- Frame stacking after `ScaleFrame`: 4× memory per stacked observation
- Replay buffer with 1M transitions and `scale_obs=True`: ~107 GB vs ~27 GB with `scale_obs=False`

**Sources:** [deep_rl_zoo/gym_env.py:202-388]()

---

## Data Flow Diagram

The following diagram illustrates how observations and actions flow through the complete Atari preprocessing pipeline:

```mermaid
graph TB
    Agent["Agent<br/>(Neural Network)"]
    
    subgraph "Outbound: Action Processing"
        A1["action: int (discrete)"]
        A2["StickyAction<br/>repeat with 0.25 prob"]
        A3["MaxAndSkip<br/>repeat 4 times"]
        ALE["ALE Emulator<br/>(base env)"]
    end
    
    subgraph "Inbound: Observation Processing"
        O1["raw frame<br/>[210, 160, 3] uint8"]
        O2["max pooled frame<br/>[210, 160, 3] uint8"]
        O3["grayscale + resize<br/>[84, 84, 1] uint8"]
        O4["scaled (optional)<br/>[84, 84, 1] float32"]
        O5["stacked<br/>[84, 84, 4] LazyFrames"]
        O6["channel first<br/>[4, 84, 84] ndarray"]
    end
    
    subgraph "Reward Processing"
        R1["raw reward: float"]
        R2["RecordRawReward<br/>save to info"]
        R3["ClipRewardWithBound<br/>clip to [-1, 1]"]
        R4["clipped reward: float"]
    end
    
    Agent -->|"select action"| A1
    A1 --> A2
    A2 --> A3
    A3 --> ALE
    
    ALE -->|"observe"| O1
    O1 --> O2
    O2 --> O3
    O3 --> O4
    O4 --> O5
    O5 --> O6
    O6 -->|"preprocessed obs"| Agent
    
    ALE -->|"reward"| R1
    R1 --> R2
    R2 --> R3
    R3 --> R4
    R4 -->|"clipped reward"| Agent
    R2 -.->|"info['raw_reward']"| Agent
```

**Sources:** [deep_rl_zoo/gym_env.py:421-505]()

---

## Special Game Handling

### Games Requiring FIRE Action

Some Atari games (e.g., Breakout) require a FIRE action to start gameplay. While the `FireOnReset` wrapper is implemented at [deep_rl_zoo/gym_env.py:89-108](), it is **not** included in the standard `create_atari_environment` pipeline.

**Manual Application:**
```python
from deep_rl_zoo.gym_env import FireOnReset
env = create_atari_environment('Breakout')
env = FireOnReset(env)  # Apply after create_atari_environment
```

**Implementation Details:**
- Assumes FIRE is action 1 [deep_rl_zoo/gym_env.py:94]()
- Executes actions 1 and 2 on reset [deep_rl_zoo/gym_env.py:99-104]()
- Resets again if episode terminates [deep_rl_zoo/gym_env.py:100-104]()

**Sources:** [deep_rl_zoo/gym_env.py:89-108]()

### Exploration-Focused Games

Montezuma's Revenge and Pitfall receive special treatment with the `VisitedRoomInfo` wrapper:

```python
if 'Montezuma' in env_name or 'Pitfall' in env_name:
    env = VisitedRoomInfo(env, room_address=3 if 'Montezuma' in env_name else 1)
```

This wrapper enables tracking exploration progress through the `episode_visited_rooms` metric in the info dictionary, which is crucial for evaluating exploration algorithms like NGU and Agent57.

**Sources:** [deep_rl_zoo/gym_env.py:502-503]()

---

## Integration with Training Systems

### Single-Thread Training

For single-threaded algorithms (DQN, DRQN, C51, QR-DQN, IQN):

```python
from deep_rl_zoo.gym_env import create_atari_environment

env = create_atari_environment(
    env_name='Pong',
    seed=seed,
    # ... other parameters
)
```

The environment is created once and used directly in the training loop. See [Training Loop System](#2.3) for details.

**Sources:** [deep_rl_zoo/gym_env.py:421-505]()

### Distributed Training

For distributed actor-learner architectures (PPO, IMPALA, R2D2, NGU, Agent57), each actor process creates its own environment instance with the same configuration but potentially different seeds:

```python
# In each actor process
env = create_atari_environment(
    env_name='Pong',
    seed=seed + rank,  # Different seed per actor
    # ... same parameters
)
```

This ensures deterministic behavior within each actor while maintaining diversity across actors. See [Parallel Training](#2.3.2) for the complete distributed architecture.

**Sources:** [deep_rl_zoo/gym_env.py:421-505]()

---

## Dependencies

The Atari environment setup relies on the following packages:

| Package | Version | Purpose |
|---------|---------|---------|
| `gym` | 0.25.2 | Gymnasium framework |
| `ale-py` | 0.7.5 | Arcade Learning Environment (ALE) |
| `AutoROM` | 0.6.1 | ROM management |
| `opencv-python` | 4.8.0.74 | Image processing (resize, grayscale) |
| `numpy` | 1.24.3 | Array operations |

**Sources:** [requirements.txt:6-11](), [requirements.txt:26-27]()

---

## Summary

The Atari environment setup in Deep RL Zoo implements a comprehensive preprocessing pipeline that:

1. **Reduces Determinism**: NoopReset and StickyAction wrappers prevent memorization
2. **Improves Efficiency**: MaxAndSkip reduces computation by 4×
3. **Standardizes Observations**: ResizeAndGrayscaleFrame produces consistent 84×84 inputs
4. **Provides Temporal Context**: FrameStack maintains 4-frame history
5. **Normalizes Rewards**: ClipRewardWithBound ensures stable training
6. **Optimizes Memory**: LazyFrames and uint8 observations minimize replay buffer size
7. **Ensures Compatibility**: ObservationChannelFirst adapts to PyTorch format
8. **Tracks Exploration**: VisitedRoomInfo monitors progress in hard exploration games

This pipeline is designed to be modular, allowing individual components to be enabled or disabled based on algorithm requirements while maintaining consistency with established research practices from the Nature DQN paper.

**Sources:** [deep_rl_zoo/gym_env.py:421-505]()

---

