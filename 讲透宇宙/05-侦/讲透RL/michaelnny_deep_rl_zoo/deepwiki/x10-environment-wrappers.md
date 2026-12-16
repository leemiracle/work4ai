<!-- source: DeepWiki mcp.deepwiki.com · repo michaelnny/deep_rl_zoo · extra page Environment Wrappers · fetched 2026-12-07 -->

# Environment Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_rl_zoo/gym_env.py](deep_rl_zoo/gym_env.py)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This page documents the environment wrapper system in Deep RL Zoo, which transforms raw Gym environments into preprocessed observations suitable for deep reinforcement learning algorithms. Wrappers implement the preprocessing pipeline described in the DQN Nature paper and its successors, including frame stacking, resizing, reward clipping, and various game-specific transformations.

For information about the higher-level environment creation functions that compose these wrappers, see [Atari Environment Setup](#2.1.2) and [Classic and Continuous Control Setup](#2.1.3). For the overall environment system architecture, see [Environment System](#2.1).

**Sources:** [deep_rl_zoo/gym_env.py:1-650]()

---

## Wrapper Design Pattern

Environment wrappers follow the Gym `Wrapper` API pattern, where each wrapper wraps an existing environment and modifies one or more aspects of its behavior (observations, rewards, actions, or info dictionaries). Wrappers can be stacked to create complex preprocessing pipelines.

```mermaid
graph LR
    RawEnv["gym.make(env_name)"]
    Wrapper1["Wrapper 1<br/>(e.g., NoopReset)"]
    Wrapper2["Wrapper 2<br/>(e.g., MaxAndSkip)"]
    Wrapper3["Wrapper 3<br/>(e.g., ResizeAndGrayscaleFrame)"]
    WrapperN["Wrapper N<br/>(e.g., FrameStack)"]
    Agent["Agent"]
    
    RawEnv --> Wrapper1
    Wrapper1 --> Wrapper2
    Wrapper2 --> Wrapper3
    Wrapper3 --> WrapperN
    WrapperN --> Agent
    
    Agent -->|"action"| WrapperN
    WrapperN -->|"obs, reward, done, info"| Agent
```

**Diagram: Wrapper Stacking Pattern**

Each wrapper intercepts and transforms data flowing between the agent and environment. Wrappers inherit from `gym.Wrapper`, `gym.ObservationWrapper`, or `gym.RewardWrapper` depending on what they modify.

**Sources:** [deep_rl_zoo/gym_env.py:58-650]()

---

## Wrapper Categories and Classes

The codebase implements wrappers across five functional categories:

| Category | Wrappers | Purpose |
|----------|----------|---------|
| **Episode Reset** | `NoopReset`, `FireOnReset`, `LifeLoss` | Control episode initialization and termination behavior |
| **Action Modification** | `StickyAction` | Add stochasticity to action execution |
| **Frame Processing** | `MaxAndSkip`, `ResizeAndGrayscaleFrame`, `FrameStack`, `ScaleFrame`, `ObservationChannelFirst` | Transform visual observations for neural networks |
| **Reward Modification** | `ClipRewardWithBound`, `RecordRawReward` | Normalize or bound reward signals |
| **State/Info Augmentation** | `ObscureObservation`, `VisitedRoomInfo`, `ClipObservationWithBound`, `ObservationToNumpy` | Add information or modify state space |

**Sources:** [deep_rl_zoo/gym_env.py:58-589]()

---

## Episode Reset Wrappers

### NoopReset

```mermaid
graph TD
    Reset["env.reset()"]
    SampleNoops["Sample noops ~ U[1, noop_max]"]
    ExecuteNoops["Execute noop_action<br/>noops times"]
    CheckDone{"Episode<br/>terminated?"}
    ResetAgain["env.reset()"]
    Return["Return observation"]
    
    Reset --> SampleNoops
    SampleNoops --> ExecuteNoops
    ExecuteNoops --> CheckDone
    CheckDone -->|"Yes"| ResetAgain
    CheckDone -->|"No"| Return
    ResetAgain --> Return
```

**Diagram: NoopReset Execution Flow**

The `NoopReset` wrapper reduces environment determinism by executing a random number of no-op actions (action 0) at episode start. This ensures different starting states across episodes.

**Implementation:** [deep_rl_zoo/gym_env.py:58-87]()

**Key Parameters:**
- `noop_max`: Maximum number of no-ops (default: 30)
- Assumes action 0 is "NOOP" via `env.unwrapped.get_action_meanings()[0]`

**Sources:** [deep_rl_zoo/gym_env.py:58-87]()

### FireOnReset

The `FireOnReset` wrapper handles games like Breakout that require pressing the "FIRE" button to start gameplay. On reset, it executes actions 1 and 2 (FIRE buttons) to ensure the game begins.

**Implementation:** [deep_rl_zoo/gym_env.py:89-109]()

**Requirements:**
- Environment must have "FIRE" as action 1
- At least 3 actions must be available

**Sources:** [deep_rl_zoo/gym_env.py:89-109]()

### LifeLoss

```mermaid
graph TB
    Step["env.step(action)"]
    GetLives["lives = env.ale.lives()"]
    Compare{"lives < self.lives<br/>and lives > 0?"}
    SetLossLife["info['loss_life'] = True"]
    NoLossLife["info['loss_life'] = False"]
    UpdateLives["self.lives = lives"]
    Return["Return obs, reward, done, info"]
    
    Step --> GetLives
    GetLives --> Compare
    Compare -->|"Yes"| SetLossLife
    Compare -->|"No"| NoLossLife
    SetLossLife --> UpdateLives
    NoLossLife --> UpdateLives
    UpdateLives --> Return
```

**Diagram: LifeLoss Detection Logic**

The `LifeLoss` wrapper adds a boolean `loss_life` key to the info dictionary when the agent loses a life in Atari games. Importantly, it does NOT mark life loss as terminal; the episode only ends on true game over. This preserves state reachability while allowing algorithms to treat life loss specially if desired.

**Implementation:** [deep_rl_zoo/gym_env.py:131-168]()

**Key Behavior:**
- Tracks lives via `env.unwrapped.ale.lives()`
- Only resets when `was_real_terminated` is True
- Otherwise, executes no-op to advance from life loss state

**Sources:** [deep_rl_zoo/gym_env.py:131-168]()

---

## Action Modification Wrappers

### StickyAction

The `StickyAction` wrapper implements sticky actions as described in "Revisiting the Arcade Learning Environment" (Machado et al., 2018). With probability `eps` (default 0.25), the wrapper repeats the previous action instead of executing the requested action.

**Implementation:** [deep_rl_zoo/gym_env.py:111-129]()

**Purpose:** Adds stochasticity to make the environment more challenging and reduce overfitting to deterministic action sequences.

**Key Parameters:**
- `eps`: Probability of repeating last action (default: 0.25)
- `last_action`: Tracks previous action (reset to 0 on episode start)

**Sources:** [deep_rl_zoo/gym_env.py:111-129]()

---

## Frame Processing Wrappers

### MaxAndSkip

```mermaid
graph LR
    subgraph "Frame Skip Loop (skip=4)"
        Step1["Step 1"]
        Step2["Step 2<br/>(store in buffer[0])"]
        Step3["Step 3<br/>(store in buffer[1])"]
        Step4["Step 4"]
    end
    
    MaxPool["max_frame = max(buffer[0], buffer[1])"]
    Return["Return max_frame, total_reward"]
    
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> MaxPool
    MaxPool --> Return
```

**Diagram: MaxAndSkip Frame Processing**

The `MaxAndSkip` wrapper implements frame skipping with max pooling. The agent's action is repeated for `skip` frames (default: 4), rewards are summed, and the maximum pixel values from the last two frames are returned. This addresses sprite flickering in Atari games while reducing computational cost.

**Implementation:** [deep_rl_zoo/gym_env.py:170-200]()

**Key Behavior:**
- Repeats action for `skip` steps
- Stores last 2 observations in `_obs_buffer`
- Returns `max(frame_{t-1}, frame_t)` to handle sprite flickering
- Accumulates rewards across skipped frames

**Sources:** [deep_rl_zoo/gym_env.py:170-200]()

### ResizeAndGrayscaleFrame

The `ResizeAndGrayscaleFrame` wrapper resizes observations to a target resolution (default: 84×84) and optionally converts to grayscale, following the DQN Nature paper preprocessing.

**Implementation:** [deep_rl_zoo/gym_env.py:202-236]()

**Key Parameters:**
- `width`, `height`: Target dimensions (default: 84×84)
- `grayscale`: Whether to convert to grayscale (default: True)
- Uses OpenCV `cv2.resize()` with `INTER_AREA` interpolation
- Updates `observation_space` to reflect new shape

**Sources:** [deep_rl_zoo/gym_env.py:202-236]()

### FrameStack and LazyFrames

```mermaid
graph TB
    subgraph "FrameStack Wrapper"
        Reset["reset()"]
        FillQueue["Fill deque with k copies<br/>of initial frame"]
        StepCall["step(action)"]
        Append["Append new frame to deque<br/>(oldest discarded)"]
        GetObs["Return LazyFrames(deque)"]
    end
    
    subgraph "LazyFrames Object"
        Store["Store list of frame references"]
        Force["_force(): Concatenate frames<br/>only when converted to array"]
        MemoryOpt["Memory optimization:<br/>shared frames not duplicated"]
    end
    
    Reset --> FillQueue
    FillQueue --> GetObs
    StepCall --> Append
    Append --> GetObs
    GetObs --> Store
    Store --> Force
    Force --> MemoryOpt
```

**Diagram: FrameStack and LazyFrames Architecture**

The `FrameStack` wrapper stacks the last `k` frames along the channel dimension, providing temporal information to the agent. It uses a `deque` with `maxlen=k` for efficient memory management.

**FrameStack Implementation:** [deep_rl_zoo/gym_env.py:238-267]()

**Key Features:**
- Stacks `k` frames (default: 4) along channel dimension
- Returns `LazyFrames` object for memory efficiency
- Updates `observation_space` to shape `(H, W, C*k)`

The `LazyFrames` class delays frame concatenation until the observation is actually converted to a numpy array. This is critical for memory efficiency in replay buffers, where common frames between consecutive observations are stored only once.

**LazyFrames Implementation:** [deep_rl_zoo/gym_env.py:269-306]()

**Memory Optimization:**
- Stores list of frame references instead of concatenated array
- `_force()` performs concatenation only when accessed via `__array__()`
- Replay buffers can store `LazyFrames` objects directly

**Sources:** [deep_rl_zoo/gym_env.py:238-306]()

### ScaleFrame

The `ScaleFrame` wrapper scales pixel values from [0, 255] to [0.0, 1.0] by dividing by 255. This normalization can improve neural network training stability.

**Implementation:** [deep_rl_zoo/gym_env.py:308-319]()

**Trade-off:** Scaling undoes the `LazyFrames` memory optimization (requires converting to array), so it should only be used with smaller replay buffers or when memory is not a constraint.

**Sources:** [deep_rl_zoo/gym_env.py:308-319]()

### ObservationChannelFirst

The `ObservationChannelFirst` wrapper transposes observations from shape `[H, W, C]` (height, width, channels) to `[C, H, W]` (channels, height, width), which is the standard format for PyTorch convolutional networks.

**Implementation:** [deep_rl_zoo/gym_env.py:372-389]()

**Key Operations:**
- Transposes array dimensions: `(2, 0, 1)` 
- Ensures C-contiguous memory layout via `np.ascontiguousarray()` for efficient compression
- Updates `observation_space` bounds and dtype

**Sources:** [deep_rl_zoo/gym_env.py:372-389]()

---

## Reward Modification Wrappers

### ClipRewardWithBound

The `ClipRewardWithBound` wrapper clips rewards to the range `[-bound, bound]`. For Atari, this is typically `[-1, 1]` as in the DQN Nature paper.

**Implementation:** [deep_rl_zoo/gym_env.py:361-370]()

**Purpose:** Normalizes reward scales across different games, making it easier to use a single set of hyperparameters.

**Sources:** [deep_rl_zoo/gym_env.py:361-370]()

### RecordRawReward

The `RecordRawReward` wrapper preserves the original, unclipped reward in the info dictionary as `info['raw_reward']`. This allows monitoring true game performance while training with clipped rewards.

**Implementation:** [deep_rl_zoo/gym_env.py:409-419]()

**Usage:** Typically applied before `ClipRewardWithBound` to capture pre-clipping values.

**Sources:** [deep_rl_zoo/gym_env.py:409-419]()

---

## State and Information Wrappers

### ObscureObservation

The `ObscureObservation` wrapper converts fully-observable environments into Partially Observable Markov Decision Processes (POMDPs) by obscuring observations with probability `epsilon`.

**Implementation:** [deep_rl_zoo/gym_env.py:345-359]()

**Key Parameters:**
- `epsilon`: Probability of obscuring observation (range: [0.0, 1.0))
- Obscured observations are set to zeros

**Usage:** Should be applied before `FrameStack` to test recurrent architectures on partial observability.

**Sources:** [deep_rl_zoo/gym_env.py:345-359]()

### VisitedRoomInfo

The `VisitedRoomInfo` wrapper tracks unique rooms visited during an episode for exploration games like Montezuma's Revenge and Pitfall. It adds `episode_visited_rooms` to the info dict on episode completion.

**Implementation:** [deep_rl_zoo/gym_env.py:321-343]()

**Key Features:**
- Reads room ID from ALE RAM at specified address
- Maintains set of visited rooms
- Clears set and reports count on episode termination

**Room Addresses:**
- Montezuma's Revenge: RAM address 3
- Pitfall: RAM address 1

**Sources:** [deep_rl_zoo/gym_env.py:321-343]()

### ClipObservationWithBound

The `ClipObservationWithBound` wrapper clips observation values to `[-max_abs_value, max_abs_value]`. Used primarily for continuous control environments to bound state space.

**Implementation:** [deep_rl_zoo/gym_env.py:398-407]()

**Sources:** [deep_rl_zoo/gym_env.py:398-407]()

### ObservationToNumpy

The `ObservationToNumpy` wrapper ensures observations are numpy arrays with the correct dtype. This is necessary when not using `ObservationChannelFirst`, as `LazyFrames` objects are not numpy arrays.

**Implementation:** [deep_rl_zoo/gym_env.py:391-396]()

**Sources:** [deep_rl_zoo/gym_env.py:391-396]()

---

## Atari Preprocessing Pipeline

The `create_atari_environment()` function composes wrappers into a standardized preprocessing pipeline for Atari games:

```mermaid
graph TB
    Start["gym.make(env_name)"]
    TimeLimit["gym.wrappers.TimeLimit<br/>(max_episode_steps)"]
    Noop["NoopReset<br/>(noop_max=30)"]
    Sticky["StickyAction<br/>(eps=0.25)"]
    Skip["MaxAndSkip<br/>(skip=4)"]
    Obscure["ObscureObservation<br/>(if obscure_epsilon > 0)"]
    LifeLoss["LifeLoss<br/>(if terminal_on_life_loss)"]
    Resize["ResizeAndGrayscaleFrame<br/>(84x84, grayscale)"]
    Scale["ScaleFrame<br/>(if scale_obs)"]
    RawReward["RecordRawReward"]
    ClipReward["ClipRewardWithBound<br/>(bound=1.0)"]
    Stack["FrameStack<br/>(k=4)"]
    ChannelFirst["ObservationChannelFirst<br/>(if channel_first)"]
    ToNumpy["ObservationToNumpy<br/>(if not channel_first)"]
    Rooms["VisitedRoomInfo<br/>(if Montezuma/Pitfall)"]
    Agent["Agent"]
    
    Start --> TimeLimit
    TimeLimit --> Noop
    Noop --> Sticky
    Sticky --> Skip
    Skip --> Obscure
    Obscure --> LifeLoss
    LifeLoss --> Resize
    Resize --> Scale
    Scale --> RawReward
    RawReward --> ClipReward
    ClipReward --> Stack
    Stack --> ChannelFirst
    Stack --> ToNumpy
    ChannelFirst --> Rooms
    ToNumpy --> Rooms
    Rooms --> Agent
```

**Diagram: Atari Environment Preprocessing Pipeline**

**Implementation:** [deep_rl_zoo/gym_env.py:421-506]()

**Pipeline Order (when all options enabled):**
1. **Base environment**: `gym.make(f'{env_name}NoFrameskip-v4')`
2. **Time limit**: `gym.wrappers.TimeLimit` (default: 108,000 steps = 30 minutes)
3. **No-op reset**: `NoopReset` (random initialization)
4. **Sticky actions**: `StickyAction` (stochasticity)
5. **Frame skipping**: `MaxAndSkip` (efficiency + flickering)
6. **Partial observability**: `ObscureObservation` (optional)
7. **Life loss tracking**: `LifeLoss` (optional)
8. **Resize + grayscale**: `ResizeAndGrayscaleFrame` (84×84×1)
9. **Scale pixels**: `ScaleFrame` (optional, memory-intensive)
10. **Record raw rewards**: `RecordRawReward`
11. **Clip rewards**: `ClipRewardWithBound` ([-1, 1])
12. **Frame stacking**: `FrameStack` (temporal info)
13. **Channel format**: `ObservationChannelFirst` or `ObservationToNumpy`
14. **Room tracking**: `VisitedRoomInfo` (Montezuma/Pitfall only)

**Key Configuration Parameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `frame_skip` | 4 | Frames to skip per action |
| `frame_stack` | 4 | Number of frames to stack |
| `frame_height` | 84 | Resized frame height |
| `frame_width` | 84 | Resized frame width |
| `noop_max` | 30 | Max no-ops at episode start |
| `max_episode_steps` | 108000 | Max steps (30 min at 60 fps) |
| `clip_reward` | True | Enable reward clipping |
| `sticky_action` | True | Enable sticky actions |
| `scale_obs` | False | Scale pixels to [0, 1] |
| `channel_first` | True | PyTorch format [C,H,W] |
| `terminal_on_life_loss` | False | End episode on life loss |
| `obscure_epsilon` | 0.0 | POMDP probability |

**Sources:** [deep_rl_zoo/gym_env.py:421-506]()

---

## Classic Control Preprocessing

The `create_classic_environment()` function provides simpler preprocessing for CartPole, LunarLander, and similar environments:

```mermaid
graph TB
    Start["gym.make(env_name)"]
    RawReward["RecordRawReward<br/>(if max_abs_reward)"]
    ClipReward["ClipRewardWithBound<br/>(if max_abs_reward)"]
    Obscure["ObscureObservation<br/>(if obscure_epsilon > 0)"]
    Agent["Agent"]
    
    Start --> RawReward
    RawReward --> ClipReward
    ClipReward --> Obscure
    Obscure --> Agent
```

**Diagram: Classic Control Preprocessing Pipeline**

**Implementation:** [deep_rl_zoo/gym_env.py:508-548]()

**Pipeline:** 
1. Base environment creation
2. Optional reward recording and clipping
3. Optional observation obscuring for POMDP experiments

**Note:** Seeding is commented out due to a multiprocessing bug with classic control environments (see [deep_rl_zoo/gym_env.py:528-536]()).

**Sources:** [deep_rl_zoo/gym_env.py:508-548]()

---

## Continuous Control Preprocessing

The `create_continuous_environment()` function handles robotic control tasks (Humanoid, Ant, etc.) with additional Gym built-in wrappers:

```mermaid
graph TB
    Start["gym.make(env_name)"]
    ClipAction["gym.wrappers.ClipAction"]
    NormalizeObs["gym.wrappers.NormalizeObservation"]
    RawReward["RecordRawReward"]
    NormalizeReward["gym.wrappers.NormalizeReward"]
    ClipObs["ClipObservationWithBound<br/>(max_abs_obs=10)"]
    ClipReward["ClipRewardWithBound<br/>(max_abs_reward=10)"]
    Seed["env.seed(seed)"]
    Agent["Agent"]
    
    Start --> ClipAction
    ClipAction --> NormalizeObs
    NormalizeObs --> RawReward
    RawReward --> NormalizeReward
    NormalizeReward --> ClipObs
    ClipObs --> ClipReward
    ClipReward --> Seed
    Seed --> Agent
```

**Diagram: Continuous Control Preprocessing Pipeline**

**Implementation:** [deep_rl_zoo/gym_env.py:550-589]()

**Pipeline:**
1. **Action clipping**: `gym.wrappers.ClipAction` (ensure valid action bounds)
2. **Observation normalization**: `gym.wrappers.NormalizeObservation` (running mean/std)
3. **Raw reward recording**: `RecordRawReward`
4. **Reward normalization**: `gym.wrappers.NormalizeReward` (running mean/std)
5. **Observation clipping**: `ClipObservationWithBound` (default: ±10)
6. **Reward clipping**: `ClipRewardWithBound` (default: ±10)
7. **Seeding**: Seeds environment and action/observation spaces

**Key Differences from Atari:**
- Uses Gym's built-in normalization wrappers
- Normalizes then clips (rather than just clipping)
- No frame stacking or resizing (observations are vectors)
- Requires seeding action and observation spaces

**Sources:** [deep_rl_zoo/gym_env.py:550-589]()

---

## Wrapper Application Order Principles

The order in which wrappers are applied is critical to achieving correct behavior:

### General Ordering Rules

1. **Reset modifications before observation processing**: `NoopReset`, `FireOnReset` come first
2. **Action modifications before frame skipping**: `StickyAction` before `MaxAndSkip`
3. **Frame skipping before spatial transformations**: `MaxAndSkip` before `ResizeAndGrayscaleFrame`
4. **Spatial transformations before temporal stacking**: `ResizeAndGrayscaleFrame` before `FrameStack`
5. **Stacking before channel reordering**: `FrameStack` before `ObservationChannelFirst`
6. **Reward recording before clipping**: `RecordRawReward` before `ClipRewardWithBound`
7. **Information wrappers at the end**: `VisitedRoomInfo` after all observation processing

### Why Order Matters

**Correct:**
```
MaxAndSkip → ResizeAndGrayscaleFrame → FrameStack
```
Skips frames (84×84 operations), then resizes each frame once, then stacks.

**Incorrect:**
```
FrameStack → ResizeAndGrayscaleFrame → MaxAndSkip  
```
Would attempt to resize stacked frames (incorrect dimensions) and skip already-stacked observations.

**Sources:** [deep_rl_zoo/gym_env.py:421-589]()

---

## Memory Efficiency Considerations

### LazyFrames Optimization

The `LazyFrames` object is critical for memory efficiency in replay buffers:

**Without LazyFrames:**
- 4 consecutive observations share 3 frames
- Each observation stores all 4 frames independently
- Memory usage: 4 frames per transition × 1M transitions = 4M frames

**With LazyFrames:**
- Frames stored once and referenced multiple times
- Concatenation delayed until array conversion
- Memory usage: ~1M frames (75% reduction)

**Trade-off:** Using `ScaleFrame` forces immediate conversion to float32 arrays, losing this optimization.

**Sources:** [deep_rl_zoo/gym_env.py:269-319]()

### State Compression

The channel-first format (`ObservationChannelFirst`) uses `np.ascontiguousarray()` to ensure C-contiguous memory layout, which is required for efficient state compression in replay buffers (see [Experience Replay Systems](#7.2)).

**Sources:** [deep_rl_zoo/gym_env.py:372-389]()

---

## Testing and Debugging Wrappers

### Unwrapping Environments

The `unwrap()` utility function recursively unwraps environments to access the base environment:

**Implementation:** [deep_rl_zoo/gym_env.py:47-56]()

**Use Cases:**
- Accessing ALE interface: `unwrap(env).ale`
- Getting action meanings: `unwrap(env).get_action_meanings()`
- Direct RAM access for room tracking

**Sources:** [deep_rl_zoo/gym_env.py:47-56]()

### Common Debugging Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Shape mismatch | Wrong wrapper order | Verify `FrameStack` before `ObservationChannelFirst` |
| Memory explosion | Using `ScaleFrame` | Disable scaling or use smaller replay buffer |
| LazyFrames not converted | Missing `ObservationToNumpy` | Add when `channel_first=False` |
| Seed errors in multiprocessing | Classic control seeding | Remove `env.seed()` for CartPole, etc. |

---

## Summary

Environment wrappers implement the preprocessing pipeline that transforms raw Gym environments into observations suitable for deep RL. The system provides:

- **Modular design**: Each wrapper handles one transformation
- **Composable pipelines**: Wrappers stack to create complex preprocessing
- **Memory efficiency**: `LazyFrames` reduces replay buffer memory by ~75%
- **Algorithm compatibility**: Supports Atari, classic control, and continuous control
- **Standardized preprocessing**: Implements DQN Nature paper and successor approaches

The three environment creation functions (`create_atari_environment`, `create_classic_environment`, `create_continuous_environment`) compose wrappers in appropriate orders for each domain, exposing key hyperparameters while maintaining sensible defaults.

**Sources:** [deep_rl_zoo/gym_env.py:1-650]()

---

