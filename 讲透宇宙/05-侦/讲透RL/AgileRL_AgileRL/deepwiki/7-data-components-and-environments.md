<!-- source: DeepWiki mcp.deepwiki.com · repo AgileRL/AgileRL · page 7 Data Components and Environments · fetched 2026-11-13 -->

# Data Components and Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl-arena/agilerl/arena/utils.py](agilerl-arena/agilerl/arena/utils.py)
- [agilerl-arena/tests/test_arena_utils.py](agilerl-arena/tests/test_arena_utils.py)
- [agilerl/components/replay_buffer.py](agilerl/components/replay_buffer.py)
- [agilerl/vector/dummy_vec_env.py](agilerl/vector/dummy_vec_env.py)
- [agilerl/vector/pz_async_vec_env.py](agilerl/vector/pz_async_vec_env.py)
- [agilerl/vector/pz_vec_env.py](agilerl/vector/pz_vec_env.py)
- [agilerl/wrappers/pettingzoo_wrappers.py](agilerl/wrappers/pettingzoo_wrappers.py)
- [tests/pz_vector_test_utils.py](tests/pz_vector_test_utils.py)

</details>



This page provides a high-level overview of AgileRL's data components, focusing on memory structures like replay and rollout buffers, and its environment integration, including vectorized environments and wrappers. These components are crucial for efficient data collection, storage, and interaction with diverse simulation environments, supporting both single-agent and multi-agent reinforcement learning paradigms.

## SCOPING: This page has child pages

This is a PARENT page. The following child pages exist and will cover their topics in detail:
- [Replay and Rollout Buffers](#7.1) — Standard/prioritized/multi-step and multi-agent replay buffers, samplers, rollout buffers and LLM rollout data
- [Environment Integration and Wrappers](#7.2) — Gymnasium/PettingZoo wrappers, async vectorized envs, learning wrappers
- [Probe Environments and Debugging](#7.3) — Single and multi-agent probe environments for debugging RL implementations

## Memory Components

Memory components in AgileRL provide experience storage and sampling systems that enable off-policy reinforcement learning algorithms to learn from past experiences. These components implement various replay buffer strategies including standard experience replay, prioritized experience replay, and n-step returns, along with unified sampling interfaces that support both standard and distributed training configurations.

For information about multi-agent specific replay buffers, see [Replay and Rollout Buffers](#7.1). For details on how these components integrate with training loops, see [Training Framework](#4).

### Architecture Overview

The memory system in AgileRL is built around a modular design that separates storage from sampling logic. The core components include replay buffer implementations that handle experience storage, and a unified sampler that provides consistent interfaces across different buffer types and training configurations.

#### Memory Component Class Hierarchy

```mermaid
classDiagram
    class ReplayBuffer {
        +max_size: int
        +device: torch.device
        +storage: TensorDict
        +add(data: TensorDict)
        +sample(batch_size: int) TensorDict
        +clear()
    }

    class MultiStepReplayBuffer {
        +n_step: int
        +gamma: float
        +n_step_buffer: Deque[TensorDict]
        +add(data: TensorDict) Optional[TensorDict]
        +sample_from_indices(idxs: torch.Tensor) TensorDict
        +_get_n_step_info() TensorDict
    }

    class PrioritizedReplayBuffer {
        +alpha: float
        +sum_tree: SumSegmentTree
        +min_tree: MinSegmentTree
        +sample(batch_size: int, beta: float) TensorDict
        +update_priorities(indices: torch.Tensor, priorities: torch.Tensor)
        +_sample_proportional(batch_size: int) torch.Tensor
    }

    class Sampler {
        +memory: BufferType
        +distributed: bool
        +per: bool
        +n_step: bool
        +sample_standard(batch_size: int) TensorDict
        +sample_per(batch_size: int, beta: float) TensorDict
        +sample_distributed(batch_size: int) TensorDict
    }

    ReplayBuffer <|-- MultiStepReplayBuffer
    ReplayBuffer <|-- PrioritizedReplayBuffer
    Sampler --> ReplayBuffer : uses
    Sampler --> MultiStepReplayBuffer : uses
    Sampler --> PrioritizedReplayBuffer : uses
```

Sources: [agilerl/components/replay_buffer.py:29-50]()

### Core Replay Buffer Implementations

#### Standard Replay Buffer

The `ReplayBuffer` class provides the foundational circular buffer implementation for experience replay. It uses `TensorDict` for efficient storage and supports dynamic initialization based on the first transition added. For details, see [Replay and Rollout Buffers](#7.1).

| Feature | Implementation |
|---------|----------------|
| Storage Backend | TensorDict with circular indexing |
| Capacity Management | Fixed maximum size with overwriting |
| Device Support | CPU and GPU storage |
| Batch Sampling | Random uniform sampling |

Key methods include:
- `add(data: TensorDict)` - Adds transitions with automatic shape handling [agilerl/components/replay_buffer.py:119-152]()
- `sample(batch_size: int)` - Returns randomly sampled batch [agilerl/components/replay_buffer.py:188-190]()
- `storage` property - Provides access to underlying TensorDict [agilerl/components/replay_buffer.py:58-60]()

Sources: [agilerl/components/replay_buffer.py:29-190]()

#### Multi-Step Replay Buffer

The `MultiStepReplayBuffer` extends the base replay buffer to compute n-step returns, which can improve learning efficiency by incorporating longer-term rewards. For details, see [Replay and Rollout Buffers](#7.1).

```mermaid
graph LR
    subgraph "N-Step Buffer Processing"
        A["New Transition"] --> B["n_step_buffer"]
        B --> C{"Buffer Full?"}
        C -->|No| D["Wait for More"]
        C -->|Yes| E["Calculate N-Step Return"]
        E --> F["Add to ReplayBuffer"]
        E --> G["Return First Transition"]
    end

    subgraph "N-Step Calculation"
        H["First Transition"] --> I["Accumulate Rewards"]
        I --> J["Apply Discount Factor"]
        J --> K["Update Next State"]
        K --> L["Handle Episode Termination"]
    end

    E --> H
```

The n-step return calculation follows the formula: `R_t = r_t + γ*r_{t+1} + γ²*r_{t+2} + ... + γ^{n-1}*r_{t+n-1}`.

Sources: [agilerl/components/replay_buffer.py:143-258]()

#### Prioritized Replay Buffer

The `PrioritizedReplayBuffer` implements the prioritized experience replay algorithm, which samples transitions based on their temporal difference (TD) error magnitude, allowing the agent to learn more efficiently from important experiences. For details, see [Replay and Rollout Buffers](#7.1).

| Component | Purpose |
|-----------|---------|
| `SumSegmentTree` | Efficient priority-based sampling |
| `MinSegmentTree` | Importance sampling weight calculation |
| `alpha` parameter | Controls prioritization strength (0=uniform, 1=full prioritization) |
| `beta` parameter | Controls importance sampling correction |

The sampling process involves:
1. Proportional sampling based on priorities stored in segment trees
2. Importance sampling weight calculation to correct for sampling bias
3. Priority updates based on TD errors from learning

Sources: [agilerl/components/replay_buffer.py:260-426]()

### Unified Sampling Interface

The `Sampler` class provides a unified interface for sampling from different replay buffer types and supports both standard and distributed training configurations. For details, see [Replay and Rollout Buffers](#7.1).

#### Sampler Architecture and Data Flow

```mermaid
graph TD
    subgraph "Sampler Initialization"
        A["Sampler.__init__"] --> B{"Buffer Type?"}
        B --> C["PrioritizedReplayBuffer"]
        B --> D["MultiStepReplayBuffer"]
        B --> E["Standard ReplayBuffer"]
        B --> F["Distributed Dataset"]
    end

    subgraph "Sampling Methods"
        C --> G["sample_per(batch_size, beta)"]
        D --> H["sample_n_step(idxs)"]
        E --> I["sample_standard(batch_size)"]
        F --> J["sample_distributed(batch_size)"]
    end

    subgraph "Output Processing"
        G --> K["TensorDict + weights + indices"]
        H --> L["TensorDict from indices"]
        I --> M["TensorDict (uniform random)"]
        J --> N["TensorDict (distributed)"]
    end

    K --> O["Training Algorithm"]
    L --> O
    M --> O
    N --> O
```

#### Sampling Method Selection

The sampler automatically selects the appropriate sampling method based on the buffer type:

```python
# Method assignment during initialization
if self.distributed:
    self.sample = self.sample_distributed
elif self.per:
    self.sample = self.sample_per
elif self.n_step:
    self.sample = self.sample_n_step
else:
    self.sample = self.sample_standard
```

Sources: [agilerl/components/sampler.py:84-102]()

### Integration with Training Systems

Memory components integrate with AgileRL's training framework through standardized interfaces. The key integration points include:

#### TensorDict Integration

All replay buffers use `TensorDict` as the standard data format, providing:
- Efficient batched operations
- Device-agnostic storage
- Automatic shape handling for scalar observations [agilerl/components/replay_buffer.py:78-100]()
- Seamless integration with PyTorch training loops

#### Distributed Training Support

The sampler supports distributed training through:
- `ReplayDataset` integration for data sharding
- Custom `tensordict_collate_fn` for proper `TensorDict` batching
- DataLoader compatibility with distributed samplers

#### Memory Buffer Selection Pattern

```mermaid
graph LR
    subgraph "Algorithm Requirements"
        A["Off-Policy Algorithm"] --> B{"Priority Sampling?"}
        B -->|Yes| C["PrioritizedReplayBuffer"]
        B -->|No| D{"N-Step Returns?"}
        D -->|Yes| E["MultiStepReplayBuffer"]
        D -->|No| F["ReplayBuffer"]
    end

    subgraph "Training Configuration"
        G["Distributed Training?"] --> H["Sampler + Dataset"]
        I["Standard Training"] --> J["Sampler + Buffer"]
    end

    C --> K["Algorithm Training Loop"]
    E --> K
    F --> K
    H --> K
    J --> K
```

The memory components are designed to be transparent to the training algorithms, with the sampler handling the complexity of different buffer types and training configurations.

Sources: [agilerl/components/replay_buffer.py:78-100]()

## Environment Integration and Wrappers

AgileRL provides robust environment integration, supporting both single-agent (Gymnasium) and multi-agent (PettingZoo) environments. This includes various wrappers for preprocessing observations, actions, and rewards, as well as vectorized environments for parallel simulation. For details, see [Environment Integration and Wrappers](#7.2).

### Vectorized Environments

AgileRL leverages vectorized environments to run multiple instances of an environment in parallel, significantly speeding up data collection. The `AsyncPettingZooVecEnv` is a key component for multi-agent vectorized environments.

#### `AsyncPettingZooVecEnv` Architecture

```mermaid
graph TD
    A["AsyncPettingZooVecEnv (Main Process)"] --> B["_async_worker (Subprocess 1)"]
    A --> C["_async_worker (Subprocess 2)"]
    A --> D["..."]
    A --> E["_async_worker (Subprocess N)"]

    subgraph "Main Process"
        A -- "Manages" --> F["parent_pipes (List[Connection])"]
        A -- "Manages" --> G["processes (List[mp.Process])"]
        A -- "Manages" --> H["error_queue (mp.Queue)"]
        A -- "Reads from" --> I["_obs_buffer (SharedMemory)"]
        A -- "Calls" --> J["step_async(actions)"]
        A -- "Calls" --> K["step_wait()"]
    end

    subgraph "Subprocess (e.g., _async_worker)"
        B -- "Receives commands from" --> F
        B -- "Sends results to" --> F
        B -- "Writes observations to" --> I
        B -- "Wraps" --> L["PzSubEnvType (e.g., PettingZoo ParallelEnv)"]
        L -- "Performs" --> M["env.reset()"]
        L -- "Performs" --> N["env.step(actions)"]
    end

    J -- "Sends actions" --> F
    F -- "Sends actions to" --> B
    B -- "Sends results to" --> F
    K -- "Receives results from" --> F
```

The `AsyncPettingZooVecEnv` [agilerl/vector/pz_async_vec_env.py:101-110]() runs multiple PettingZoo environments in parallel using multiprocessing. It uses shared memory (`_obs_buffer`) [agilerl/vector/pz_async_vec_env.py:160-164]() to efficiently transfer observations between worker processes and the main process.

Key features:
- **Parallel Execution**: Each environment runs in a separate process, preventing GIL limitations.
- **Shared Memory**: Observations are stored in shared memory, reducing communication overhead.
- **Asynchronous Operations**: `step_async` [agilerl/vector/pz_vec_env.py:104-116]() and `step_wait` [agilerl/vector/pz_vec_env.py:118-123]() methods allow for asynchronous interaction, enabling the main process to perform other tasks while environments are stepping.
- **Observation Reshaping**: The `reshape_observation` function [agilerl/vector/pz_async_vec_env.py:51-89]() handles reshaping raw observation data from shared memory into the correct format for various observation spaces.

Sources: [agilerl/vector/pz_async_vec_env.py:101-191](), [agilerl/vector/pz_vec_env.py:20-167]()

### Environment Wrappers

AgileRL provides several wrappers to modify environment behavior or observation/action spaces. For details, see [Environment Integration and Wrappers](#7.2).

#### `PettingZooAutoResetParallelWrapper`

This wrapper [agilerl/wrappers/pettingzoo_wrappers.py:25-26]() automatically resets a PettingZoo `ParallelEnv` when all agents terminate or truncate. This simplifies the training loop by ensuring a continuous stream of episodes.

```mermaid
graph TD
    A["Original PettingZoo ParallelEnv"] --> B["PettingZooAutoResetParallelWrapper"]
    B -- "step(actions)" --> C{"All agents terminated or truncated?"}
    C -- "Yes" --> D["env.reset()"]
    C -- "No" --> E["env.step(actions)"]
    D --> F["Return new observations, info"]
    E --> F
```

Sources: [agilerl/wrappers/pettingzoo_wrappers.py:25-82]()

#### `DummyVecEnv` and `PzDummyVecEnv`

These "dummy" vectorized environments [agilerl/vector/dummy_vec_env.py:31-32]() wrap a single Gymnasium `Env` or PettingZoo `ParallelEnv` respectively, exposing a vectorized API. They are useful for testing and for algorithms that expect a vectorized input even when only a single environment is used.

- `DummyVecEnv` [agilerl/vector/dummy_vec_env.py:47-57]() for Gymnasium environments.
- `PzDummyVecEnv` [agilerl/vector/dummy_vec_env.py:171-185]() for PettingZoo environments, handling inactive agents with NaN placeholders [agilerl/vector/dummy_vec_env.py:161-168]().

Sources: [agilerl/vector/dummy_vec_env.py:31-116](), [agilerl/vector/dummy_vec_env.py:171-190]()

## Probe Environments and Debugging

AgileRL includes specialized probe environments designed for debugging and testing RL implementations. These environments are simple, controllable, and allow developers to quickly verify the correctness of algorithms and components. For details, see [Probe Environments and Debugging](#7.3).

### `SpeakerListenerLikeEnv`

The `SpeakerListenerLikeEnv` [tests/pz_vector_test_utils.py:24-35]() is a lightweight stand-in for more complex PettingZoo environments like `simple_speaker_listener_v4`. It mimics the agent names and observation/action shapes without heavy dependencies, making it ideal for fast testing of multi-agent vectorized environments.

Sources: [tests/pz_vector_test_utils.py:24-75]()

---

